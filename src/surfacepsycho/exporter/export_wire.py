import warnings

from mathutils import Matrix, Vector
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeWire
from OCP.ShapeFix import ShapeFix_ShapeTolerance
from OCP.TopoDS import TopoDS

from ..common.utils import get_edges_from_wire

# from OCP.BRepCheck import BRepCheck_Analyzer
from .export_edge import SP_Edge_export


class SP_Wire_export:
    def __init__(
        self,
        cp_aligned_attrs: dict,
        seg_aligned_attrs: dict,
        geom_surf=None,
        geom_plane=None,
        is2D=False,
    ):
        # Store attributes
        ## CP aligned
        self.CP = [Vector(v) for v in cp_aligned_attrs["CP"]]
        self.p_count = len(cp_aligned_attrs["CP"])
        if "weight" in list(cp_aligned_attrs.keys()):
            self.weight_attr = cp_aligned_attrs["weight"]
        else:
            self.weight_attr = [1.0] * self.p_count

        ## Segment aligned
        self.segs_p_counts = seg_aligned_attrs["p_count"]
        self.seg_count = len(self.segs_p_counts)
        self.segs_type_seg_aligned = seg_aligned_attrs["type"]
        self.segs_degrees = seg_aligned_attrs["degree"]
        self.isclamped_per_seg = seg_aligned_attrs["isclamped"]
        self.isperiodic_per_seg = seg_aligned_attrs["isperiodic"]
        self.knot = seg_aligned_attrs["knot"]
        self.mult = seg_aligned_attrs["mult"]

        ## Wire aligned
        self.is2D = is2D
        self.geom_surf = geom_surf
        self.geom_plane = geom_plane
        self.isclosed = self._is_closed()

    def _is_closed(self):
        return sum([s - 1 for s in self.segs_p_counts]) == len(self.CP) or (
            sum(self.isperiodic_per_seg) > 0
        )

    def _split_cp_aligned_attr_per_seg(self, attr: list) -> list[list]:
        attr = list(attr)
        split_attr = []
        inf = 0
        sup = self.segs_p_counts[0]
        for i in range(self.seg_count):
            # for last segment but not only segment
            if i == self.seg_count - 1 and self.isclosed and self.seg_count > 1:
                split_attr.append(attr[inf : len(self.CP)] + [attr[0]])
            else:
                split_attr.append(attr[inf:sup])
                if i < self.seg_count - 1:  # Skip increment in last loop
                    inf = sup - 1
                    sup = inf + self.segs_p_counts[i + 1]
        return split_attr

    def get_topods_wire(self):
        """
        Used by contour and curve
        Split because not needed with svg
        """

        # Split attrs per segment
        vec_cp_per_seg = self._split_cp_aligned_attr_per_seg(self.CP)
        weight = self._split_cp_aligned_attr_per_seg(self.weight_attr)
        edges_degrees = self.segs_degrees

        # Make Edges
        edges_list = [
            SP_Edge_export(
                {"CP": vec_cp_per_seg[i], "weight": weight[i]},
                {
                    "degree": edges_degrees[i],
                    "isclamped": self.isclamped_per_seg[i],
                    "isperiodic": self.isperiodic_per_seg[i],
                    "type": self.segs_type_seg_aligned[i],
                    "knot": self.knot[i] if len(self.knot) > i else None,
                    "mult": self.mult[i] if len(self.mult) > i else None,
                },
                geom_plane=self.geom_plane,
                geom_surf=self.geom_surf,
                single_seg=self.seg_count == 1,
                is2D=self.is2D,
            ).topods_edge
            for i in range(self.seg_count)
        ]

        # Make contour
        builder = BRepBuilderAPI_MakeWire()
        for e in edges_list:
            builder.Add(TopoDS.Edge_s(e))

        # Retry with loser tolerance
        retry = not builder.IsDone()
        if not retry : 
            retry = self.isclosed and not builder.Wire().Closed()
        
        if retry:
            tol = ShapeFix_ShapeTolerance()
            builder = BRepBuilderAPI_MakeWire()
            for e in edges_list:
                e = TopoDS.Edge_s(e)
                tol.SetTolerance(e, 1e-5)  # 1e-6 is the default
                builder.Add(e)
            
            if not builder.IsDone():
                raise RuntimeError(
                    f"Wire creation failed with error: {builder.Error()}"
                )
            
        wire = builder.Wire()

        seg_diff = len(edges_list) - len(get_edges_from_wire(wire))
        assert seg_diff <= 0, f"{seg_diff} edges were not added to the wire"
        # assert seg_diff >= 0, f"{abs(seg_diff)} additional edges have been added to close the wire"
        if seg_diff < 0:
            warnings.warn(
                f"{abs(seg_diff)} additional edges have been added to close the wire under tolerence"
            )

        # assert BRepCheck_Analyzer(wire).IsValid()

        self.topods_wire = wire
        return wire

    def mirror_CP(self, axis, object_matrix, mirror_obj_matrix=None):
        """
        Only used for SVG. To move ?
        """
        if mirror_obj_matrix == None:
            mirror_obj_matrix = object_matrix
        # Example :
        # w_M_o @ p_o = p_w : matrix transform of p in object coords to p in world coords (w)
        match axis:
            # the initial mirror matrix is either expressed in object coords (o) or in mirror object coords (t)
            case "X":
                m_M_o_or_t = Matrix(
                    ((-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
                )
            case "Y":
                m_M_o_or_t = Matrix(
                    ((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
                )
            case "Z":
                m_M_o_or_t = Matrix(
                    ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1))
                )

        o_or_t_M_w = mirror_obj_matrix.inverted()  # t_M_w or o_M_w
        m_M_w = m_M_o_or_t @ o_or_t_M_w

        self.CP = [o_or_t_M_w.inverted() @ (m_M_w @ pw) for pw in self.CP]

    def scale(self, scale_factor):
        self.CP = [v * scale_factor for v in self.CP]

    def offset(self, offset: Vector):
        self.CP = [v + offset for v in self.CP]
