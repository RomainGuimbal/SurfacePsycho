from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.knot_and_param.SPDemultiplyKnot import SPDemultiplyKnot


class SPKnotPositionFromUnique(CustomGeometryGroup):
    _name = "SP - Knot Position from Unique"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_knot_position_from_unique", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        multiplicity_length = tree.inputs.integer("Multiplicity Length", 23, min_value=0)
        unique_knot_position = tree.inputs.integer("Unique Knot position", 0)
        knot_position = tree.outputs.integer("Knot position")

        sp_demultiply_knot = SPDemultiplyKnot(**{"Unique Knot": (g.Index() <= unique_knot_position).props(hide=True)}, Multiplicity=multiplicity, **{"Multiplicity Length": multiplicity_length}).props(width=194.36)
        attribute_statistic = g.AttributeStatistic.point.float(geometry, attribute=sp_demultiply_knot).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        float_to_integer = g.FloatToInteger(float=attribute_statistic.o.sum, rounding_mode="FLOOR").props(hide=True)
        (float_to_integer.o.integer - 1).props(hide=True) >> knot_position
        _reroute = g.Reroute().props(label="when identical, last knot with val", width=18.0)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (224.46, 89.02), None, (("Attribute", "Group.009", "Knot"), ("Geometry", "Group Input", "Geometry"), )),
            "Compare.013": ("FunctionNodeCompare", (-189.94, -108.02), None, (("A", "Index.010", "Index"), ("B", "Group Input", "Unique Knot position"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (410.58, 65.32), None, (("Float", "Attribute Statistic", "Sum"), )),
            "Group Input": ("NodeGroupInput", (-434.98, 27.4), None, ()),
            "Group Output": ("NodeGroupOutput", (711.29, 40.06), None, (("Knot position", "Integer Math.046", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (-2.56, -25.64), None, (("Multiplicity", "Group Input", "Multiplicity"), ("Multiplicity Length", "Group Input", "Multiplicity Length"), ("Unique Knot", "Compare.013", "Result"), )),
            "Index.010": ("GeometryNodeInputIndex", (-183.5, -43.5), None, ()),
            "Integer Math.046": ("FunctionNodeIntegerMath", (405.46, 25.44), None, (("Value", "Float to Integer.001", "Integer"), )),
            "Reroute.020": ("NodeReroute", (597.79, -46.87), None, ()),
        }