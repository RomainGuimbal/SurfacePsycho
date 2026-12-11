from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Max_int import Max_int


class Filter_corner(CustomGeometryGroup):
    _name = ".filter_corner"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        base_corner_index = tree.inputs.integer("Base Corner Index", 0)
        candidate_corner_index = tree.inputs.integer("Candidate Corner Index", 0)
        corner_index = tree.outputs.integer("Corner Index")

        compare = g.Compare.integer.equal(g.VertexOfCorner(base_corner_index), g.VertexOfCorner(candidate_corner_index)).props(hide=True)
        boolean_math = (compare.o.result & g.Compare.integer.not_equal(base_corner_index, candidate_corner_index).props(hide=True)).props(hide=True)
        (
            boolean_math.switch.integer(Max_int(), candidate_corner_index).props(hide=True)
            >> corner_index
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (0.0, -20.0), None, (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Compare.007": ("FunctionNodeCompare", (-160.0, 80.0), None, (("A", "Vertex of Corner.007", "Vertex Index"), ("B", "Vertex of Corner.004", "Vertex Index"), )),
            "Compare.008": ("FunctionNodeCompare", (-340.0, -40.0), None, (("A", "Group Input", "Base Corner Index"), ("B", "Group Input", "Candidate Corner Index"), )),
            "Group Input": ("NodeGroupInput", (-560.0, -20.0), None, ()),
            "Group Output": ("NodeGroupOutput", (360.0, -40.0), None, (("Corner Index", "Switch.005", "Output"), )),
            "Integer.002": ("GeometryNodeGroup", (0.0, -100.0), None, ()),
            "Switch.005": ("GeometryNodeSwitch", (180.0, -60.0), None, (("False", "Integer.002", "Maximum"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input", "Candidate Corner Index"), )),
            "Vertex of Corner.004": ("GeometryNodeVertexOfCorner", (-340.0, 60.0), None, (("Corner Index", "Group Input", "Candidate Corner Index"), )),
            "Vertex of Corner.007": ("GeometryNodeVertexOfCorner", (-340.0, 160.0), None, (("Corner Index", "Group Input", "Base Corner Index"), )),
        }