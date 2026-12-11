import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CornerAngle import CornerAngle


class MergeInvalidQuads(CustomGeometryGroup):
    _name = "Merge Invalid Quads"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.merge_invalid_quads", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        top_faces = tree.inputs.boolean("Top Faces", False, hide_value=True)
        wire_edges = tree.inputs.boolean("Wire edges", True, hide_value=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        corner_angle = CornerAngle(**{"Corner index": index}).props(width=293.64)
        capture = g.CaptureAttribute.corner(geometry=geometry)
        unclamped_angle = capture.items.float(corner_angle.o.unclamped_angle, "Unclamped Angle")
        capture_1 = g.CaptureAttribute.edge(geometry=capture.o.geometry)
        wire_edges_1 = capture_1.items.boolean(wire_edges, "Wire edges")
        evaluate_on_domain = g.EvaluateOnDomain.face.boolean(g.EvaluateOnDomain.point.float(unclamped_angle.output > math.pi))
        evaluate_on_domain_1 = g.EvaluateOnDomain.edge.boolean(g.EvaluateOnDomain.face.float(~top_faces & evaluate_on_domain))
        (
            capture_1.o.geometry
            >> g.SortElements.face(group_id=g.FaceOfCorner(index).o.face_index, sort_weight=corner_angle.o.unclamped_angle)
            >> g.MergeByDistance(selection=evaluate_on_domain_1.o.value & wire_edges_1.output.edge.evaluate(), mode="Connected", distance=1000.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1237.98, -562.81), None, (("Boolean", "Evaluate on Domain.005", "Value"), ("Boolean#1", "Evaluate on Domain.003", "Value"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (683.77, -335.37), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Evaluate on Domain.004", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (479.02, -341.55), None, (("Boolean", "Group Input", "Top Faces"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-36.29, -171.58), None, (("Geometry", "Group Input", "Geometry"), ("Unclamped Angle", "Group", "Unclamped Angle"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (230.41, -161.21), None, (("Geometry", "Capture Attribute", "Geometry"), ("Wire edges", "Group Input", "Wire edges"), )),
            "Compare.001": ("FunctionNodeCompare", (139.48, -460.1), None, (("A", "Capture Attribute", "Unclamped Angle"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (319.58, -476.29), None, (("Value", "Compare.001", "Result"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (873.49, -450.65), None, (("Value", "Boolean Math.001", "Boolean"), )),
            "Evaluate on Domain.003": ("GeometryNodeFieldOnDomain", (1048.5, -672.93), None, (("Value", "Capture Attribute.001", "Wire edges"), )),
            "Evaluate on Domain.004": ("GeometryNodeFieldOnDomain", (490.33, -475.45), None, (("Value", "Evaluate on Domain.001", "Value"), )),
            "Evaluate on Domain.005": ("GeometryNodeFieldOnDomain", (1053.65, -512.1), None, (("Value", "Evaluate on Domain.002", "Value"), )),
            "Face of Corner": ("GeometryNodeFaceOfCorner", (-371.24, -423.87), None, (("Corner Index", "Index", "Index"), )),
            "Group": ("GeometryNodeGroup", (-524.73, -546.36), None, (("Corner index", "Index", "Index"), )),
            "Group Input": ("NodeGroupInput", (-341.52, -207.87), None, ()),
            "Group Output": ("NodeGroupOutput", (1723.91, -173.18), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-714.81, -595.87), None, ()),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1504.24, -137.82), None, (("Geometry", "Sort Elements", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Sort Elements": ("GeometryNodeSortElements", (509.38, -116.49), None, (("Geometry", "Capture Attribute.001", "Geometry"), ("Group ID", "Face of Corner", "Face Index"), ("Sort Weight", "Group", "Unclamped Angle"), )),
        }