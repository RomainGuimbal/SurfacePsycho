from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPContinuitiesBezierIntern import SPContinuitiesBezierIntern


class SPBlendCurveIntern(CustomGeometryGroup):
    _name = "SP - Blend Curve [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_blend_curve_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_segment = tree.inputs.geometry("Target Segment")
        switch_target_end = tree.inputs.boolean("Switch Target End", False)
        tension = tree.inputs.float("Tension", 0.5, min_value=0.0, max_value=10.0)
        portion = tree.inputs.float("Portion", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        target_segment_1 = tree.inputs.geometry("Target Segment")
        switch_target_end_1 = tree.inputs.boolean("Switch Target End", False)
        tension_1 = tree.inputs.float("Tension", 0.5, min_value=0.0, max_value=10.0)
        portion_1 = tree.inputs.float("Portion", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        continuity_end_1 = tree.inputs.integer("Continuity End 1", 3, min_value=0, max_value=4)
        continuity_end_2 = tree.inputs.integer("Continuity End 2", 3, min_value=0, max_value=4)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Parallel version TO FINISH"):
            index = g.Index()
            integer_math = continuity_end_1 + 1
            position = g.Position()
            switch = g.Compare.float.equal(tension, 0.0, 0.0).o.result.switch.integer(integer_math, 2)
            sample_index = (
                SPContinuitiesBezierIntern(Geometry=g.MeshLine(switch), **{"Target segment": target_segment, "Switch Target End": switch_target_end, "Continuity Level": continuity_end_1}, Tension=tension, Portion=portion).props(width=336.83)
                >> g.SampleIndex.point.vector(value=position, index=index)
            )
            switch_1 = g.Compare.float.equal(tension_1, 0.0, 0.0).o.result.switch.integer(integer_math, 2)
            mesh_line = g.MeshLine((switch + switch_1).props(hide=True))
            sample_index_1 = (
                SPContinuitiesBezierIntern(Geometry=g.MeshLine(switch_1), **{"Target segment": target_segment_1, "Switch Target End": switch_target_end_1, "Switch End": True, "Continuity Level": continuity_end_1}, Tension=tension_1, Portion=portion_1).props(width=351.12)
                >> g.SampleIndex.point.vector(value=position, index=(index.o.index - integer_math).props(hide=True))
            )
            set_position = g.SetPosition(geometry=mesh_line, position=(g.Index() < switch).switch.vector(sample_index_1, sample_index))
        sp_continuities_bezier_intern = SPContinuitiesBezierIntern(Geometry=mesh_line, **{"Target segment": target_segment, "Switch Target End": switch_target_end, "Continuity Level": continuity_end_1}, Tension=tension, Portion=portion).props(width=336.83)
        sp_continuities_bezier_intern_1 = SPContinuitiesBezierIntern(Geometry=sp_continuities_bezier_intern, **{"Target segment": target_segment_1, "Switch Target End": switch_target_end_1, "Switch End": True, "Continuity Level": continuity_end_2}, Tension=tension_1, Portion=portion_1).props(width=351.12)
        switch_2 = g.Switch.geometry(True, set_position, sp_continuities_bezier_intern_1)

        switch_2 >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (1487.64, -444.67), "Frame", (("A", "Index.001", "Index"), ("B", "Switch.001", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.12, -304.85), "Frame", (("A", "Group Input", "Tension"), )),
            "Compare.002": ("FunctionNodeCompare", (32.73, -627.21), "Frame", (("A", "Group Input", "Tension#1"), )),
            "Frame": ("NodeFrame", (-729.53, 1395.56), None, ()),
            "Group Input": ("NodeGroupInput", (-918.51, -16.87), None, ()),
            "Group Output": ("NodeGroupOutput", (1940.12, -142.06), None, (("Geometry", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (748.91, -234.75), None, (("Continuity Level", "Group Input", "Continuity End 2"), ("Geometry", "Group.003", "Geometry"), ("Portion", "Group Input", "Portion#1"), ("Switch Target End", "Group Input", "Switch Target End#1"), ("Target segment", "Group Input", "Target Segment#1"), ("Tension", "Group Input", "Tension#1"), )),
            "Group.002": ("GeometryNodeGroup", (878.21, -756.45), "Frame", (("Continuity Level", "Group Input", "Continuity End 1"), ("Geometry", "Mesh Line.003", "Mesh"), ("Portion", "Group Input", "Portion#1"), ("Switch Target End", "Group Input", "Switch Target End#1"), ("Target segment", "Group Input", "Target Segment#1"), ("Tension", "Group Input", "Tension#1"), )),
            "Group.003": ("GeometryNodeGroup", (308.53, -29.67), None, (("Continuity Level", "Group Input", "Continuity End 1"), ("Geometry", "Mesh Line.002", "Mesh"), ("Portion", "Group Input", "Portion"), ("Switch Target End", "Group Input", "Switch Target End"), ("Target segment", "Group Input", "Target Segment"), ("Tension", "Group Input", "Tension"), )),
            "Group.004": ("GeometryNodeGroup", (886.02, -503.93), "Frame", (("Continuity Level", "Group Input", "Continuity End 1"), ("Geometry", "Mesh Line.001", "Mesh"), ("Portion", "Group Input", "Portion"), ("Switch Target End", "Group Input", "Switch Target End"), ("Target segment", "Group Input", "Target Segment"), ("Tension", "Group Input", "Tension"), )),
            "Index": ("GeometryNodeInputIndex", (1085.0, -1024.44), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (1291.29, -500.23), "Frame", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1300.12, -1041.41), "Frame", (("Value", "Index", "Index"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (36.93, -490.45), "Frame", (("Value", "Group Input", "Continuity End 1"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (474.54, -480.09), "Frame", (("Value", "Switch.001", "Output"), ("Value#1", "Switch.002", "Output"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (450.4, -35.99), "Frame", (("Count", "Switch.001", "Output"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (686.45, -352.26), "Frame", (("Count", "Integer Math.004", "Value"), )),
            "Mesh Line.003": ("GeometryNodeMeshLine", (470.44, -529.99), "Frame", (("Count", "Switch.002", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (1309.41, -805.73), "Frame", ()),
            "Sample Index": ("GeometryNodeSampleIndex", (1557.46, -632.94), "Frame", (("Geometry", "Group.004", "Geometry"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1550.25, -846.1), "Frame", (("Geometry", "Group.002", "Geometry"), ("Index", "Integer Math.002", "Value"), ("Value", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (2013.86, -589.62), "Frame", (("Geometry", "Mesh Line.002", "Mesh"), ("Position", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1829.33, -670.11), "Frame", (("False", "Sample Index.001", "Value"), ("Switch", "Compare", "Result"), ("True", "Sample Index", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (189.99, -311.91), "Frame", (("False", "Integer Math.003", "Value"), ("Switch", "Compare.001", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (192.6, -634.27), "Frame", (("False", "Integer Math.003", "Value"), ("Switch", "Compare.002", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (1698.51, -112.09), None, (("False", "Set Position", "Geometry"), ("True", "Group.001", "Geometry"), )),
        }