from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPExtrusionSurfaceInfo(CustomGeometryGroup):
    _name = "SP - Extrusion Surface Info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        clamped = tree.inputs.boolean("Clamped", True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        segment_cvs = tree.outputs.geometry("Segment CVs")
        segment_info = tree.outputs.bundle("Segment Info")
        extrusion = tree.outputs.vector("Extrusion")

        mesh_to_curve = g.MeshToCurve(input)
        position = g.Position()
        mesh_to_curve_1 = g.MeshToCurve(g.SeparateGeometry.point(input, g.Compare.integer.equal(g.Index(), 0)).o.inverted).props(hide=True)
        curve_to_mesh = g.CurveToMesh(mesh_to_curve_1).props(hide=True)
        (
            SPSegmentInfo(**{"Segment CP": curve_to_mesh}, Clamped=clamped, **{"On Closed Wire": cyclic}).props(width=160.11)
            >> segment_info
        )
        (
            g.SampleIndex.point.vector(mesh_to_curve, position).props(hide=True).o.value - g.SampleIndex.point.vector(mesh_to_curve, position, 1).props(hide=True)
            >> extrusion
        )

        curve_to_mesh >> segment_cvs

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.006": ("FunctionNodeCompare", (-208.83, 173.91), None, (("A", "Index.006", "Index"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (221.16, 38.92), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-598.95, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (639.3, 0.0), None, (("Extrusion", "Vector Math.003", "Vector"), ("Segment CVs", "Curve to Mesh.001", "Mesh"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Index.006": ("GeometryNodeInputIndex", (-368.63, 114.05), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-176.42, -50.31), None, (("Mesh", "Group Input", "Input"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (225.13, 96.75), None, (("Mesh", "Separate Geometry.003", "Inverted"), )),
            "Position": ("GeometryNodeInputPosition", (-195.38, -203.85), None, ()),
            "SP - Segment Info": ("GeometryNodeGroup", (398.95, -173.63), None, (("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "Group Input", "Cyclic"), ("Segment CP", "Curve to Mesh.001", "Mesh"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (24.37, -130.67), None, (("Geometry", "Mesh to Curve", "Curve"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (28.51, -90.63), None, (("Geometry", "Mesh to Curve", "Curve"), ("Value", "Position", "Position"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (55.78, 144.85), None, (("Geometry", "Group Input", "Input"), ("Selection", "Compare.006", "Result"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (188.63, -46.55), None, (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
        }