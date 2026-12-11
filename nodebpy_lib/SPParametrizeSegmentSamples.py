from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPUniformParametrization import SPUniformParametrization
from nodebpy_lib.utils.knot_and_param.SPCentripetalParametrization import SPCentripetalParametrization
from nodebpy_lib.utils.knot_and_param.SPChebyshevParametrization import SPChebyshevParametrization
from nodebpy_lib.utils.knot_and_param.SPChordLengthParametrization import SPChordLengthParametrization
from nodebpy_lib.utils.knot_and_param.SPFoleyParametrization import SPFoleyParametrization


class SPParametrizeSegmentSamples(CustomGeometryGroup):
    _name = "SP - Parametrize Segment Samples"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_parametrize_segment_samples", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        method = tree.inputs.integer("Method", 0, description="Uniform | Chord-Length | Centripetal", min_value=0, max_value=4, structure_type="SINGLE", force_non_field=True)
        t_k = tree.outputs.float("t_k")
        is_symmetric = tree.outputs.boolean("Is Symmetric")

        reroute = g.Reroute(input=method).props(width=19.0)
        (
            (g.Compare.integer.equal(reroute, 0).o.result | g.Compare.integer.equal(reroute, 3))
            >> is_symmetric
        )
        (
            g.IndexSwitch.float(reroute, (SPUniformParametrization(Input=segment_cp).props(width=250.61), SPChordLengthParametrization(**{"Segment CP": segment_cp}).props(width=242.66), SPCentripetalParametrization(**{"Segment CP": segment_cp}).props(width=251.94), SPChebyshevParametrization(Input=segment_cp).props(width=260.36), SPFoleyParametrization(Input=segment_cp).props(width=250.61)))
            >> t_k
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1511.88, -381.75), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (1285.76, -353.61), None, (("A", "Reroute", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (1284.34, -512.68), None, (("A", "Reroute", "Output"), )),
            "Group": ("GeometryNodeGroup", (577.15, -88.44), None, (("Segment CP", "Group Input", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (228.85, -143.33), None, ()),
            "Group Output": ("NodeGroupOutput", (1806.21, -19.63), None, (("Is Symmetric", "Boolean Math", "Boolean"), ("t_k", "Index Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (577.15, -201.69), None, (("Segment CP", "Group Input", "Segment CP"), )),
            "Group.002": ("GeometryNodeGroup", (577.15, 34.79), None, (("Input", "Group Input", "Segment CP"), )),
            "Group.003": ("GeometryNodeGroup", (569.53, -317.58), None, (("Input", "Group Input", "Segment CP"), )),
            "Group.004": ("GeometryNodeGroup", (577.64, -444.83), None, (("Input", "Group Input", "Segment CP"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1289.95, -95.56), None, (("0", "Group.002", "Value"), ("1", "Group", "Value"), ("2", "Group.001", "Value"), ("3", "Group.003", "Value"), ("4", "Group.004", "Value"), ("Index", "Reroute", "Output"), )),
            "Reroute": ("NodeReroute", (1204.07, -226.91), None, (("Input", "Group Input", "Method"), )),
        }