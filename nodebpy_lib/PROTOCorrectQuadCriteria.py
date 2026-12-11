import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CornerAngle import CornerAngle


class PROTOCorrectQuadCriteria(CustomGeometryGroup):
    _name = "PROTO Correct quad criteria"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.geometry_nodes_024", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        corner_angle = CornerAngle(**{"Corner index": index}).props(width=293.64)
        _attribute_statistic = g.AttributeStatistic.point.float(attribute=corner_angle.o.unclamped_angle)
        capture = g.CaptureAttribute.corner(geometry=g.SeparateGeometry.face(geometry, g.NamedAttribute.boolean("Top").o.attribute).o.inverted)
        unclamped_angle = capture.items.float(corner_angle.o.unclamped_angle, "Unclamped Angle")
        evaluate_on_domain = g.EvaluateOnDomain.point.boolean(g.EvaluateOnDomain.point.float(unclamped_angle.output > math.pi).o.value.face.evaluate())
        boolean_math = evaluate_on_domain.o.value & g.NamedAttribute.boolean("Wire").o.attribute.edge.evaluate()
        (
            capture.o.geometry
            >> g.SortElements.face(group_id=g.FaceOfCorner(index).o.face_index, sort_weight=corner_angle.o.unclamped_angle)
            >> g.MergeByDistance(selection=boolean_math, mode="Connected", distance=1000.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (-17.05, -534.94), None, (("Attribute", "Group", "Unclamped Angle"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (923.78, -500.49), None, (("Boolean", "Evaluate on Domain.002", "Value"), ("Boolean#1", "Evaluate on Domain.003", "Value"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-128.24, -139.79), None, (("Geometry", "Separate Geometry.001", "Inverted"), ("Unclamped Angle", "Group", "Unclamped Angle"), )),
            "Compare.001": ("FunctionNodeCompare", (198.41, -382.24), None, (("A", "Capture Attribute", "Unclamped Angle"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (557.52, -332.25), None, (("Value", "Evaluate on Domain.001", "Value"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (377.73, -337.14), None, (("Value", "Compare.001", "Result"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (737.58, -441.11), None, (("Value", "Evaluate on Domain", "Value"), )),
            "Evaluate on Domain.003": ("GeometryNodeFieldOnDomain", (743.72, -618.83), None, (("Value", "Named Attribute", "Attribute"), )),
            "Face of Corner": ("GeometryNodeFaceOfCorner", (-461.42, -417.01), None, (("Corner Index", "Index", "Index"), )),
            "Group": ("GeometryNodeGroup", (-524.73, -546.36), None, (("Corner index", "Index", "Index"), )),
            "Group Input": ("NodeGroupInput", (-599.38, -51.34), None, ()),
            "Group Output": ("NodeGroupOutput", (1533.91, -33.03), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-714.81, -595.87), None, ()),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1295.09, -121.52), None, (("Geometry", "Sort Elements", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (517.33, -631.69), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-494.5, -200.71), None, ()),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-324.78, -83.5), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.002", "Attribute"), )),
            "Sort Elements": ("GeometryNodeSortElements", (179.46, -136.6), None, (("Geometry", "Capture Attribute", "Geometry"), ("Group ID", "Face of Corner", "Face Index"), ("Sort Weight", "Group", "Unclamped Angle"), )),
        }