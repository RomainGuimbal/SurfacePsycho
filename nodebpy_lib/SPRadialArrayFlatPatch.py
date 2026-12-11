import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPRadialArrayFlatPatch(CustomGeometryGroup):
    _name = "SP - Radial Array FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_radial_array_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        count = tree.inputs.integer("Count", 10, min_value=3)
        guide_overlay = tree.inputs.boolean("Guide Overlay", True, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Advanced"):
            clip = tree.inputs.boolean("Clip", False, structure_type="SINGLE", force_non_field=True)
            clip_tolerance = tree.inputs.float("Clip Tolerance", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
            merge_distance = tree.inputs.float("Merge Distance", 0.001, min_value=0.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Angle of points"):
            math_1 = (math.pi / count).props(hide=True)
            sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", g.Position()), ("Vector", (0.0, 1.0, 0.0))])
            attribute_statistic = g.AttributeStatistic.point.float(geometry, attribute=sp_angle_between_2d_vectors).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Range", "Standard Deviation", "Variance"])
            mix = g.Mix.float(0.5, attribute_statistic.o.min, attribute_statistic.o.max)
            reroute = g.Reroute(input=(mix.o.result_float - math_1).props(hide=True)).props(label="min angle", width=19.0)
            reroute_1 = g.Reroute(input=(mix.o.result_float + math_1).props(hide=True)).props(label="max angle", width=19.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=geometry).props(width=19.0)
            reroute_3 = g.Reroute(input=sp_angle_between_2d_vectors.o.angle).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            compare = g.Compare.float.equal(reroute_3, reroute_5, clip_tolerance).props(hide=True)
            boolean_math = g.Compare.float.equal(reroute_3, reroute_4, clip_tolerance).props(hide=True).o.result | compare
            switch = compare.o.result.switch.float((reroute_4.o.output - reroute_3).props(hide=True), (reroute_5.o.output - reroute_3).props(hide=True))
            set_position = g.SetPosition(geometry=reroute_2, selection=boolean_math, position=g.VectorRotate(vector=g.Position(), angle=switch))
            switch_1 = clip.switch.geometry(reroute_2, set_position)
        with g.Frame("Repeat"):
            reroute_6 = g.Reroute(input=count).props(width=19.0)
            realize_instances = (
                g.Points(reroute_6).props(hide=True)
                >> g.InstanceOnPoints(instance=switch_1, rotation=g.CombineXYZ(z=(g.Index().o.index * math.tau / reroute_6).props(hide=True)))
                >> g.RealizeInstances(realize_to_point_domain=True)
            )
        with g.Frame("Overlay"):
            attribute_statistic_1 = g.AttributeStatistic.point.float(geometry, attribute=g.Position().o.position.length()).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Range", "Standard Deviation", "Variance"])
            curve_line = g.CurveLine(end=g.CombineXYZ(y=attribute_statistic_1.o.max * 1.1))
            transform_geometry = g.TransformGeometry(geometry=curve_line, rotation=g.CombineXYZ(z=reroute_1)).props(width=140.0, hide=True)
            transform_geometry_1 = g.TransformGeometry(geometry=curve_line, rotation=g.CombineXYZ(z=reroute)).props(width=140.0, hide=True)
            set_geometry_name = g.SetGeometryName(geometry=g.JoinGeometry((transform_geometry_1, transform_geometry)), name="Angle Overlay")
            geometry_to_instance = g.GeometryToInstance(set_geometry_name)
        join_geometry = g.JoinGeometry((realize_instances >> g.MergeByDistance(distance=merge_distance), guide_overlay.switch.geometry(true=geometry_to_instance)))
        viewer = g.Viewer()
        viewer.items.geometry(join_geometry, "Geometry")
        viewer.items.float(name="Value")

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (242.33, -98.71), "Frame.002", (("Attribute", "Vector Math", "Value"), ("Geometry", "Group Input", "Geometry"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (396.29, -39.01), "Frame.001", (("Attribute", "Group.001", "Angle"), ("Geometry", "Group Input", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (354.16, -187.74), "Frame.003", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (548.59, -149.77), "Frame", (("Z", "Math", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1085.18, -268.96), "Frame.002", (("Z", "Reroute.006", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (1083.34, -130.15), "Frame.002", (("Z", "Reroute.005", "Output"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (574.86, -197.91), "Frame.002", (("Y", "Math.004", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (149.87, -290.67), "Frame.003", (("A", "Reroute.002", "Output"), ("B", "Reroute.003", "Output"), ("Epsilon", "Group Input", "Clip Tolerance"), )),
            "Compare.002": ("FunctionNodeCompare", (146.35, -326.24), "Frame.003", (("A", "Reroute.002", "Output"), ("B", "Reroute.004", "Output"), ("Epsilon", "Group Input", "Clip Tolerance"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (844.18, -65.88), "Frame.002", (("End", "Combine XYZ.003", "Vector"), )),
            "Frame": ("NodeFrame", (571.76, 414.56), None, ()),
            "Frame.001": ("NodeFrame", (-1639.06, -472.94), None, ()),
            "Frame.002": ("NodeFrame", (-5.82, -417.67), None, ()),
            "Frame.003": ("NodeFrame", (-797.02, 158.84), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1813.67, -36.12), "Frame.002", (("Geometry", "Set Geometry Name", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1723.16, 79.72), None, ()),
            "Group Output": ("NodeGroupOutput", (2616.44, -40.46), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (197.57, -38.87), "Frame.001", (("Vector", "Position", "Position"), )),
            "Index": ("GeometryNodeInputIndex", (30.2, -172.07), "Frame", ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (750.12, -51.68), "Frame", (("Instance", "Switch.001", "Output"), ("Points", "Points", "Points"), ("Rotation", "Combine XYZ", "Vector"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2436.23, -5.89), None, (("Geometry", "Merge by Distance", "Geometry"), ("Geometry", "Switch", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1456.97, -67.45), "Frame.002", (("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (388.71, -241.33), "Frame", (("Value", "Math.001", "Value"), ("Value#1", "Reroute", "Output"), )),
            "Math.001": ("ShaderNodeMath", (195.23, -134.16), "Frame", (("Value", "Index", "Index"), )),
            "Math.002": ("ShaderNodeMath", (138.94, -393.44), "Frame.003", (("Value", "Reroute.003", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.003": ("ShaderNodeMath", (140.78, -432.63), "Frame.003", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.004": ("ShaderNodeMath", (412.8, -195.45), "Frame.002", (("Value", "Attribute Statistic", "Max"), )),
            "Math.005": ("ShaderNodeMath", (581.27, -40.11), "Frame.001", (("Value#1", "Group Input", "Count"), )),
            "Math.006": ("ShaderNodeMath", (755.56, -55.12), "Frame.001", (("Value", "Mix", "Result"), ("Value#1", "Math.005", "Value"), )),
            "Math.007": ("ShaderNodeMath", (751.65, -91.39), "Frame.001", (("Value", "Mix", "Result"), ("Value#1", "Math.005", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1979.36, 141.46), None, (("Distance", "Group Input", "Merge Distance"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (581.57, -80.69), "Frame.001", (("A", "Attribute Statistic.001", "Min"), ("B", "Attribute Statistic.001", "Max"), )),
            "Points": ("GeometryNodePoints", (555.36, -94.89), "Frame", (("Count", "Reroute", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (30.04, -73.39), "Frame.001", ()),
            "Position.001": ("GeometryNodeInputPosition", (427.85, -91.26), "Frame.003", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.19, -88.24), "Frame.002", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (922.99, -36.22), "Frame", (("Geometry", "Instance on Points", "Instances"), )),
            "Reroute": ("NodeReroute", (221.92, -90.42), "Frame", (("Input", "Group Input", "Count"), )),
            "Reroute.001": ("NodeReroute", (799.71, -35.21), "Frame.003", (("Input", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (35.21, -371.75), "Frame.003", (("Input", "Group.001", "Angle"), )),
            "Reroute.003": ("NodeReroute", (44.51, -444.54), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.004": ("NodeReroute", (59.87, -467.09), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.005": ("NodeReroute", (922.23, -65.58), "Frame.001", (("Input", "Math.006", "Value"), )),
            "Reroute.006": ("NodeReroute", (935.22, -101.04), "Frame.001", (("Input", "Math.007", "Value"), )),
            "Set Geometry Name": ("GeometryNodeSetGeometryName", (1633.16, -36.15), "Frame.002", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (834.24, -92.3), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Position", "Vector Rotate", "Vector"), ("Selection", "Boolean Math", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (2154.56, -3.23), None, (("Switch", "Group Input", "Guide Overlay"), ("True", "Geometry to Instance", "Instances"), )),
            "Switch.001": ("GeometryNodeSwitch", (1010.38, -102.2), "Frame.003", (("False", "Reroute.001", "Output"), ("Switch", "Group Input", "Clip"), ("True", "Set Position", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (350.41, -342.64), "Frame.003", (("False", "Math.002", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Math.003", "Value"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1259.05, -241.4), "Frame.002", (("Geometry", "Curve Line", "Curve"), ("Rotation", "Combine XYZ.001", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1258.51, -99.36), "Frame.002", (("Geometry", "Curve Line", "Curve"), ("Rotation", "Combine XYZ.002", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (66.72, -220.23), "Frame.002", (("Vector", "Position.002", "Position"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (581.93, -79.5), "Frame.003", (("Angle", "Switch.002", "Output"), ("Vector", "Position.001", "Position"), )),
            "Viewer": ("GeometryNodeViewer", (2598.6, 55.26), None, (("Geometry", "Join Geometry", "Geometry"), )),
        }