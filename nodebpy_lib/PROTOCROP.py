from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPTrimRangeBezierPatch import SPTrimRangeBezierPatch
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class PROTOCROP(CustomGeometryGroup):
    _name = "PROTO CROP"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.proto_crop", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_polygon = tree.inputs.geometry("Control Polygon")
        u = tree.inputs.vector("U", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        v = tree.inputs.vector("V", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        control_polygon_1 = tree.outputs.geometry("Control Polygon")

        with g.Frame("skip condition"):
            boolean_math = (g.Compare.float.equal(0.0, 1.0, 0.0001).props(hide=True).o.result & g.Compare.float.equal(0.0, 1.0, 0.0001).props(hide=True)).props(hide=True)
            boolean_math_1 = (g.Compare.float.equal(0.0, 1.0, 0.0001).props(hide=True).o.result & g.Compare.float.equal(0.0, 1.0, 0.0001).props(hide=True)).props(hide=True)
            sample_index = g.SampleIndex.point.boolean(value=g.NamedAttribute.vector("CP_any_order_surf").props(width=262.94).o.exists)
            boolean_math_2 = (boolean_math_1 & boolean_math).props(hide=True) | sample_index
        separate_geometry = g.SeparateGeometry.point(control_polygon, g.NamedAttribute.float("Trim Contour").o.attribute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=226.92)
        sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": 1, "U Count": sp_retrieve_grid_size.o.v_count, "V Count": sp_retrieve_grid_size.o.u_count}).props(width=150.19)
        sp_rotate_grid_index_1 = SPRotateGridIndex(**{"Side offset": 3, "U Count": sp_rotate_grid_index.o.u_count, "V Count": sp_rotate_grid_index.o.v_count}).props(width=150.19)
        sample_index_1 = g.SampleIndex.point.vector(separate_geometry.o.inverted, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
        sp_trim_range_bezier_patch = SPTrimRangeBezierPatch(CP=sample_index_1, **{"Start Parameter": (1.0 - g.Reroute(input=u.x).props(width=19.0)).props(hide=True), "End Parameter": g.Reroute(input=u.y).props(width=19.0), "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=251.42)
        sp_trim_range_bezier_patch_1 = SPTrimRangeBezierPatch(CP=sp_trim_range_bezier_patch.o.cp.point.at(sp_rotate_grid_index.o.index), **{"Start Parameter": (1.0 - g.Reroute(input=v.x).props(width=19.0)).props(hide=True), "End Parameter": g.Reroute(input=v.y).props(width=19.0), "U Count": sp_rotate_grid_index.o.v_count, "V Count": sp_rotate_grid_index.o.u_count}).props(width=247.68)
        set_position = g.SetPosition(geometry=separate_geometry.o.inverted, position=sp_trim_range_bezier_patch_1.o.cp.point.at(sp_rotate_grid_index_1.o.index))
        join_geometry = g.JoinGeometry((boolean_math_2.switch.geometry(set_position, separate_geometry.o.inverted), separate_geometry.o.selection))

        join_geometry >> control_polygon_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.004": ("FunctionNodeBooleanMath", (382.73, -75.44), "Frame.002", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (572.0, -129.59), "Frame.002", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Sample Index", "Value"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (381.18, -154.7), "Frame.002", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (386.61, -111.18), "Frame.002", (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Compare.005": ("FunctionNodeCompare", (210.7, -130.76), "Frame.002", ()),
            "Compare.006": ("FunctionNodeCompare", (210.7, -57.66), "Frame.002", ()),
            "Compare.007": ("FunctionNodeCompare", (210.7, -167.31), "Frame.002", ()),
            "Compare.008": ("FunctionNodeCompare", (210.7, -94.21), "Frame.002", ()),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1059.78, 108.18), None, (("Index", "Group.001", "Index"), ("Value", "Group.004", "CP"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1562.45, 103.02), None, (("Index", "Group.005", "Index"), ("Value", "Group.006", "CP"), )),
            "Frame.002": ("NodeFrame", (1108.59, 694.62), None, ()),
            "Group Input": ("NodeGroupInput", (-431.62, 120.31), None, ()),
            "Group Output": ("NodeGroupOutput", (2406.87, 222.81), None, (("Control Polygon", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (825.91, -167.28), None, (("U Count", "Group.003", "V Count"), ("V Count", "Group.003", "U Count"), )),
            "Group.003": ("GeometryNodeGroup", (150.11, -209.66), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group.004": ("GeometryNodeGroup", (665.7, 69.15), None, (("CP", "Sample Index.001", "Value"), ("End Parameter", "Reroute.001", "Output"), ("Start Parameter", "Math.001", "Value"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group.005": ("GeometryNodeGroup", (1377.81, -165.48), None, (("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Group.006": ("GeometryNodeGroup", (1237.27, 52.24), None, (("CP", "Evaluate at Index", "Value"), ("End Parameter", "Reroute.002", "Output"), ("Start Parameter", "Math.002", "Value"), ("U Count", "Group.001", "V Count"), ("V Count", "Group.001", "U Count"), )),
            "Index": ("GeometryNodeInputIndex", (106.32, 87.22), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2230.6, 230.07), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Switch.002", "Output"), )),
            "Math.001": ("ShaderNodeMath", (416.26, 22.84), None, (("Value#1", "Reroute", "Output"), )),
            "Math.002": ("ShaderNodeMath", (1072.75, -34.75), None, (("Value#1", "Reroute.003", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (73.57, -285.38), "Frame.002", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-425.31, 272.0), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (109.28, 125.21), None, ()),
            "Reroute": ("NodeReroute", (155.62, -47.57), None, (("Input", "Separate XYZ", "X"), )),
            "Reroute.001": ("NodeReroute", (155.62, -70.61), None, (("Input", "Separate XYZ", "Y"), )),
            "Reroute.002": ("NodeReroute", (155.62, -112.87), None, (("Input", "Separate XYZ.001", "Y"), )),
            "Reroute.003": ("NodeReroute", (155.62, -90.86), None, (("Input", "Separate XYZ.001", "X"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (377.95, -217.93), "Frame.002", (("Value", "Named Attribute", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (305.54, 112.87), None, (("Geometry", "Separate Geometry", "Inverted"), ("Index", "Index", "Index"), ("Value", "Position.001", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-228.23, 245.78), None, (("Geometry", "Group Input", "Control Polygon"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-197.39, 42.42), None, (("Vector", "Group Input", "U"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (-202.54, -112.07), None, (("Vector", "Group Input", "V"), )),
            "Set Position": ("GeometryNodeSetPosition", (1788.41, 198.1), None, (("Geometry", "Separate Geometry", "Inverted"), ("Position", "Evaluate at Index.001", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (1999.54, 142.9), None, (("False", "Set Position", "Geometry"), ("Switch", "Boolean Math.005", "Boolean"), ("True", "Separate Geometry", "Inverted"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.01, -36.08),
                "parent": "Frame.002",
                "links": [
                ],
            },
        ]