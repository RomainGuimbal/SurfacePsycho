from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPGradientMap(CustomGeometryGroup):
    _name = "SP - Gradient Map"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_gradient_map", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        direction = tree.inputs.menu("Direction", "U", expanded=True, optional_label=True)
        invert = tree.inputs.boolean("Invert", False)
        sharpness = tree.inputs.float("Sharpness", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        mid_value_position = tree.inputs.float("Mid value Position", 0.5, min_value=0.0, max_value=1.0, subtype="FACTOR")
        minimum = tree.inputs.float("Minimum", 0.0, min_value=-10_000.0, max_value=10_000.0)
        maximum = tree.inputs.float("Maximum", 1.0, min_value=-10_000.0, max_value=10_000.0)
        output_gradient = tree.inputs.string("Output Gradient", "Gradient", description="Use it as influence map on other nodes")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": geometry})
        sp_grid_uv_map = SPGridUVMap(**{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=173.42)
        switch = g.MenuSwitch.boolean(direction, {"U": False, "V": True}).o.output.switch.float(sp_grid_uv_map.o.uv_map.x, sp_grid_uv_map.o.uv_map.y)
        switch_1 = invert.switch.float(switch, switch.map_range(to_min=1.0, to_max=0.0))
        with g.Frame():
            map_range = mid_value_position.map_range(to_min=0.01, to_max=0.99)
            math_1 = ((1.0 + map_range) / (1.0 - map_range) - 1.0) * 0.5
            math_2 = 1.0 - (1.0 - abs(switch_1) ** math_1) ** (1.0 / math_1)
        with g.Frame():
            map_range_1 = sharpness.map_range(-1.0, to_min=1.0, to_max=0.0, clamp=False).map_range(to_min=0.01, to_max=0.99)
            reroute = g.Reroute(input=map_range_1).props(width=19.0)
            math_3 = ((1.0 + reroute) / (1.0 - reroute) - 1.0) * 0.5
            math_4 = math_2 - 0.5
            math_5 = (1.0 - math_4.sign() * ((1.0 - abs(math_4 * 2.0) ** math_3) ** (1.0 / math_3) - 1.0)) * 0.5
        (
            (geometry >> g.StoreNamedAttribute.point.float(name=output_gradient, value=math_5.map_range(to_min=minimum, to_max=maximum, clamp=False))).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (1325.65, -1018.06), None, ()),
            "Frame.001": ("NodeFrame", (173.65, -577.06), None, ()),
            "Group Input": ("NodeGroupInput", (-937.24, -683.14), None, ()),
            "Group Output": ("NodeGroupOutput", (4854.66, -708.6), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-695.95, -327.45), None, (("Mesh Grid", "Group Input", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-533.15, -306.64), None, (("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Map Range": ("ShaderNodeMapRange", (75.01, -307.11), None, (("Value", "Switch.001", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (206.14, -218.04), "Frame", (("Value", "Map Range.002", "Result"), )),
            "Map Range.002": ("ShaderNodeMapRange", (30.01, -215.24), "Frame", (("Value", "Group Input", "Sharpness"), )),
            "Map Range.003": ("ShaderNodeMapRange", (30.03, -115.86), "Frame.001", (("Value", "Group Input", "Mid value Position"), )),
            "Map Range.004": ("ShaderNodeMapRange", (4292.86, -894.96), None, (("To Max", "Group Input.001", "Maximum"), ("To Min", "Group Input.001", "Minimum"), ("Value", "Math.015", "Value"), )),
            "Math": ("ShaderNodeMath", (1576.09, -274.37), "Frame", (("Value", "Math.013", "Value"), ("Value#1", "Math.011", "Value"), )),
            "Math.001": ("ShaderNodeMath", (482.73, -162.79), "Frame", (("Value#1", "Reroute", "Output"), )),
            "Math.002": ("ShaderNodeMath", (670.42, -234.16), "Frame", (("Value", "Math.001", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1737.82, -274.37), "Frame", (("Value#1", "Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (827.21, -234.16), "Frame", (("Value", "Math.002", "Value"), )),
            "Math.005": ("ShaderNodeMath", (486.25, -319.86), "Frame", (("Value#1", "Reroute", "Output"), )),
            "Math.006": ("ShaderNodeMath", (2103.78, -30.27), "Frame", (("Value", "Math.016", "Value"), )),
            "Math.007": ("ShaderNodeMath", (1934.62, -166.88), "Frame", (("Value", "Math.003", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.008": ("ShaderNodeMath", (1743.48, -117.96), "Frame", (("Value#1", "Math.011", "Value"), )),
            "Math.009": ("ShaderNodeMath", (2098.44, -166.88), "Frame", (("Value", "Math.007", "Value"), )),
            "Math.010": ("ShaderNodeMath", (2331.43, -154.91), "Frame", (("Value", "Math.006", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.011": ("ShaderNodeMath", (983.99, -234.16), "Frame", (("Value", "Math.004", "Value"), )),
            "Math.012": ("ShaderNodeMath", (230.24, -74.86), "Frame.001", (("Value#1", "Map Range.003", "Result"), )),
            "Math.013": ("ShaderNodeMath", (1414.35, -283.72), "Frame", (("Value", "Math.017", "Value"), )),
            "Math.014": ("ShaderNodeMath", (2495.26, -154.91), "Frame", (("Value#1", "Math.010", "Value"), )),
            "Math.015": ("ShaderNodeMath", (2659.08, -154.91), "Frame", (("Value", "Math.014", "Value"), )),
            "Math.016": ("ShaderNodeMath", (999.43, -73.76), "Frame", (("Value", "Math.030", "Value"), )),
            "Math.017": ("ShaderNodeMath", (1252.61, -274.37), "Frame", (("Value", "Math.016", "Value"), )),
            "Math.021": ("ShaderNodeMath", (233.76, -231.93), "Frame.001", (("Value#1", "Map Range.003", "Result"), )),
            "Math.022": ("ShaderNodeMath", (731.5, -146.23), "Frame.001", (("Value", "Math.023", "Value"), )),
            "Math.023": ("ShaderNodeMath", (574.72, -146.23), "Frame.001", (("Value", "Math.024", "Value"), )),
            "Math.024": ("ShaderNodeMath", (417.93, -146.23), "Frame.001", (("Value", "Math.012", "Value"), ("Value#1", "Math.021", "Value"), )),
            "Math.026": ("ShaderNodeMath", (1682.13, -78.95), "Frame.001", (("Value", "Math.029", "Value"), ("Value#1", "Math.032", "Value"), )),
            "Math.027": ("ShaderNodeMath", (1161.86, -195.79), "Frame.001", (("Value", "Switch", "Output"), )),
            "Math.028": ("ShaderNodeMath", (1323.59, -186.44), "Frame.001", (("Value", "Math.027", "Value"), ("Value#1", "Math.022", "Value"), )),
            "Math.029": ("ShaderNodeMath", (1485.33, -186.44), "Frame.001", (("Value#1", "Math.028", "Value"), )),
            "Math.030": ("ShaderNodeMath", (1871.67, -64.57), "Frame.001", (("Value#1", "Math.026", "Value"), )),
            "Math.032": ("ShaderNodeMath", (1490.99, -30.04), "Frame.001", (("Value#1", "Math.022", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-378.78, -553.68), None, (("Menu", "Group Input", "Direction"), )),
            "Reroute": ("NodeReroute", (394.96, -328.84), "Frame", (("Input", "Map Range.001", "Result"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-336.54, -316.1), None, (("Vector", "Group.002", "UV Map"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (4555.7, -706.0), None, (("Geometry", "Group Input.001", "Geometry"), ("Name", "Group Input.001", "Output Gradient"), ("Value", "Map Range.004", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (246.94, -187.86), None, (("False", "Switch.001", "Output"), ("Switch", "Group Input", "Invert"), ("True", "Map Range", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (-141.89, -229.2), None, (("False", "Separate XYZ", "X"), ("Switch", "Menu Switch", "Output"), ("True", "Separate XYZ", "Y"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (3963.43, -676.23),
                "parent": None,
                "links": [
                    ("Geometry", "Store Named Attribute.001", "Geometry"),
                    ("Maximum", "Map Range.004", "To Max"),
                    ("Minimum", "Map Range.004", "To Min"),
                    ("Output Gradient", "Store Named Attribute.001", "Name"),
                ],
            },
        ]