from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex


class SPBASISVIEWER(CustomGeometryGroup):
    _name = "SP - BASIS VIEWER"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_basis_viewer", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        basis_matrix = tree.inputs.float("Basis matrix", 0.5, min_value=-10_000.0, max_value=10_000.0)
        input = tree.inputs.integer("Input", 0)
        input_1 = tree.inputs.integer("Input", 0)
        scale_x = tree.inputs.float("Scale x", 0.1, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        scale_y = tree.inputs.float("Scale y", 7.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        t_index = tree.inputs.integer("t index", 0)
        basis_support = tree.inputs.geometry("Basis support")
        geometry = tree.outputs.geometry("Geometry")

        index = g.Index()
        sp_rotate_grid_index = SPRotateGridIndex(Index=index, **{"Side offset": 1, "U Count": input, "V Count": input_1}).props(width=249.61)
        math_1 = scale_x / input
        reroute = g.Reroute(input=scale_y).props(width=19.0)
        evaluate_at_index = g.CombineXYZ(x=math_1 * t_index, z=basis_matrix * reroute).o.vector.point.at(sp_rotate_grid_index.o.index)
        combine_xyz = g.CombineXYZ(x=math_1 * index, z=(basis_matrix.point.total(t_index) * reroute).props(hide=True))
        set_position = (
            g.Points(input_1)
            >> g.InstanceOnPoints(instance=g.MeshLine(input))
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SetPosition(position=evaluate_at_index)
        )
        set_position_1 = g.SetPosition(geometry=g.MeshLine(count=input, offset=(0.0, 0.0, 0.0)), position=g.SampleIndex.point.vector(basis_support, combine_xyz, g.Index()))
        join_geometry = g.JoinGeometry((set_position, set_position_1))

        join_geometry >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (-662.75, 426.81), None, (("Group ID", "Group Input", "t index"), ("Value", "Group Input", "Basis matrix"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-103.83, -83.92), None, (("X", "Math.001", "Value"), ("Z", "Math.003", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (-186.8, 430.74), None, (("X", "Math.002", "Value"), ("Z", "Math.004", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (99.21, -327.82), None, (("Index", "Group.007", "Index"), ("Value", "Combine XYZ", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-1127.59, 227.31), None, ()),
            "Group Output": ("NodeGroupOutput", (1224.74, -89.57), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (-284.93, -320.46), None, (("Index", "Index.001", "Index"), ("U Count", "Group Input", "Input"), ("V Count", "Group Input", "Input#1"), )),
            "Index": ("GeometryNodeInputIndex", (-186.48, 285.22), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-699.07, -501.84), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (343.8, 99.04), None, (("Instance", "Mesh Line.002", "Mesh"), ("Points", "Points.002", "Points"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1005.84, 110.65), None, (("Geometry", "Set Position", "Geometry"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-698.14, -11.82), None, (("Value", "Group Input", "Scale x"), ("Value#1", "Group Input", "Input"), )),
            "Math.001": ("ShaderNodeMath", (-308.33, 3.67), None, (("Value", "Math", "Value"), ("Value#1", "Group Input", "t index"), )),
            "Math.002": ("ShaderNodeMath", (-355.55, 167.15), None, (("Value", "Math", "Value"), ("Value#1", "Index.001", "Index"), )),
            "Math.003": ("ShaderNodeMath", (-309.02, -153.89), None, (("Value", "Group Input", "Basis matrix"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-417.29, 274.97), None, (("Value", "Accumulate Field", "Total"), ("Value#1", "Reroute.002", "Output"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (171.28, 54.91), None, (("Count", "Group Input", "Input"), )),
            "Mesh Line.003": ("GeometryNodeMeshLine", (-276.79, 750.82), None, (("Count", "Group Input", "Input"), )),
            "Points.002": ("GeometryNodePoints", (172.22, 248.09), None, (("Count", "Group Input", "Input#1"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (531.78, 91.29), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Reroute.002": ("NodeReroute", (-479.7, 28.89), None, (("Input", "Group Input", "Scale y"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (105.71, 493.43), None, (("Geometry", "Group Input", "Basis support"), ("Index", "Index", "Index"), ("Value", "Combine XYZ.003", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (710.08, 52.43), None, (("Geometry", "Realize Instances", "Geometry"), ("Position", "Evaluate at Index", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (335.0, 677.48), None, (("Geometry", "Mesh Line.003", "Mesh"), ("Position", "Sample Index", "Value"), )),
        }