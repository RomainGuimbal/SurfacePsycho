from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPDoubleSpikeViewer import SPDoubleSpikeViewer


class SPColoredCross(CustomGeometryGroup):
    _name = "SP - Colored Cross"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_colored_cross", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        max_principal_direction = tree.inputs.vector("Max Principal Direction", (0.0, 0.0, 1.0), subtype="XYZ")
        min_principal_direction = tree.inputs.vector("Min Principal Direction", (0.0, 0.0, 1.0), subtype="XYZ")
        max_curvature = tree.inputs.float("Max Curvature", 1.0, min_value=-10_000.0, max_value=10_000.0)
        min_curvature = tree.inputs.float("Min Curvature", 1.0, min_value=-10_000.0, max_value=10_000.0)
        scale = tree.inputs.float("Scale", 0.0)
        geometry = tree.outputs.geometry("Geometry")

        compare = min_curvature < 0.0
        compare_1 = max_curvature < 0.0
        sp_double_spike_viewer = SPDoubleSpikeViewer(Points=points, Vector=max_principal_direction, Scale=(max_curvature * scale).props(hide=True), Color=(0.12002134, 0.10220002, 1.0, 1.0)).props(width=215.96)
        sp_double_spike_viewer_1 = SPDoubleSpikeViewer(Points=points, Vector=min_principal_direction, Scale=(min_curvature * scale).props(hide=True), Color=(1.0, 0.022297874, 0.1344346, 1.0)).props(width=215.96)
        with g.Frame("Place earlier for perfomances ?"):
            separate_geometry = (
                sp_double_spike_viewer_1
                >> g.SeparateGeometry.instance(selection=compare)
            )
            separate_geometry_1 = (
                sp_double_spike_viewer
                >> g.SeparateGeometry.instance(selection=compare_1)
            )
            join_geometry = g.JoinGeometry((separate_geometry_1.o.inverted, separate_geometry_1.o.selection, separate_geometry.o.inverted, separate_geometry.o.selection))

        join_geometry >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-282.25, -471.96), None, (("A", "Group Input", "Min Curvature"), )),
            "Compare.001": ("FunctionNodeCompare", (-279.55, -305.97), None, (("A", "Group Input", "Max Curvature"), )),
            "Frame": ("NodeFrame", (172.06, 168.27), None, ()),
            "Group Input": ("NodeGroupInput", (-810.17, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (890.65, -1.72), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (-312.89, 121.38), None, (("Points", "Group Input", "Points"), ("Scale", "Math", "Value"), ("Vector", "Group Input", "Max Principal Direction"), )),
            "Group.007": ("GeometryNodeGroup", (-316.39, -79.61), None, (("Points", "Group Input", "Points"), ("Scale", "Math.001", "Value"), ("Vector", "Group Input", "Min Principal Direction"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (240.11, -160.0), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Separate Geometry.001", "Inverted"), ("Geometry", "Separate Geometry.001", "Selection"), )),
            "Math": ("ShaderNodeMath", (-519.34, -47.49), None, (("Value", "Group Input", "Max Curvature"), ("Value#1", "Group Input", "Scale"), )),
            "Math.001": ("ShaderNodeMath", (-512.64, -168.8), None, (("Value", "Group Input", "Min Curvature"), ("Value#1", "Group Input", "Scale"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (32.86, -225.86), "Frame", (("Geometry", "Group.007", "Instances"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (30.12, -56.07), "Frame", (("Geometry", "Group.006", "Instances"), ("Selection", "Compare.001", "Result"), )),
        }