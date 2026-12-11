from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SplineSimplify(CustomGeometryGroup):
    _name = "Spline simplify"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.spline_simplify", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        simplify_factor = tree.inputs.float("Simplify factor", 1.0, min_value=0.0001, max_value=1000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        capture = g.CaptureAttribute.curve(geometry=geometry)
        capture.props(width=116.02)
        value = capture.items.integer(g.SplineResolution(), "Value")
        (
            (capture.o.geometry >> g.SetSplineResolution(resolution=value.output / simplify_factor)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (-104.89, 42.94), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Spline Resolution", "Resolution"), )),
            "Group Input": ("NodeGroupInput", (-417.31, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (472.66, 61.93), None, (("Geometry", "Set Spline Resolution", "Curve"), )),
            "Math.001": ("ShaderNodeMath", (79.57, -49.17), None, (("Value", "Capture Attribute.001", "Value"), ("Value#1", "Group Input", "Simplify factor"), )),
            "Set Spline Resolution": ("GeometryNodeSetSplineResolution", (293.21, 64.01), None, (("Curve", "Capture Attribute.001", "Geometry"), ("Resolution", "Math.001", "Value"), )),
            "Spline Resolution": ("GeometryNodeInputSplineResolution", (-291.48, -124.22), None, ()),
        }