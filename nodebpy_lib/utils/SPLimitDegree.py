from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLimitDegree(CustomGeometryGroup):
    _name = "SP - Limit Degree"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_limit_degree", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        geom_info_1 = tree.outputs.bundle("Geom Info")

        separate_bundle = g.SeparateBundle(geom_info, define_signature=True)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        degree_u = separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        degree_v = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        clamped_u = separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        clamped_v = separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        cyclic_u = separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        cyclic_v = separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        integer_math = g.IntegerMath.subtract(u_count.output, g.BooleanMath.not_and(clamped_u.output, cyclic_u.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        integer_math_1 = g.IntegerMath.subtract(v_count.output, g.BooleanMath.not_and(clamped_v.output, cyclic_v.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        integer_math_2 = degree_u.output.min(integer_math).props(width=100.0, hide=True)
        integer_math_3 = degree_v.output.min(integer_math_1).props(width=100.0, hide=True).min(25).props(width=100.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(grid.output, "Grid")
        combine_bundle.items.integer(integer_math_2.min(25).props(width=100.0), "Degree U")
        combine_bundle.items.integer(integer_math_3, "Degree V")
        combine_bundle.items.integer(u_count.output, "U Count")
        combine_bundle.items.integer(v_count.output, "V Count")
        combine_bundle.items.boolean(clamped_u.output, "Clamped U")
        combine_bundle.items.boolean(clamped_v.output, "Clamped V")
        combine_bundle.items.boolean(cyclic_u.output, "Cyclic U")
        combine_bundle.items.boolean(cyclic_v.output, "Cyclic V")
        _warning = g.Warning(show=integer_math_2 > 25, message="Degree cannot exceed 25").props(width=174.53)

        combine_bundle.o.bundle >> geom_info_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.006": ("FunctionNodeBooleanMath", (194.01, -192.11), None, (("Boolean", "Separate Bundle", "Clamped U"), ("Boolean#1", "Separate Bundle", "Cyclic U"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (193.5, -227.57), None, (("Boolean", "Separate Bundle", "Clamped V"), ("Boolean#1", "Separate Bundle", "Cyclic V"), )),
            "Combine Bundle": ("NodeCombineBundle", (854.04, -120.08), None, (("Clamped U", "Separate Bundle", "Clamped U"), ("Clamped V", "Separate Bundle", "Clamped V"), ("Cyclic U", "Separate Bundle", "Cyclic U"), ("Cyclic V", "Separate Bundle", "Cyclic V"), ("Degree U", "Integer Math.004", "Value"), ("Degree V", "Integer Math.005", "Value"), ("Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (623.75, 278.5), None, (("A", "Integer Math.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-422.33, -255.89), None, ()),
            "Group Output": ("NodeGroupOutput", (1062.44, -113.89), None, (("Geom Info", "Combine Bundle", "Bundle"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (359.37, -64.4), None, (("Value", "Separate Bundle", "U Count"), ("Value#1", "Boolean Math.006", "Boolean"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (358.64, -97.06), None, (("Value", "Separate Bundle", "V Count"), ("Value#1", "Boolean Math.007", "Boolean"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (480.88, 22.86), None, (("Value", "Separate Bundle", "Degree V"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (480.35, 55.41), None, (("Value", "Separate Bundle", "Degree U"), ("Value#1", "Integer Math", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (636.11, 110.11), None, (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (632.36, -20.84), None, (("Value", "Integer Math.002", "Value"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-171.05, -164.75), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Warning": ("GeometryNodeWarning", (789.33, 278.79), None, (("Show", "Compare", "Result"), )),
        }