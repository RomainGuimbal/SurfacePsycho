from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOEvaluateNURBSSegmentDeBoor import PROTOEvaluateNURBSSegmentDeBoor
from nodebpy_lib.SPEvaluateNURBSSegment import SPEvaluateNURBSSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTODeboor(CustomGeometryGroup):
    _name = "PROTO deboor"
    _tree_properties = {"default_group_node_width": 120, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        curve_to_mesh = geometry >> g.MeshToCurve() >> g.CurveToMesh()
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh, "Fallback Resolution": 103}).props(width=180.0)
        separate_bundle = g.SeparateBundle(sp_segment_info, define_signature=True)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        resolution = separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_evaluate_nurbs_segment = SPEvaluateNURBSSegment(**{"Control Geom": curve_to_mesh}, Resolution=resolution.output, Degree=degree.output, Knot=knot.output, Clamped=clamped.output, Cyclic=cyclic.output, **{"Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}).props(width=266.42)
        proto_evaluate_nurbs_segment_deboor = PROTOEvaluateNURBSSegmentDeBoor(**{"Control Geom": curve_to_mesh}, Resolution=resolution.output, Degree=degree.output, Knot=knot.output, Clamped=clamped.output, Cyclic=cyclic.output, **{"Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}).props(width=266.42)
        join_geometry = g.JoinGeometry((proto_evaluate_nurbs_segment_deboor, sp_evaluate_nurbs_segment))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (139.31, 145.72), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-331.14, 87.89), None, ()),
            "Group Output": ("NodeGroupOutput", (1655.5, 124.64), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.011": ("GeometryNodeGroup", (928.1, -223.82), None, (("Clamped", "Separate Bundle", "Clamped"), ("Control Geom", "Curve to Mesh", "Mesh"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Resolution", "Separate Bundle", "Resolution"), )),
            "Group.012": ("GeometryNodeGroup", (939.45, 357.42), None, (("Clamped", "Separate Bundle", "Clamped"), ("Control Geom", "Curve to Mesh", "Mesh"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Resolution", "Separate Bundle", "Resolution"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1388.06, 147.88), None, (("Geometry", "Group.011", "Geometry"), ("Geometry", "Group.012", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-39.5, 98.82), None, (("Mesh", "Group Input", "Geometry"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (329.9, 3.31), None, (("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Separate Bundle": ("NodeSeparateBundle", (557.43, 59.42), None, (("Bundle", "SP - Segment Info", "Segment Info"), )),
        }