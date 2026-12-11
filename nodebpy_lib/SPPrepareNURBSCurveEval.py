from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPVirtualCPCount import SPVirtualCPCount
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPPrepareNURBSCurveEval(CustomGeometryGroup):
    _name = "SP - Prepare NURBS Curve Eval"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_prepare_nurbs_curve_eval", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom", description="Geometry to get the domain sizes of. Only the root geometry is considered, not nested instances")
        resolution = tree.inputs.integer("Resolution", 0)
        degree = tree.inputs.integer("Degree", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t = tree.inputs.float("Custom t", 0.0)
        min_parameter = tree.inputs.float("Min Parameter", 0.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0)
        switch = tree.inputs.boolean("Switch", False)
        virtual_cp_count = tree.outputs.integer("Virtual CP Count")
        cp_index = tree.outputs.integer("CP index")
        t_index = tree.outputs.integer("t index", description="Row of vertex (0,0,0,1,1,1...)")
        parametric_space_support = tree.outputs.geometry("Parametric space support")
        t_count = tree.outputs.integer("t count")
        t = tree.outputs.float("t")

        domain_size = g.DomainSize(control_geom).props(label="P count", width=125.65, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_virtual_cp_count = SPVirtualCPCount(**{"CP Count": domain_size.o.point_count}, Degree=degree, Clamped=clamped, Cyclic=cyclic).props(width=201.11)
        reroute = g.Reroute(input=cyclic).props(width=19.0)
        with g.Frame("t count"):
            reroute_1 = g.Reroute(input=use_custom_t).props(width=19.0)
            boolean_math = ((~reroute.o.output).props(width=100.0, hide=True) | reroute_1).props(width=100.0, hide=True)
            reroute_2 = g.Reroute(input=resolution).props(width=19.0)
            integer_math = g.IntegerMath(value=boolean_math, value_001=reroute_2).props(width=102.15, hide=True)
        with g.Frame("Line"):
            mesh_circle = g.MeshCircle(integer_math).props(hide=True)
            mesh_line = g.MeshLine(integer_math).props(hide=True)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_virtual_cp_count}).props(width=160.0)
        (
            (g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="CP index", width=19.0).o.output % domain_size.o.point_count).props(hide=True)
            >> cp_index
        )
        (
            g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="t index", width=19.0)
            >> t_index
        )
        switch_1 = reroute.o.output.switch.geometry(mesh_line, mesh_circle)
        with g.Frame("t"):
            reroute_3 = g.Reroute(input=custom_t).props(width=19.0)
            reroute_4 = g.Reroute(input=max_parameter).props(width=19.0)
            reroute_5 = g.Reroute(input=min_parameter).props(width=19.0)
            map_range = g.MapRange.float(g.Index(), from_max=reroute_2, to_min=min_parameter, to_max=max_parameter, clamp=False)
            switch_2 = reroute_1.o.output.switch.float(map_range.o.result, reroute_3.o.output.clamp(reroute_5, reroute_4)).props(hide=True)
            switch_3 = switch.switch.float(switch_2, reroute_3.o.output.map_range(to_min=reroute_5, to_max=reroute_4, clamp=False))
            sample_index = g.SampleIndex.point.float(switch_1, switch_3, g.Index())

        sp_virtual_cp_count >> virtual_cp_count
        switch_1 >> parametric_space_support
        integer_math >> t_count
        sample_index >> t

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (144.21, -61.99), "Frame.003", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Reroute", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (30.03, -40.04), "Frame.003", (("Boolean", "Reroute.021", "Output"), )),
            "Clamp": ("ShaderNodeClamp", (212.07, -293.06), "Frame.004", (("Max", "Reroute.004", "Output"), ("Min", "Reroute.005", "Output"), ("Value", "Reroute.003", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-432.57, 102.51), None, (("Geometry", "Group Input", "Control Geom"), )),
            "Frame": ("NodeFrame", (255.71, -67.15), None, ()),
            "Frame.003": ("NodeFrame", (-221.82, -112.94), None, ()),
            "Frame.004": ("NodeFrame", (29.12, -299.08), None, ()),
            "Group": ("GeometryNodeGroup", (-155.36, 193.56), None, (("CP Count", "Domain Size", "Point Count"), ("Clamped", "Group Input", "Clamped"), ("Cyclic", "Group Input", "Cyclic"), ("Degree", "Group Input", "Degree"), )),
            "Group Input": ("NodeGroupInput", (-758.96, 31.38), None, ()),
            "Group Output": ("NodeGroupOutput", (1015.12, -69.14), None, (("CP index", "Integer Math", "Value"), ("Parametric space support", "Switch.004", "Output"), ("Virtual CP Count", "Group", "Virtual CP Count"), ("t", "Sample Index.003", "Value"), ("t count", "Integer Math.001", "Value"), ("t index", "Reroute.018", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.34, -44.57), "Frame.004", ()),
            "Index.001": ("GeometryNodeInputIndex", (708.89, -258.68), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (696.68, 126.51), None, (("Value", "Reroute.016", "Output"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (256.75, -86.87), "Frame.003", (("Value", "Boolean Math", "Boolean"), ("Value#1", "Reroute.026", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (213.69, -36.11), "Frame.004", (("From Max", "Reroute.026", "Output"), ("To Max", "Group Input", "Max Parameter"), ("To Min", "Group Input", "Min Parameter"), ("Value", "Index", "Index"), )),
            "Map Range.003": ("ShaderNodeMapRange", (218.77, -457.76), "Frame.004", (("To Max", "Reroute.004", "Output"), ("To Min", "Reroute.005", "Output"), ("Value", "Reroute.003", "Output"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (31.84, -84.78), "Frame", (("Vertices", "Integer Math.001", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (30.38, -45.27), "Frame", (("Count", "Integer Math.001", "Value"), )),
            "Reroute": ("NodeReroute", (37.6, -80.52), "Frame.003", (("Input", "Group Input", "Use Custom t"), )),
            "Reroute.003": ("NodeReroute", (58.4, -425.6), "Frame.004", (("Input", "Group Input", "Custom t"), )),
            "Reroute.004": ("NodeReroute", (44.9, -462.29), "Frame.004", (("Input", "Group Input", "Max Parameter"), )),
            "Reroute.005": ("NodeReroute", (51.34, -442.87), "Frame.004", (("Input", "Group Input", "Min Parameter"), )),
            "Reroute.016": ("NodeReroute", (583.24, 208.97), None, (("Input", "SP - Grid Coordinates", "Index U"), )),
            "Reroute.018": ("NodeReroute", (578.25, 175.63), None, (("Input", "SP - Grid Coordinates", "Index V"), )),
            "Reroute.021": ("NodeReroute", (-234.64, -94.18), None, (("Input", "Group Input", "Cyclic"), )),
            "Reroute.026": ("NodeReroute", (37.81, -103.03), "Frame.003", (("Input", "Group Input", "Resolution"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (275.75, 366.34), None, (("U Count", "Group", "Virtual CP Count"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (702.67, -48.89), "Frame.004", (("Geometry", "Switch.004", "Output"), ("Index", "Index.001", "Index"), ("Value", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (518.36, -374.78), "Frame.004", (("False", "Switch.003", "Output"), ("Switch", "Group Input", "Switch"), ("True", "Map Range.003", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (413.99, -79.1), "Frame.004", (("False", "Map Range.001", "Result"), ("Switch", "Reroute", "Output"), ("True", "Clamp", "Result"), )),
            "Switch.004": ("GeometryNodeSwitch", (490.14, -4.74), None, (("False", "Mesh Line", "Mesh"), ("Switch", "Reroute.021", "Output"), ("True", "Mesh Circle", "Mesh"), )),
        }