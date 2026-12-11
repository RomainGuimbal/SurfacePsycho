from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDMirrorAttribute import OLDMirrorAttribute
from nodebpy_lib.utils.math_utils.DistanceFromPlane import DistanceFromPlane


class SPMirrorCurveLocally(CustomGeometryGroup):
    _name = "SP - Mirror Curve Locally"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_mirror_curve_locally", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        mirror_object = tree.inputs.object("Mirror Object", optional_label=True)
        selection = tree.inputs.boolean("Selection", False, description="Choose attribute")
        switch_side = tree.inputs.boolean("Switch Side", False)
        axis = tree.inputs.integer("Axis", 0)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0))
        location = tree.inputs.vector("Location", (0.0, 0.0, 0.0))
        geometry_1 = tree.outputs.geometry("Geometry")

        curve_to_mesh = geometry >> g.MeshToCurve() >> g.CurveToMesh()
        with g.Frame():
            distance_from_plane = DistanceFromPlane(Point=g.Position(), **{"Plane Normal": normal, "Plane Point": location}).props(width=199.85)
        reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        with g.Frame("Id of closest, side 1"):
            compare = distance_from_plane.o.signed_distance > 0.0
            math_1 = g.Math.multiply_add(compare, 340_282_350_000_000_000_000_000_000_000_000_000_000.0, distance_from_plane.o.distance)
            reroute_1 = g.Reroute(input=math_1.o.value).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            attribute_statistic = g.AttributeStatistic.point.float(reroute_2, ((~compare).props(hide=True) & selection).props(hide=True), reroute_1)
            integer_math = g.IntegerMath.multiply(g.Compare.float.equal(attribute_statistic.o.min, reroute_1, 0.0), g.Index())
            integer_math_1 = g.IntegerMath.multiply(integer_math, g.Compare.integer.equal(integer_math.o.value.point.trailing(), 0))
            accumulate_field = integer_math_1.o.value.point.total()
        with g.Frame("Id of closest, side 2"):
            compare_1 = distance_from_plane.o.signed_distance < 0.0
            math_2 = g.Math.multiply_add(compare_1, 340_282_350_000_000_000_000_000_000_000_000_000_000.0, distance_from_plane.o.distance)
            reroute_3 = g.Reroute(input=math_2.o.value).props(width=19.0)
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_2, ((~compare_1).props(hide=True) & selection).props(hide=True), reroute_3)
            integer_math_2 = g.IntegerMath.multiply(g.Compare.float.equal(attribute_statistic_1.o.min, reroute_3, 0.0), g.Index())
            integer_math_3 = g.IntegerMath.multiply(integer_math_2, g.Compare.integer.equal(integer_math_2.o.value.point.trailing(), 0))
            accumulate_field_1 = integer_math_3.o.value.point.total()
        integer_math_4 = accumulate_field + accumulate_field_1
        with g.Frame():
            reroute_4 = g.Reroute(input=compare).props(width=19.0)
            old_mirror_attribute = OLDMirrorAttribute(Attribute=g.Position().o.position.point.at(integer_math_4 - g.Index()), Axis=axis, **{"Mirror Object": mirror_object}).props(width=199.85)
            boolean_math = (selection & switch_side.switch.boolean(reroute_4, ~reroute_4.o.output)).props(hide=True)
            set_position = g.SetPosition(geometry=curve_to_mesh, selection=boolean_math, position=old_mirror_attribute)

        set_position >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1631.82, -230.35), "Frame.003", (("Value", "Integer Math.004", "Value"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (1125.72, -303.32), "Frame.003", (("Value", "Integer Math.003", "Value"), )),
            "Accumulate Field.002": ("GeometryNodeAccumulateField", (1632.1, -230.59), "Frame.004", (("Value", "Integer Math.006", "Value"), )),
            "Accumulate Field.003": ("GeometryNodeAccumulateField", (1125.99, -303.57), "Frame.004", (("Value", "Integer Math.005", "Value"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (496.84, -35.91), "Frame.003", (("Attribute", "Reroute.002", "Output"), ("Geometry", "Reroute.006", "Output"), ("Selection", "Boolean Math.004", "Boolean"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (497.11, -36.16), "Frame.004", (("Attribute", "Reroute.004", "Output"), ("Geometry", "Reroute.006", "Output"), ("Selection", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (675.9, -387.96), "Frame.002", (("Boolean", "Reroute", "Output"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (990.29, -81.26), "Frame.002", (("Boolean", "Group Input", "Selection"), ("Boolean#1", "Switch", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (274.32, -305.76), "Frame.003", (("Boolean", "Compare.002", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (272.91, -345.92), "Frame.003", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Group Input", "Selection"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (274.59, -306.01), "Frame.004", (("Boolean", "Compare.005", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (273.19, -346.17), "Frame.004", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Group Input", "Selection"), )),
            "Compare": ("FunctionNodeCompare", (712.09, -129.62), "Frame.003", (("A", "Attribute Statistic", "Min"), ("B", "Reroute.002", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (35.03, -36.98), "Frame.003", (("A", "Group.002", "Signed Distance"), )),
            "Compare.004": ("FunctionNodeCompare", (1290.47, -369.21), "Frame.003", (("A", "Accumulate Field.001", "Trailing"), )),
            "Compare.005": ("FunctionNodeCompare", (35.3, -37.23), "Frame.004", (("A", "Group.002", "Signed Distance"), )),
            "Compare.006": ("FunctionNodeCompare", (712.36, -129.87), "Frame.004", (("A", "Attribute Statistic.001", "Min"), ("B", "Reroute.004", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (1290.74, -369.46), "Frame.004", (("A", "Accumulate Field.003", "Trailing"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-49.28, 141.1), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (439.25, -77.49), "Frame.002", (("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Frame.001": ("NodeFrame", (244.59, -633.18), None, ()),
            "Frame.002": ("NodeFrame", (2741.82, 196.94), None, ()),
            "Frame.003": ("NodeFrame", (867.71, -646.38), None, ()),
            "Frame.004": ("NodeFrame", (864.0, -1232.96), None, ()),
            "Group": ("GeometryNodeGroup", (624.44, -108.77), "Frame.002", (("Attribute", "Evaluate at Index", "Value"), ("Axis", "Group Input", "Axis"), ("Mirror Object", "Group Input", "Mirror Object"), )),
            "Group Input": ("NodeGroupInput", (-699.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (4152.15, 158.56), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (262.11, -30.02), "Frame.001", (("Plane Normal", "Group Input", "Normal"), ("Plane Point", "Group Input", "Location"), ("Point", "Position.001", "Position"), )),
            "Index": ("GeometryNodeInputIndex", (30.06, -353.94), "Frame.002", ()),
            "Index.001": ("GeometryNodeInputIndex", (758.36, -337.01), "Frame.003", ()),
            "Index.003": ("GeometryNodeInputIndex", (758.63, -337.26), "Frame.004", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (230.89, -253.06), "Frame.002", (("Value", "Integer Math.002", "Value"), ("Value#1", "Index", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (2776.71, -1150.7), None, (("Value", "Accumulate Field", "Total"), ("Value#1", "Accumulate Field.002", "Total"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (951.49, -188.59), "Frame.003", (("Value", "Compare", "Result"), ("Value#1", "Index.001", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1458.33, -271.45), "Frame.003", (("Value", "Integer Math.003", "Value"), ("Value#1", "Compare.004", "Result"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (951.76, -188.83), "Frame.004", (("Value", "Compare.006", "Result"), ("Value#1", "Index.003", "Index"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (1458.6, -271.7), "Frame.004", (("Value", "Integer Math.005", "Value"), ("Value#1", "Compare.007", "Result"), )),
            "Math": ("ShaderNodeMath", (29.95, -201.25), "Frame.003", (("Value", "Compare.002", "Result"), ("Value#2", "Group.002", "Distance"), )),
            "Math.001": ("ShaderNodeMath", (30.22, -201.5), "Frame.004", (("Value", "Compare.005", "Result"), ("Value#2", "Group.002", "Distance"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-213.56, 129.68), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (247.18, -121.95), "Frame.002", ()),
            "Position.001": ("GeometryNodeInputPosition", (29.93, -31.19), "Frame.001", ()),
            "Reroute": ("NodeReroute", (638.65, -447.97), "Frame.002", (("Input", "Compare.002", "Result"), )),
            "Reroute.001": ("NodeReroute", (804.81, -435.78), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (401.45, -242.84), "Frame.003", (("Input", "Math", "Value"), )),
            "Reroute.004": ("NodeReroute", (401.72, -243.08), "Frame.004", (("Input", "Math.001", "Value"), )),
            "Reroute.006": ("NodeReroute", (361.9, -100.79), "Frame.003", (("Input", "Reroute.001", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (1191.54, -30.38), "Frame.002", (("Geometry", "Curve to Mesh", "Mesh"), ("Position", "Group", "Result"), ("Selection", "Boolean Math.002", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (846.88, -265.74), "Frame.002", (("False", "Reroute", "Output"), ("Switch", "Group Input", "Switch Side"), ("True", "Boolean Math.001", "Boolean"), )),
        }