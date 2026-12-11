from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.wire_font.Group0NumberWire import Group0NumberWire
from nodebpy_lib.utils.wire_font.Group1NumberWire import Group1NumberWire
from nodebpy_lib.utils.wire_font.Group2NumberWire import Group2NumberWire
from nodebpy_lib.utils.wire_font.Group3NumberWire import Group3NumberWire
from nodebpy_lib.utils.wire_font.Group4NumberWire import Group4NumberWire
from nodebpy_lib.utils.wire_font.Group5NumberWire import Group5NumberWire
from nodebpy_lib.utils.wire_font.Group6NumberWire import Group6NumberWire
from nodebpy_lib.utils.wire_font.Group7NumberWire import Group7NumberWire
from nodebpy_lib.utils.wire_font.Group8NumberWire import Group8NumberWire
from nodebpy_lib.utils.wire_font.Group9NumberWire import Group9NumberWire


class SPNumberingOverlay(CustomGeometryGroup):
    _name = "SP - Numbering Overlay"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points", description="Points to instance on")
        integer = tree.inputs.integer("Integer", 0)
        font_scale = tree.inputs.float("Font Scale", 0.1, min_value=0.0)
        rotation = tree.inputs.rotation("Rotation", (0.0, 0.0, 0.0), description="Rotation of the instances", hide_value=True)
        geometry = tree.outputs.geometry("Geometry")

        capture = g.CaptureAttribute.point(geometry=points)
        index = capture.items.integer(integer, "Index")
        with g.Frame():
            geometry_to_instance = g.GeometryToInstance(Group0NumberWire() >> g.SetGeometryName(name="0"), Group1NumberWire() >> g.SetGeometryName(name="1"), Group2NumberWire() >> g.SetGeometryName(name="2"), Group3NumberWire() >> g.SetGeometryName(name="3"), Group4NumberWire() >> g.SetGeometryName(name="4"), Group5NumberWire() >> g.SetGeometryName(name="5"), Group6NumberWire() >> g.SetGeometryName(name="6"), Group7NumberWire() >> g.SetGeometryName(name="7"), Group8NumberWire() >> g.SetGeometryName(name="8"), Group9NumberWire() >> g.SetGeometryName(name="9"))
        reroute = g.Reroute(input=font_scale).props(width=19.0)
        math_1 = reroute.o.output / 4.0
        math_2 = (0.0 - math_1).props(hide=True)
        reroute_1 = g.Reroute(input=index.output).props(width=19.0)
        integer_math = reroute_1.o.output // 1000 % 10
        compare = integer_math > 0
        integer_math_1 = reroute_1.o.output // 100 % 10
        boolean_math = compare | (integer_math_1 > 0)
        integer_math_2 = reroute_1.o.output // 10 % 10
        reroute_2 = g.Reroute(input=math_2).props(width=19.0)
        math_3 = (reroute_2.o.output / 2.0).props(hide=True)
        math_4 = (0.0 - math_3).props(hide=True)
        reroute_3 = g.Reroute(input=math_1).props(width=19.0)
        reroute_4 = g.Reroute(input=capture.o.geometry).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        compare_1 = reroute_5 >= 100
        compare_2 = reroute_5 >= 1000
        scale_instances = (geometry_to_instance >> g.ScaleInstances(scale=reroute)).props(hide=True)
        instance_on_points = g.InstanceOnPoints(points=reroute_4, selection=boolean_math | (integer_math_2 > 0), instance=scale_instances, instance_index=integer_math_2, rotation=rotation, pick_instance=True).props(hide_inputs=["Pick Instance", "Scale"])
        switch = compare_1.switch.float(math_3, compare_2.switch.float(true=math_4).props(hide=True)).props(hide=True)
        switch_1 = compare_1.switch.float(math_3, compare_2.switch.float(true=math_4).props(hide=True)).props(hide=True)
        combine_xyz = g.CombineXYZ((reroute_5 >= 10).switch.float(reroute_2, switch).props(hide=True)).props(hide=True)
        translate_instances = g.TranslateInstances(instances=scale_instances, translation=g.CombineXYZ(math_1), local_space=False)
        instance_on_points_1 = g.InstanceOnPoints(points=reroute_4, instance=translate_instances, instance_index=reroute_1.o.output % 10, rotation=rotation, pick_instance=True).props(hide_inputs=["Selection", "Pick Instance", "Scale"])
        translate_instances_1 = g.TranslateInstances(instances=scale_instances, translation=g.CombineXYZ(math_2), local_space=False)
        instance_on_points_2 = g.InstanceOnPoints(points=reroute_4, selection=boolean_math, instance=translate_instances_1, instance_index=integer_math_1, rotation=rotation, pick_instance=True).props(hide_inputs=["Pick Instance", "Scale"])
        translate_instances_2 = g.TranslateInstances(instances=scale_instances, translation=g.CombineXYZ((0.0 - (reroute_3.o.output + reroute_3).props(hide=True)).props(hide=True)), local_space=False)
        instance_on_points_3 = g.InstanceOnPoints(points=reroute_4, selection=compare, instance=translate_instances_2, instance_index=integer_math, rotation=rotation, pick_instance=True).props(hide_inputs=["Pick Instance", "Scale"])
        translate_instances_3 = g.TranslateInstances(instances=instance_on_points_1, translation=combine_xyz, local_space=False)
        translate_instances_4 = g.TranslateInstances(instances=instance_on_points, translation=g.CombineXYZ(switch_1).props(hide=True), local_space=False)
        translate_instances_5 = g.TranslateInstances(instances=instance_on_points_2, translation=g.CombineXYZ(compare_2.switch.float(true=math_4).props(hide=True)).props(hide=True), local_space=False)
        translate_instances_6 = g.TranslateInstances(instances=instance_on_points_3, translation=g.CombineXYZ(math_4).props(hide=True), local_space=False)
        (
            g.JoinGeometry((translate_instances_6, translate_instances_5, translate_instances_4, translate_instances_3))
            >> g.SplitToInstances.instance(group_id=g.Reroute(input=index.output).props(width=19.0))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1160.0, -820.0), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1332.77, -875.1), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare.002", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (60.62, -100.77), None, (("Geometry", "Group Input", "Points"), ("Index", "Group Input", "Integer"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (919.29, -279.06), None, (("X", "Math.009", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (919.29, -413.55), None, (("X", "Math.008", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (919.29, -548.04), None, (("X", "Math.005", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (2824.54, -845.48), None, (("X", "Switch.006", "Output"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (2824.54, -798.3), None, (("X", "Switch.003", "Output"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (2824.54, -751.11), None, (("X", "Switch.004", "Output"), )),
            "Combine XYZ.006": ("ShaderNodeCombineXYZ", (2827.03, -706.14), None, (("X", "Math", "Value"), )),
            "Compare": ("FunctionNodeCompare", (948.64, -755.81), None, (("A", "Integer Math.003", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (948.64, -926.48), None, (("A", "Integer Math.004", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (948.64, -1097.15), None, (("A", "Integer Math.005", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (2056.79, -1311.95), None, (("A", "Reroute.007", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (2056.79, -1158.11), None, (("A", "Reroute.007", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (2056.79, -1004.27), None, (("A", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (-388.59, 937.59), None, ()),
            "Geometry to Instance.010": ("GeometryNodeGeometryToInstance", (430.08, -390.39), "Frame", (("Geometry", "Set Geometry Name.003", "Geometry"), ("Geometry", "Set Geometry Name.004", "Geometry"), ("Geometry", "Set Geometry Name.005", "Geometry"), ("Geometry", "Set Geometry Name.006", "Geometry"), ("Geometry", "Set Geometry Name.007", "Geometry"), ("Geometry", "Set Geometry Name.008", "Geometry"), ("Geometry", "Set Geometry Name.009", "Geometry"), ("Geometry", "Set Geometry Name.010", "Geometry"), ("Geometry", "Set Geometry Name.011", "Geometry"), ("Geometry", "Set Geometry Name.012", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-624.25, -144.84), None, ()),
            "Group Output": ("NodeGroupOutput", (3898.41, -513.81), None, (("Geometry", "Split to Instances", "Instances"), )),
            "Group.054": ("GeometryNodeGroup", (30.2, -127.12), "Frame", ()),
            "Group.055": ("GeometryNodeGroup", (30.2, -30.34), "Frame", ()),
            "Group.056": ("GeometryNodeGroup", (30.2, -320.67), "Frame", ()),
            "Group.057": ("GeometryNodeGroup", (30.2, -223.89), "Frame", ()),
            "Group.058": ("GeometryNodeGroup", (30.2, -514.23), "Frame", ()),
            "Group.059": ("GeometryNodeGroup", (30.2, -417.45), "Frame", ()),
            "Group.060": ("GeometryNodeGroup", (30.2, -707.78), "Frame", ()),
            "Group.061": ("GeometryNodeGroup", (30.2, -611.0), "Frame", ()),
            "Group.062": ("GeometryNodeGroup", (30.2, -898.98), "Frame", ()),
            "Group.063": ("GeometryNodeGroup", (30.2, -803.38), "Frame", ()),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (1686.8, -58.96), None, (("Instance", "Translate Instances.002", "Instances"), ("Instance Index", "Integer Math.003", "Value"), ("Points", "Reroute.004", "Output"), ("Rotation", "Group Input", "Rotation"), ("Selection", "Compare", "Result"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (1686.8, -432.35), None, (("Instance", "Scale Instances", "Instances"), ("Instance Index", "Integer Math.005", "Value"), ("Points", "Reroute.004", "Output"), ("Rotation", "Group Input", "Rotation"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Instance on Points.003": ("GeometryNodeInstanceOnPoints", (1686.8, -619.04), None, (("Instance", "Translate Instances", "Instances"), ("Instance Index", "Integer Math.006", "Value"), ("Points", "Reroute.004", "Output"), ("Rotation", "Group Input", "Rotation"), )),
            "Instance on Points.004": ("GeometryNodeInstanceOnPoints", (1686.8, -245.65), None, (("Instance", "Translate Instances.001", "Instances"), ("Instance Index", "Integer Math.004", "Value"), ("Points", "Reroute.004", "Output"), ("Rotation", "Group Input", "Rotation"), ("Selection", "Boolean Math", "Boolean"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (501.95, -775.25), None, (("Value", "Reroute.001", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (501.39, -907.4), None, (("Value", "Reroute.001", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (500.18, -1041.98), None, (("Value", "Reroute.001", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (689.52, -780.16), None, (("Value", "Integer Math", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (689.52, -909.65), None, (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (689.52, -1039.14), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (689.52, -1168.63), None, (("Value", "Reroute.001", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3336.2, -407.82), None, (("Geometry", "Translate Instances.004", "Instances"), ("Geometry", "Translate Instances.007", "Instances"), ("Geometry", "Translate Instances.008", "Instances"), ("Geometry", "Translate Instances.010", "Instances"), )),
            "Math": ("ShaderNodeMath", (2239.68, -724.93), None, (("Value#1", "Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (739.27, -326.09), None, (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.003": ("ShaderNodeMath", (2021.91, -821.96), None, (("Value", "Reroute.002", "Output"), )),
            "Math.005": ("ShaderNodeMath", (376.29, -544.04), None, (("Value", "Reroute", "Output"), )),
            "Math.008": ("ShaderNodeMath", (699.48, -529.5), None, (("Value#1", "Math.005", "Value"), )),
            "Math.009": ("ShaderNodeMath", (735.69, -364.66), None, (("Value#1", "Math.002", "Value"), )),
            "Reroute": ("NodeReroute", (248.49, -517.73), None, (("Input", "Group Input", "Font Scale"), )),
            "Reroute.001": ("NodeReroute", (358.8, -1336.43), None, (("Input", "Capture Attribute", "Index"), )),
            "Reroute.002": ("NodeReroute", (1921.42, -870.44), None, (("Input", "Math.008", "Value"), )),
            "Reroute.003": ("NodeReroute", (701.01, -333.7), None, (("Input", "Math.005", "Value"), )),
            "Reroute.004": ("NodeReroute", (1331.53, -145.12), None, (("Input", "Capture Attribute", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (1283.52, -188.85), None, (("Input", "Capture Attribute", "Index"), )),
            "Reroute.007": ("NodeReroute", (1944.04, -1307.54), None, (("Input", "Reroute.001", "Output"), )),
            "Scale Instances": ("GeometryNodeScaleInstances", (394.11, -391.76), None, (("Instances", "Geometry to Instance.010", "Instances"), ("Scale", "Reroute", "Output"), )),
            "Set Geometry Name.003": ("GeometryNodeSetGeometryName", (214.99, -91.88), "Frame", (("Geometry", "Group.055", "Geometry"), )),
            "Set Geometry Name.004": ("GeometryNodeSetGeometryName", (214.99, -174.75), "Frame", (("Geometry", "Group.054", "Geometry"), )),
            "Set Geometry Name.005": ("GeometryNodeSetGeometryName", (214.99, -257.62), "Frame", (("Geometry", "Group.057", "Geometry"), )),
            "Set Geometry Name.006": ("GeometryNodeSetGeometryName", (214.99, -340.49), "Frame", (("Geometry", "Group.056", "Geometry"), )),
            "Set Geometry Name.007": ("GeometryNodeSetGeometryName", (214.99, -423.37), "Frame", (("Geometry", "Group.059", "Geometry"), )),
            "Set Geometry Name.008": ("GeometryNodeSetGeometryName", (214.99, -506.24), "Frame", (("Geometry", "Group.058", "Geometry"), )),
            "Set Geometry Name.009": ("GeometryNodeSetGeometryName", (214.99, -589.11), "Frame", (("Geometry", "Group.061", "Geometry"), )),
            "Set Geometry Name.010": ("GeometryNodeSetGeometryName", (214.99, -671.98), "Frame", (("Geometry", "Group.060", "Geometry"), )),
            "Set Geometry Name.011": ("GeometryNodeSetGeometryName", (214.99, -754.85), "Frame", (("Geometry", "Group.063", "Geometry"), )),
            "Set Geometry Name.012": ("GeometryNodeSetGeometryName", (214.99, -837.72), "Frame", (("Geometry", "Group.062", "Geometry"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (3655.99, -560.78), None, (("Geometry", "Join Geometry.001", "Geometry"), ("Group ID", "Reroute.006", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (2457.58, -901.13), None, (("Switch", "Compare.005", "Result"), ("True", "Math", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (2457.58, -945.83), None, (("False", "Math.003", "Value"), ("Switch", "Compare.004", "Result"), ("True", "Switch", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (2457.58, -811.72), None, (("Switch", "Compare.005", "Result"), ("True", "Math", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (2457.58, -856.42), None, (("False", "Math.003", "Value"), ("Switch", "Compare.004", "Result"), ("True", "Switch.002", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (2457.58, -767.02), None, (("Switch", "Compare.005", "Result"), ("True", "Math", "Value"), )),
            "Switch.006": ("GeometryNodeSwitch", (2457.58, -990.53), None, (("False", "Reroute.002", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Switch.001", "Output"), )),
            "Translate Instances": ("GeometryNodeTranslateInstances", (1095.36, -521.48), None, (("Instances", "Scale Instances", "Instances"), ("Translation", "Combine XYZ.002", "Vector"), )),
            "Translate Instances.001": ("GeometryNodeTranslateInstances", (1095.36, -385.32), None, (("Instances", "Scale Instances", "Instances"), ("Translation", "Combine XYZ.001", "Vector"), )),
            "Translate Instances.002": ("GeometryNodeTranslateInstances", (1095.36, -249.17), None, (("Instances", "Scale Instances", "Instances"), ("Translation", "Combine XYZ", "Vector"), )),
            "Translate Instances.004": ("GeometryNodeTranslateInstances", (3117.11, -657.5), None, (("Instances", "Instance on Points.003", "Instances"), ("Translation", "Combine XYZ.003", "Vector"), )),
            "Translate Instances.007": ("GeometryNodeTranslateInstances", (3117.11, -532.76), None, (("Instances", "Instance on Points.002", "Instances"), ("Translation", "Combine XYZ.004", "Vector"), )),
            "Translate Instances.008": ("GeometryNodeTranslateInstances", (3117.11, -408.03), None, (("Instances", "Instance on Points.004", "Instances"), ("Translation", "Combine XYZ.005", "Vector"), )),
            "Translate Instances.010": ("GeometryNodeTranslateInstances", (3117.11, -283.29), None, (("Instances", "Instance on Points.001", "Instances"), ("Translation", "Combine XYZ.006", "Vector"), )),
        }