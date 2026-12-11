from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPSetSegmentType import SPSetSegmentType


class SPArcFromLine(CustomGeometryGroup):
    _name = "SP - Arc from Line"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        point_1 = tree.inputs.vector("Point 1", (0.0, 0.0, 0.0), hide_value=True)
        point_2 = tree.inputs.vector("Point 2", (0.0, 0.0, 0.0), hide_value=True)
        reverse = tree.inputs.boolean("Reverse", False)
        output = tree.outputs.geometry("Output")

        vector = point_1 - point_2
        vector_math = g.CombineXYZ(x=(0.0 - vector.y).props(width=100.0, hide=True), y=vector.x).o.vector * 0.5
        vector_math_1 = reverse.switch.vector(vector_math, ((0.0, 0.0, 0.0) - vector_math).props(hide=True)) + g.Mix.vector(0.5, point_1, point_2).o.result_vector
        construct_curves = g.ConstructCurves(positions=g.CombineList(item_0=point_1, item_1=vector_math_1, item_2=point_2, data_type="VECTOR"), curve_offsets=g.CombineList(item_0=0, item_1=3, data_type="INT"))
        (
            SPSetSegmentType(**{"Segment CP": g.CurveToMesh(construct_curves)}, Type="Circle Arc", **{"Several segments": True}).props(width=240.0)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine List": ("GeometryNodeCombineList", (757.02, 527.4), None, (("0", "Group Input", "Point 1"), ("1", "Vector Math.001", "Vector"), ("2", "Group Input", "Point 2"), )),
            "Combine List.001": ("GeometryNodeCombineList", (987.66, 374.78), None, ()),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (-76.49, 221.5), None, (("X", "Math.002", "Value"), ("Y", "Separate XYZ", "X"), )),
            "Construct Curves": ("GeometryNodeConstructCurves", (1226.05, 462.86), None, (("Curve Offsets", "Combine List.001", "List"), ("Positions", "Combine List", "List"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (1396.66, 467.33), None, (("Curve", "Construct Curves", "Curves"), )),
            "Group Input": ("NodeGroupInput", (-997.13, 219.32), None, ()),
            "Group Output": ("NodeGroupOutput", (1839.04, 423.76), None, (("Output", "Group.009", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1572.32, 449.95), None, (("Segment CP", "Curve to Mesh.001", "Mesh"), )),
            "Math.002": ("ShaderNodeMath", (-209.86, 142.49), None, (("Value#1", "Separate XYZ", "Y"), )),
            "Mix.001": ("ShaderNodeMix", (-599.39, 80.73), None, (("A#1", "Group Input", "Point 1"), ("B#1", "Group Input", "Point 2"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-396.06, 213.93), None, (("Vector", "Vector Math", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (459.29, 256.83), None, (("False", "Vector Math.002", "Vector"), ("Switch", "Group Input", "Reverse"), ("True", "Vector Math.003", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-569.06, 207.3), None, (("Vector", "Group Input", "Point 1"), ("Vector#1", "Group Input", "Point 2"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (621.47, 199.01), None, (("Vector", "Switch", "Output"), ("Vector#1", "Mix.001", "Result#1"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (89.98, 238.47), None, (("Vector", "Combine XYZ.005", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (283.67, 147.07), None, (("Vector#1", "Vector Math.002", "Vector"), )),
        }