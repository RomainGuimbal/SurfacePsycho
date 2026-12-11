from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchFast import SPEvaluateBezierPatchFast
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop


class SPEvaluateBezierPatch(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_evaluate_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        n_3d_mesh = tree.outputs.geometry("3D Mesh")

        sp_evaluate_bezier_patch_fast = SPEvaluateBezierPatchFast(Input=control_grid, **{"U Count": u_count, "V Count": v_count}, Geometry=uv_mesh).props(width=224.88, mute=True)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": control_grid, "U Count": u_count, "V Count": v_count, "UV Space Geometry": uv_mesh}).props(width=224.88)
        with g.Frame():
            reroute = g.Reroute(input=u_count).props(width=19.0)
            reroute_1 = g.Reroute(input=v_count).props(width=19.0)
            boolean_math = ((reroute.o.output.max(reroute_1) > 13) | (reroute.o.output.min(reroute_1) > 6)).props(width=100.0, hide=True)
            sample_index = g.SampleIndex.point.boolean(control_grid, g.NamedAttribute.float("Weight").o.exists).props(hide=True)
            boolean_math_1 = (sample_index.o.value | boolean_math).props(width=100.0, hide=True)
        reroute_2 = g.Reroute(input=sp_evaluate_bezier_patch_loop.o.geometry).props(width=19.0)
        _reroute_3 = g.Reroute().props(label="Need slight maintenance", width=19.0)
        _switch = boolean_math_1.switch.geometry(sp_evaluate_bezier_patch_fast, reroute_2).props(hide=True)
        _viewer = g.Viewer()

        reroute_2 >> n_3d_mesh

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (477.9, -188.47), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (633.8, -366.64), "Frame.001", (("Boolean", "Sample Index.004", "Value"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (260.63, -30.29), "Frame.001", (("A", "Integer Math.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (259.75, -183.53), "Frame.001", (("A", "Integer Math", "Value"), )),
            "Frame.001": ("NodeFrame", (-596.94, 420.35), None, ()),
            "Group Input": ("NodeGroupInput", (-940.63, -93.46), None, ()),
            "Group Output": ("NodeGroupOutput", (478.14, -159.28), None, (("3D Mesh", "Reroute", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (-433.1, -39.36), None, (("Geometry", "Group Input", "UV Mesh"), ("Input", "Group Input", "Control Grid"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Group.009": ("GeometryNodeGroup", (-436.61, -249.48), None, (("Control Grid", "Group Input", "Control Grid"), ("U Count", "Group Input", "U Count"), ("UV Space Geometry", "Group Input", "UV Mesh"), ("V Count", "Group Input", "V Count"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (92.5, -248.84), "Frame.001", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (88.49, -105.3), "Frame.001", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (603.1, -177.05), "Frame.001", ()),
            "Reroute": ("NodeReroute", (201.15, -217.38), None, (("Input", "Group.009", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (-130.13, -126.64), None, ()),
            "Reroute.004": ("NodeReroute", (35.21, -293.56), "Frame.001", (("Input", "Group Input", "U Count"), )),
            "Reroute.005": ("NodeReroute", (44.93, -315.11), "Frame.001", (("Input", "Group Input", "V Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (600.22, -317.09), "Frame.001", (("Geometry", "Group Input", "Control Grid"), ("Value", "Named Attribute", "Exists"), )),
            "Switch.004": ("GeometryNodeSwitch", (285.12, -172.93), None, (("False", "Group.007", "Geometry"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Reroute", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-145.96, -156.41), None, ()),
        }