from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInsetIsh import SPInsetIsh
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPOffsetCurveOrFlatPatch(CustomGeometryGroup):
    _name = "SP - Offset Curve or FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_offset_curve_or_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        method = tree.inputs.menu("Method", "Extrude", optional_label=True)
        distance = tree.inputs.float("Distance", 0.05, subtype="DISTANCE")
        even = tree.inputs.boolean("Even", True)
        with tree.inputs.panel("Selection"):
            all_segments = tree.inputs.boolean("All Segments", True)
            min_segment = tree.inputs.integer("Min Segment", 0)
            max_segment = tree.inputs.integer("Max Segment", 0)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            boolean_math = (g.MenuSwitch.boolean(method, {"Extrude": True, "Only Offset": False}).o.output & (~all_segments).props(hide=True)).props(hide=True)
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry))
        sp_inset_ish = SPInsetIsh(Even=even, _named_links=[("Input", curve_to_mesh), ("Input", distance)]).props(width=160.1)
        with g.Frame("swap for negative range"):
            reroute = g.Reroute(input=max_segment).props(width=19.0)
            reroute_1 = g.Reroute(input=min_segment).props(width=19.0)
            compare = reroute_1 > reroute
            switch = compare.switch.integer(reroute, reroute_1).props(label="max")
            switch_1 = compare.switch.integer(reroute_1, reroute).props(label="min")
        with g.Frame():
            sp_wire_info = SPWireInfo(**{"Is Closed": SPIsWireClosed(**{"Wire Control Geom": geometry}).props(width=240.74)}).props(width=343.65)
            reroute_2 = g.Reroute(input=sp_wire_info.o.segment_index).props(width=19.0)
            compare_1 = g.Compare.integer.less_equal(reroute_2, g.Math.floored_modulo(switch, sp_wire_info.o.segment_count).props(hide=True))
            compare_2 = g.Compare.integer.greater_equal(reroute_2, g.Math.floored_modulo(switch_1, sp_wire_info.o.segment_count).props(hide=True))
            boolean_math_1 = (compare_2.o.result & compare_1).props(hide=True)
        reroute_3 = g.Reroute(input=g.Reroute(input=all_segments).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        attribute_statistic = g.AttributeStatistic.edge.float(reroute_4, attribute=boolean_math_1)
        with g.Frame("skip cond"):
            boolean_math_2 = (g.Compare.integer.equal(attribute_statistic.o.sum, 0).o.result & (~reroute_3.o.output).props(hide=True)).props(width=128.82, hide=True)
        with g.Frame():
            switch_2 = reroute_3.o.output.switch.boolean(boolean_math_1, True)
            set_position = g.SetPosition(geometry=reroute_4, selection=switch_2, offset=sp_inset_ish.o.offset)
        with g.Frame():
            index = g.Index()
            index_1 = g.Index()
            mesh_line = g.MeshLine(2).props(hide=True)
            position = g.Position()
            reroute_5 = g.Reroute(input=switch_2).props(width=19.0)
            separate_geometry = sp_inset_ish >> g.SeparateGeometry.edge(selection=reroute_5)
            domain_size = g.DomainSize(separate_geometry.o.selection).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_6 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            separate_geometry_1 = g.SeparateGeometry.edge(reroute_4, reroute_5)
            domain_size_1 = g.DomainSize(separate_geometry_1.o.inverted).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            math_1 = domain_size_1.o.point_count - 1.0
            boolean_math_3 = (g.Compare.integer.equal(index, math_1).props(hide=True).o.result | g.Compare.integer.equal(index, 0).props(hide=True)).props(hide=True)
            capture = g.CaptureAttribute.point(geometry=separate_geometry_1.o.inverted)
            boolean = capture.items.boolean(boolean_math_3, "Boolean")
            capture_1 = g.CaptureAttribute.point(geometry=separate_geometry.o.selection)
            boolean_1 = capture_1.items.boolean(boolean_math_3, "Boolean")
            reroute_7 = g.Reroute(input=separate_geometry_1.o.inverted).props(width=19.0)
            index_switch = g.IndexSwitch.vector(index_1, (g.SampleIndex.point.vector(reroute_7, position), g.SampleIndex.point.vector(reroute_6, position, domain_size.o.point_count - 1.0)))
            index_switch_1 = g.IndexSwitch.vector(index_1, (g.SampleIndex.point.vector(reroute_7, position, math_1), g.SampleIndex.point.vector(reroute_6, position)))
            join_geometry = g.JoinGeometry((g.SetPosition(geometry=mesh_line, position=index_switch), g.SetPosition(geometry=mesh_line, position=index_switch_1))).props(hide=True)
            capture_2 = g.CaptureAttribute.point(geometry=join_geometry)
            boolean_2 = capture_2.items.boolean(True, "Boolean")
            boolean_math_4 = (boolean_2.output | (boolean.output | boolean_1.output).props(hide=True)).props(hide=True)
            merge_by_distance = (
                (g.JoinGeometry((capture.o.geometry, capture_1.o.geometry, capture_2.o.geometry)) >> g.StoreNamedAttribute.point.float(selection=boolean_math_4, name="Endpoints", value=1.0)).props(width=140.0)
                >> g.MergeByDistance(selection=boolean_math_4, distance=0.00001)
            )
        (
            boolean_math_2.switch.geometry(boolean_math.switch.geometry(set_position, merge_by_distance), geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1473.24, 920.73), None, (("Attribute", "Boolean Math.011", "Boolean"), ("Geometry", "Reroute.005", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2454.01, -314.08), "Frame.004", (("Boolean", "Capture Attribute", "Boolean"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1536.28, -66.08), "Frame.004", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (213.41, -128.51), "Frame.003", (("Boolean", "Menu Switch", "Output"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (30.12, -209.58), "Frame.003", (("Boolean", "Group Input", "All Segments"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (2443.94, -359.0), "Frame.004", (("Boolean", "Capture Attribute.001", "Boolean"), ("Boolean#1", "Capture Attribute.002", "Boolean"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (216.55, -132.69), "Frame.005", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (33.27, -213.76), "Frame.005", (("Boolean", "Reroute.003", "Output"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (1210.4, -177.43), "Frame.002", (("Boolean", "Compare.010", "Result"), ("Boolean#1", "Compare.012", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1958.82, -519.48), "Frame.004", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1777.94, -100.52), "Frame.004", (("Boolean", "Boolean Math.002", "Boolean"), ("Geometry", "Separate Geometry.001", "Inverted"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (1777.16, -258.52), "Frame.004", (("Boolean", "Boolean Math.002", "Boolean"), ("Geometry", "Separate Geometry", "Selection"), )),
            "Compare": ("FunctionNodeCompare", (1361.87, -33.94), "Frame.004", (("A", "Index", "Index"), ("B", "Math.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (1363.42, -71.89), "Frame.004", (("A", "Index", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (76.3, -132.81), "Frame.001", (("A", "Reroute.004", "Output"), ("B", "Reroute.002", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (30.29, -35.85), "Frame.005", (("A", "Attribute Statistic", "Sum"), )),
            "Compare.010": ("FunctionNodeCompare", (1003.65, -30.42), "Frame.002", (("A", "Reroute.001", "Output"), ("B", "Math.002", "Value"), )),
            "Compare.012": ("FunctionNodeCompare", (1001.03, -208.93), "Frame.002", (("A", "Reroute.001", "Output"), ("B", "Math.003", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (450.85, 138.13), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (269.43, -704.64), "Frame.004", (("Geometry", "Separate Geometry.001", "Inverted"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (233.81, -927.71), "Frame.004", (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame": ("NodeFrame", (1480.76, 551.12), None, ()),
            "Frame.001": ("NodeFrame", (-430.72, -342.49), None, ()),
            "Frame.002": ("NodeFrame", (-456.35, 797.82), None, ()),
            "Frame.003": ("NodeFrame", (443.65, -264.71), None, ()),
            "Frame.004": ("NodeFrame", (1285.15, -508.98), None, ()),
            "Frame.005": ("NodeFrame", (4185.53, 396.04), None, ()),
            "Group Input": ("NodeGroupInput", (-913.86, 44.72), None, ()),
            "Group Output": ("NodeGroupOutput", (4867.08, -94.66), None, (("Geometry", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (616.1, 70.78), None, (("Even", "Group Input", "Even"), ("Input", "Curve to Mesh", "Mesh"), ("Input#1", "Group Input", "Distance"), )),
            "Group.003": ("GeometryNodeGroup", (30.35, -317.59), "Frame.002", (("Wire Control Geom", "Group Input", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (328.78, -204.7), "Frame.002", (("Is Closed", "Group.003", "Is Closed"), )),
            "Index": ("GeometryNodeInputIndex", (1161.14, -30.87), "Frame.004", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1162.25, -365.88), "Frame.004", (("0", "Sample Index", "Value"), ("1", "Sample Index.003", "Value"), ("Index", "Index.002", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1148.32, -687.64), "Frame.004", (("0", "Sample Index.001", "Value"), ("1", "Sample Index.002", "Value"), ("Index", "Index.002", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (866.63, -560.61), "Frame.004", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2282.13, -227.86), "Frame.004", (("Geometry", "Capture Attribute", "Geometry"), ("Geometry", "Capture Attribute.001", "Geometry"), ("Geometry", "Capture Attribute.002", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1752.57, -553.72), "Frame.004", (("Geometry", "Set Position.001", "Geometry"), ("Geometry", "Set Position.002", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (441.66, -737.57), "Frame.004", (("Value", "Domain Size", "Point Count"), )),
            "Math.002": ("ShaderNodeMath", (747.36, -325.84), "Frame.002", (("Value", "Switch.004", "Output"), ("Value#1", "Group.004", "Segment Count"), )),
            "Math.003": ("ShaderNodeMath", (753.97, -368.08), "Frame.002", (("Value", "Switch.001", "Output"), ("Value#1", "Group.004", "Segment Count"), )),
            "Math.004": ("ShaderNodeMath", (407.36, -937.44), "Frame.004", (("Value", "Domain Size.001", "Point Count"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (35.79, -30.22), "Frame.003", (("Menu", "Group Input", "Method"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2903.44, -257.81), "Frame.004", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1163.78, -602.62), "Frame.004", ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (291.46, 132.5), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (421.19, -1235.31), "Frame.004", ()),
            "Reroute": ("NodeReroute", (-59.03, 176.85), None, (("Input", "Group Input", "All Segments"), )),
            "Reroute.001": ("NodeReroute", (900.89, -233.62), "Frame.002", (("Input", "Group.004", "Segment Index"), )),
            "Reroute.002": ("NodeReroute", (35.21, -85.31), "Frame.001", (("Input", "Group Input", "Max Segment"), )),
            "Reroute.003": ("NodeReroute", (795.18, 189.56), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (50.49, -73.5), "Frame.001", (("Input", "Group Input", "Min Segment"), )),
            "Reroute.005": ("NodeReroute", (1056.8, 213.35), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.006": ("NodeReroute", (35.21, -38.61), "Frame.004", (("Input", "Switch", "Output"), )),
            "Reroute.007": ("NodeReroute", (663.06, -1031.32), "Frame.004", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.008": ("NodeReroute", (667.79, -571.94), "Frame.004", (("Input", "Separate Geometry.001", "Inverted"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (740.96, -369.51), "Frame.004", (("Geometry", "Reroute.008", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (721.01, -601.73), "Frame.004", (("Geometry", "Reroute.008", "Output"), ("Index", "Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (719.2, -829.01), "Frame.004", (("Geometry", "Reroute.007", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (719.87, -1068.1), "Frame.004", (("Geometry", "Reroute.007", "Output"), ("Index", "Math.004", "Value"), ("Value", "Position", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (113.96, -284.18), "Frame.004", (("Geometry", "Group.001", "Mesh"), ("Selection", "Reroute.006", "Output"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (132.43, -107.73), "Frame.004", (("Geometry", "Reroute.005", "Output"), ("Selection", "Reroute.006", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (250.61, -165.58), "Frame", (("Geometry", "Reroute.005", "Output"), ("Offset", "Group.001", "Offset"), ("Selection", "Switch", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1499.89, -400.21), "Frame.004", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1494.19, -633.9), "Frame.004", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2711.7, -134.41), "Frame.004", (("Geometry", "Join Geometry", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (30.13, -30.06), "Frame", (("False", "Boolean Math.011", "Boolean"), ("Switch", "Reroute.003", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (260.77, -181.52), "Frame.001", (("False", "Reroute.002", "Output"), ("Switch", "Compare.005", "Result"), ("True", "Reroute.004", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (4521.19, -123.24), None, (("False", "Set Position", "Geometry"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Merge by Distance", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (4703.73, 119.49), None, (("False", "Switch.002", "Output"), ("Switch", "Boolean Math.008", "Boolean"), ("True", "Group Input", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (262.85, -35.87), "Frame.001", (("False", "Reroute.004", "Output"), ("Switch", "Compare.005", "Result"), ("True", "Reroute.002", "Output"), )),
        }