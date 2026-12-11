from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPArcOrCircleCombs(CustomGeometryGroup):
    _name = "SP - Arc or Circle Combs"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_arc_or_circle_combs", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_arc_or_circle = tree.inputs.geometry("Meshed Arc or Circle")
        center = tree.inputs.vector("Center", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        radius = tree.inputs.float("Radius", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        outer_curve = tree.inputs.boolean("Outer Curve", False)
        compress = tree.inputs.boolean("Compress", False)
        curve = tree.outputs.geometry("Curve")

        math_1 = 1.0 / radius
        reroute = g.Reroute(input=meshed_arc_or_circle).props(width=19.0)
        math_2 = (scale * compress.switch.float(math_1, math_1.atan().props(hide=True))).props(hide=True)
        vector_math = (g.Position().o.position - center).props(width=100.0, hide=True).normalize().props(hide=True)
        instance_on_points = g.InstanceOnPoints(points=reroute, instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=g.Reroute(input=vector_math).props(width=19.0)), scale=math_2)
        set_spline_type = (
            g.SetPosition(geometry=reroute, offset=vector_math * math_2)
            >> g.MeshToCurve()
            >> g.SetSplineType.catmull_rom()
        )
        join_geometry = g.JoinGeometry((outer_curve.switch.geometry(true=set_spline_type), instance_on_points))

        join_geometry >> curve

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (430.9, -63.54), None, (("Vector", "Reroute.002", "Output"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (433.07, -20.43), None, ()),
            "Group Input": ("NodeGroupInput", (-1251.81, 213.66), None, ()),
            "Group Output": ("NodeGroupOutput", (1071.98, 190.55), None, (("Curve", "Join Geometry", "Geometry"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (615.01, 66.45), None, (("Instance", "Curve Line", "Curve"), ("Points", "Reroute", "Output"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math.001", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (832.89, 157.39), None, (("Geometry", "Instance on Points", "Instances"), ("Geometry", "Switch.002", "Output"), )),
            "Math": ("ShaderNodeMath", (-927.87, -35.8), None, (("Value#1", "Group Input", "Radius"), )),
            "Math.001": ("ShaderNodeMath", (-385.4, -12.61), None, (("Value", "Group Input", "Scale"), ("Value#1", "Switch", "Output"), )),
            "Math.006": ("ShaderNodeMath", (-767.31, -153.46), None, (("Value", "Math", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (267.08, 145.78), None, (("Mesh", "Set Position.001", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (-577.45, 105.99), None, ()),
            "Reroute": ("NodeReroute", (50.24, 215.12), None, (("Input", "Group Input", "Meshed Arc or Circle"), )),
            "Reroute.002": ("NodeReroute", (-72.0, -153.43), None, (("Input", "Vector Math.001", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (109.93, 145.85), None, (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.002", "Vector"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (419.95, 149.91), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch": ("GeometryNodeSwitch", (-556.19, -34.37), None, (("False", "Math", "Value"), ("Switch", "Group Input", "Compress"), ("True", "Math.006", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (612.01, 254.02), None, (("Switch", "Group Input", "Outer Curve"), ("True", "Set Spline Type", "Curve"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-406.02, 58.57), None, (("Vector", "Position", "Position"), ("Vector#1", "Group Input", "Center"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-283.91, 59.14), None, (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-61.53, 39.08), None, (("Scale", "Math.001", "Value"), ("Vector", "Vector Math.001", "Vector"), )),
        }