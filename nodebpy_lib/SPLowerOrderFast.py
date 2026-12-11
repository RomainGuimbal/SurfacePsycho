from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerCurveOf1Degree import SPLowerCurveOf1Degree


class SPLowerOrderFast(CustomGeometryGroup):
    _name = "SP - Lower Order Fast"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_lower_order_fast", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 1, min_value=0, max_value=50, structure_type="SINGLE", force_non_field=True)
        point_count = tree.inputs.integer("Point Count", 0)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=point_count).props(width=19.0)
        repeat_zone = g.RepeatZone(iterations)
        geometry_2 = repeat_zone.items.geometry(geometry, "Geometry")
        value = repeat_zone.items.vector(g.SampleIndex.point.vector(geometry, g.Position(), g.Index()).props(width=153.51), "Value")
        i = repeat_zone.items.integer(name="i")
        integer_math = (i.current + 1).props(hide=True)
        sp_lower_curve_of_1_degree = SPLowerCurveOf1Degree(Geometry=geometry_2.current, Input=value.current, **{"Point count": reroute, "i+1": integer_math}).props(width=267.79)
        capture = g.CaptureAttribute.point(geometry=sp_lower_curve_of_1_degree)
        capture.props(hide=True)
        result = capture.items.vector(sp_lower_curve_of_1_degree.o.result, "Result")
        capture.o.geometry >> geometry_2.next
        result.output >> value.next
        integer_math >> i.next
        switch = g.Compare.integer.equal(g.Index(), point_count - iterations - 1).o.result.switch.vector(value.result, g.Position().o.position.point.at(point_count - 1))
        delete_geometry = (
            geometry_2.result
            >> g.SetPosition(position=switch)
            >> g.DeleteGeometry.point(selection=g.Index() >= reroute.o.output - iterations)
        )
        (
            g.Compare.integer.equal(iterations, 0).o.result.switch.geometry(delete_geometry, geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-297.72, -435.77), None, (("Geometry", "Group.001", "Geometry"), ("Result", "Group.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (-36.57, -180.78), None, (("A", "Index", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (-91.92, -645.61), None, (("A", "Index.001", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (597.76, 70.52), None, (("A", "Group Input.001", "Iterations"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (572.94, -184.22), None, (("Geometry", "Set Position.002", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-135.79, -917.04), None, (("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Group Input.001": ("NodeGroupInput", (-1545.97, -118.72), None, ()),
            "Group Output.001": ("NodeGroupOutput", (993.44, -42.11), None, (("Geometry", "Switch.004", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-612.76, -393.18), None, (("Geometry", "Repeat Input.001", "Geometry"), ("Input", "Repeat Input.001", "Value"), ("Point count", "Reroute.004", "Output"), ("i+1", "Integer Math.001", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (-205.79, -148.1), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-295.91, -680.13), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (-1399.34, -566.47), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-209.07, -215.78), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Group Input.001", "Iterations"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-810.29, -534.94), None, (("Value", "Repeat Input.001", "i"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-318.41, -984.51), None, (("Value", "Group Input.001", "Point Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-453.72, -753.52), None, (("Value", "Group Input.001", "Point Count"), ("Value#1", "Group Input.001", "Iterations"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-293.86, -748.93), None, (("Value", "Integer Math.005", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-318.61, -906.24), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (-1408.49, -503.87), None, ()),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (-999.68, -411.14), None, (("Geometry", "Group Input.001", "Geometry"), ("Iterations", "Group Input.001", "Iterations"), ("Value", "Sample Index.007", "Value"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (-39.83, -428.42), None, (("Geometry", "Capture Attribute", "Geometry"), ("Value", "Capture Attribute", "Result"), ("i", "Integer Math.001", "Value"), )),
            "Reroute.004": ("NodeReroute", (-717.21, -298.18), None, (("Input", "Group Input.001", "Point Count"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (-1195.65, -454.21), None, (("Geometry", "Group Input.001", "Geometry"), ("Index", "Index.004", "Index"), ("Value", "Position.002", "Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (384.34, -333.95), None, (("Geometry", "Repeat Output.001", "Geometry"), ("Position", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (178.12, -549.15), None, (("False", "Repeat Output.001", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Evaluate at Index", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (797.63, -20.96), None, (("False", "Delete Geometry", "Geometry"), ("Switch", "Compare.003", "Result"), ("True", "Group Input.001", "Geometry"), )),
        }