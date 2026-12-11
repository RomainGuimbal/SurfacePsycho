from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.NumbersCurves import NumbersCurves


class NumérotationDePoints(CustomGeometryGroup):
    _name = "Numérotation de points"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.num_rotation_de_points", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        size = tree.inputs.float("Size", 0.1, min_value=0.0, subtype="DISTANCE")
        fill = tree.inputs.boolean("Fill", True)
        custom_index = tree.inputs.integer("Custom index", 0, min_value=-100000, max_value=100000, default_input="INDEX")
        geometry = tree.outputs.geometry("Geometry")

        numbers_curves = NumbersCurves(Fill=fill, Size=size)
        math_1 = size / 2.0
        reroute = g.Reroute(input=custom_index).props(width=19.0)
        math_2 = g.Math.truncated_modulo(g.FloatToInteger(float=reroute.o.output / 10.0, rounding_mode="TRUNCATE"), 10.0).props(width=136.82)
        math_3 = g.Math.truncated_modulo(g.FloatToInteger(float=reroute.o.output / 100.0, rounding_mode="TRUNCATE"), 10.0)
        math_4 = g.Math.truncated_modulo(g.FloatToInteger(float=reroute.o.output / 1000.0, rounding_mode="TRUNCATE"), 10.0)
        compare = g.Compare.integer.equal(math_4, 0)
        boolean_math = compare.o.result & g.Compare.integer.equal(math_3, 0)
        reroute_1 = g.Reroute(input=input).props(width=19.0)
        instance_on_points = g.InstanceOnPoints(points=reroute_1, instance=numbers_curves, instance_index=math_2, pick_instance=True).props(hide_inputs=["Selection", "Pick Instance", "Rotation", "Scale"])
        delete_geometry = g.DeleteGeometry.instance(instance_on_points, boolean_math & g.Compare.integer.equal(math_2, 0)).props(label="Dizaine", width=145.8)
        translate_instances = g.TranslateInstances(instances=numbers_curves, translation=g.CombineXYZ(math_1 * 1.0), local_space=False)
        instance_on_points_1 = g.InstanceOnPoints(points=reroute_1, instance=translate_instances, instance_index=g.Math.truncated_modulo(reroute, 10.0), pick_instance=True).props(hide_inputs=["Selection", "Pick Instance", "Rotation", "Scale"])
        instance_on_points_2 = g.InstanceOnPoints(points=reroute_1, instance=g.TranslateInstances(instances=numbers_curves, translation=g.CombineXYZ(math_1 * -1.0)), instance_index=math_3, pick_instance=True).props(hide_inputs=["Selection", "Pick Instance", "Rotation", "Scale"])
        instance_on_points_3 = g.InstanceOnPoints(points=reroute_1, instance=g.TranslateInstances(instances=numbers_curves, translation=g.CombineXYZ(math_1 * -2.0)), instance_index=math_4, pick_instance=True).props(hide_inputs=["Selection", "Pick Instance", "Rotation", "Scale"])
        (
            (g.JoinGeometry((g.DeleteGeometry.instance(instance_on_points_3, compare).props(width=145.8), g.DeleteGeometry.instance(instance_on_points_2, boolean_math).props(width=145.8), delete_geometry, g.Reroute(input=instance_on_points_1.o.instances).props(width=19.0))) >> g.TransformGeometry(translation=(0.0, 0.0, 0.08))).props(width=140.0)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (354.05, -130.6), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (446.56, -274.73), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare.002", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-366.94, 507.51), None, (("X", "Math.002", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-363.04, 365.96), None, (("X", "Math.008", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (-354.51, 21.88), None, (("X", "Math.010", "Value"), )),
            "Compare": ("FunctionNodeCompare", (141.53, -70.41), None, (("A", "Math.009", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (141.53, -241.08), None, (("A", "Math.006", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (141.53, -411.75), None, (("A", "Math.001", "Value"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (744.15, 92.47), None, (("Geometry", "Instance on Points.002", "Instances"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (740.88, 403.32), None, (("Geometry", "Instance on Points", "Instances"), ("Selection", "Compare", "Result"), )),
            "Delete Geometry.002": ("GeometryNodeDeleteGeometry", (742.33, 243.17), None, (("Geometry", "Instance on Points.001", "Instances"), ("Selection", "Boolean Math", "Boolean"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (-356.92, -522.15), None, (("Float", "Math.003", "Value"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (-359.59, -368.84), None, (("Float", "Math.004", "Value"), )),
            "Float to Integer.002": ("FunctionNodeFloatToInt", (-359.71, -204.51), None, (("Float", "Math.007", "Value"), )),
            "Group": ("GeometryNodeGroup", (-857.5, 367.47), None, (("Fill", "Group Input", "Fill"), ("Size", "Group Input", "Size"), )),
            "Group Input": ("NodeGroupInput", (-1707.36, 401.98), None, ()),
            "Group Output": ("NodeGroupOutput", (1926.82, 292.5), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (200.62, 579.6), None, (("Instance", "Translate Instances.002", "Instances"), ("Instance Index", "Math.009", "Value"), ("Points", "Reroute.004", "Output"), )),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (200.62, 433.6), None, (("Instance", "Translate Instances.001", "Instances"), ("Instance Index", "Math.006", "Value"), ("Points", "Reroute.004", "Output"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (200.62, 287.6), None, (("Instance", "Group", "Geometry"), ("Instance Index", "Math.001", "Value"), ("Points", "Reroute.004", "Output"), )),
            "Instance on Points.003": ("GeometryNodeInstanceOnPoints", (200.62, 141.6), None, (("Instance", "Translate Instances", "Instances"), ("Instance Index", "Math", "Value"), ("Points", "Reroute.004", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1029.32, 113.08), None, (("Geometry", "Delete Geometry", "Geometry"), ("Geometry", "Delete Geometry.001", "Geometry"), ("Geometry", "Delete Geometry.002", "Geometry"), ("Geometry", "Reroute.001", "Output"), )),
            "Math": ("ShaderNodeMath", (-193.85, -692.07), None, (("Value", "Reroute", "Output"), )),
            "Math.001": ("ShaderNodeMath", (-186.34, -526.36), None, (("Value", "Float to Integer", "Integer"), )),
            "Math.002": ("ShaderNodeMath", (-558.34, 469.04), None, (("Value", "Math.005", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-525.4, -531.22), None, (("Value", "Reroute", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-526.39, -366.43), None, (("Value", "Reroute", "Output"), )),
            "Math.005": ("ShaderNodeMath", (-798.34, 225.42), None, (("Value", "Group Input", "Size"), )),
            "Math.006": ("ShaderNodeMath", (-187.34, -361.58), None, (("Value", "Float to Integer.001", "Integer"), )),
            "Math.007": ("ShaderNodeMath", (-529.61, -208.67), None, (("Value", "Reroute", "Output"), )),
            "Math.008": ("ShaderNodeMath", (-578.73, 223.69), None, (("Value", "Math.005", "Value"), )),
            "Math.009": ("ShaderNodeMath", (-190.55, -203.82), None, (("Value", "Float to Integer.002", "Integer"), )),
            "Math.010": ("ShaderNodeMath", (-572.38, 49.21), None, (("Value", "Math.005", "Value"), )),
            "Reroute": ("NodeReroute", (-716.55, -477.1), None, (("Input", "Group Input", "Custom index"), )),
            "Reroute.001": ("NodeReroute", (837.56, -88.9), None, (("Input", "Instance on Points.003", "Instances"), )),
            "Reroute.004": ("NodeReroute", (143.12, 630.72), None, (("Input", "Group Input", "Input"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1504.03, 314.26), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Translate Instances": ("GeometryNodeTranslateInstances", (-144.81, 115.48), None, (("Instances", "Group", "Geometry"), ("Translation", "Combine XYZ.002", "Vector"), )),
            "Translate Instances.001": ("GeometryNodeTranslateInstances", (-149.65, 443.56), None, (("Instances", "Group", "Geometry"), ("Translation", "Combine XYZ.001", "Vector"), )),
            "Translate Instances.002": ("GeometryNodeTranslateInstances", (-149.04, 604.38), None, (("Instances", "Group", "Geometry"), ("Translation", "Combine XYZ", "Vector"), )),
        }