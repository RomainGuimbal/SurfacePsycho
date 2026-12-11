from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitWire import SPFitWire


class SPFitCurve(CustomGeometryGroup):
    _name = "SP - Fit Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_fit_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        parametrization = tree.inputs.menu("Parametrization", "Chord-length", optional_label=True)
        control_point_count = tree.inputs.integer("Control Point Count", 5, min_value=2, max_value=1000)
        clamped = tree.inputs.boolean("Clamped", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(parametrization, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3})
        (
            SPFitWire(**{"Sampled Wire": geometry, "Control Point Count": control_point_count}, Clamped=clamped, **{"Auto Knot Method": menu_switch.o.output}).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (1400.8, -456.92), None, ()),
            "Group Output": ("NodeGroupOutput", (2420.28, -448.11), None, (("Geometry", "Group.001", "Wire"), )),
            "Group.001": ("GeometryNodeGroup", (2029.99, -431.57), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("Clamped", "Group Input", "Clamped"), ("Control Point Count", "Group Input", "Control Point Count"), ("Sampled Wire", "Group Input", "Geometry"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (1681.51, -584.53), None, (("Menu", "Group Input", "Parametrization"), )),
        }