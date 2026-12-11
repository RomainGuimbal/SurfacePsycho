from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPSelfType(CustomGeometryGroup):
    _name = "SP - Self Type"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_self_type", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object_geometry = tree.inputs.geometry("Object Geometry")
        type = tree.outputs.integer("Type")
        has_trim = tree.outputs.boolean("Has Trim")
        type_string = tree.outputs.string("Type String")

        with g.Frame("Curve/flatpatch or flatpatch"):
            with g.Frame("not curve"):
                sample_index = g.SampleIndex.point.boolean(object_geometry, (g.MeshIsland().o.island_count > 1).props(hide=True))
                reroute = g.Reroute(input=sample_index.o.value).props(label="Not curve", width=19.0)
            switch = reroute.o.output.switch.integer(2, 3)
        with g.Frame("Is grid + trim"):
            separate_geometry = g.SeparateGeometry.point(object_geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
            with g.Frame():
                domain_size = g.DomainSize(separate_geometry.o.inverted)
                sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted})
                compare = g.Compare.integer.equal(sp_retrieve_grid_size.o.u_count * sp_retrieve_grid_size.o.v_count, domain_size.o.point_count)
                boolean_math = ((compare.o.result & (domain_size.o.point_count > 4)).props(hide=True) & (domain_size.o.face_count > 0)).props(hide=True)
                reroute_1 = g.Reroute(input=boolean_math).props(label="Has Grid", width=19.0)
            with g.Frame("Has trim"):
                domain_size_1 = (separate_geometry >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_2 = g.Reroute(input=(domain_size_1.o.point_count > 0).props(hide=True)).props(label="Has trim", width=19.0)
            g.Reroute(input=reroute_2.o.output).props(width=19.0) >> has_trim
            reroute_3 = g.Reroute(input=(reroute_2.o.output | reroute_1).props(hide=True)).props(label="Is Patch", width=19.0)
            switch_1 = reroute_3.o.output.switch.integer(switch, 1)
        with g.Frame("None"):
            domain_size_2 = g.DomainSize(object_geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            switch_2 = g.Compare.integer.equal(domain_size_2.o.point_count, 0).o.result.switch.integer(switch_1)
        _reroute_4 = g.Reroute().props(label="1 : Grid + trim", width=19.0)
        _reroute_5 = g.Reroute().props(label="2 : FlatPatch or Curve", width=19.0)
        _reroute_6 = g.Reroute().props(label="3 : FlatPatch", width=19.0)
        _reroute_7 = g.Reroute().props(label="TO IMPROVE", width=19.0)
        _reroute_8 = g.Reroute().props(label="0 : None", width=19.0)
        _reroute_9 = g.Reroute().props(label="TO IMPROVE", width=19.0)
        (
            g.IndexSwitch.string(switch_2, ("None", "Grid + trim", "FlatPatch or Curve", "FlatPatch")).props(width=214.65)
            >> type_string
        )

        switch_2 >> type

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (588.1, -152.76), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1265.04, -211.25), "Frame", (("Boolean", "Reroute.009", "Output"), ("Boolean#1", "Reroute.010", "Output"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (597.45, -190.15), "Frame.001", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare": ("FunctionNodeCompare", (407.63, -59.28), "Frame.001", (("A", "Integer Math", "Value"), ("B", "Domain Size", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (396.29, -226.68), "Frame.001", (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (183.28, -40.32), "Frame.003", (("A", "Domain Size.001", "Point Count"), )),
            "Compare.003": ("FunctionNodeCompare", (221.09, -190.27), "Frame.004", (("A", "Mesh Island", "Island Count"), )),
            "Compare.004": ("FunctionNodeCompare", (180.81, -35.88), "Frame.002", (("A", "Domain Size.002", "Point Count"), )),
            "Compare.005": ("FunctionNodeCompare", (389.69, -391.79), "Frame.001", (("A", "Domain Size", "Face Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.02, -222.49), "Frame.001", (("Geometry", "Separate Geometry", "Inverted"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.37, -44.99), "Frame.003", (("Geometry", "Separate Geometry", "Selection"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (30.11, -60.65), "Frame.002", (("Geometry", "Group Input", "Object Geometry"), )),
            "Frame": ("NodeFrame", (-331.41, 585.92), None, ()),
            "Frame.001": ("NodeFrame", (443.12, -220.62), "Frame", ()),
            "Frame.002": ("NodeFrame", (1757.12, -211.73), None, ()),
            "Frame.003": ("NodeFrame", (791.47, -36.04), "Frame", ()),
            "Frame.004": ("NodeFrame", (30.18, -54.53), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (-90.53, -484.91), None, ()),
            "Group Input": ("NodeGroupInput", (-616.34, -317.89), None, ()),
            "Group Output": ("NodeGroupOutput", (2835.3, -175.46), None, (("Has Trim", "Reroute.011", "Output"), ("Type", "Switch", "Output"), ("Type String", "Index Switch", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (2490.76, -293.91), None, (("Index", "Switch", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (216.9, -50.25), "Frame.001", (("Value", "SP - Retrieve Grid Size", "U Count"), ("Value#1", "SP - Retrieve Grid Size", "V Count"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.15, -145.48), "Frame.004", ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (29.95, -205.91), "Frame", ()),
            "Reroute": ("NodeReroute", (1449.93, -221.79), "Frame", (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.001": ("NodeReroute", (2623.63, -0.34), None, ()),
            "Reroute.002": ("NodeReroute", (659.98, -68.01), "Frame.004", (("Input", "Sample Index", "Value"), )),
            "Reroute.003": ("NodeReroute", (2624.95, -32.13), None, ()),
            "Reroute.004": ("NodeReroute", (2622.75, -65.26), None, ()),
            "Reroute.005": ("NodeReroute", (2335.27, 166.41), None, ()),
            "Reroute.006": ("NodeReroute", (2622.32, 36.05), None, ()),
            "Reroute.009": ("NodeReroute", (374.5, -54.0), "Frame.003", (("Input", "Compare.002", "Result"), )),
            "Reroute.010": ("NodeReroute", (767.47, -129.88), "Frame.001", (("Input", "Boolean Math.002", "Boolean"), )),
            "Reroute.011": ("NodeReroute", (1668.75, -89.03), "Frame", (("Input", "Reroute.009", "Output"), )),
            "Reroute.012": ("NodeReroute", (2189.54, 239.3), None, ()),
            "SP - Retrieve Grid Size": ("GeometryNodeGroup", (36.75, -29.97), "Frame.001", (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (425.73, -35.95), "Frame.004", (("Geometry", "Group Input", "Object Geometry"), ("Value", "Compare.003", "Result"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (240.05, -184.96), "Frame", (("Geometry", "Group Input", "Object Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (366.11, -49.27), "Frame.002", (("False", "Switch.001", "Output"), ("Switch", "Compare.004", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (1596.98, -267.79), "Frame", (("False", "Switch.002", "Output"), ("Switch", "Reroute", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (839.48, -35.79), "Frame.005", (("Switch", "Reroute.002", "Output"), )),
        }