from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPlotSplineBasisMatrix(CustomGeometryGroup):
    _name = "SP - Plot Spline Basis Matrix"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_basis_viewer", "show_modifier_manage_panel": False}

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
        math_1 = scale_x / input
        with g.Frame("rotate index"):
            math_2 = g.Math.multiply(input, input_1)
            reroute = g.Reroute(input=input).props(width=19.0)
            reroute_1 = g.Reroute(input=index.o.index).props(width=19.0)
            map_range = (reroute_1.o.output + 0.5).map_range(from_max=math_2, to_min=math_2, to_max=0.0, clamp=False)
            math_3 = (map_range.floor() % reroute).props(label="U") * g.Reroute(input=input_1).props(width=19.0)
            math_4 = math_3 + g.Math.snap(reroute_1, reroute).o.value / reroute
        reroute_2 = g.Reroute(input=scale_y).props(width=19.0)
        combine_xyz = g.CombineXYZ(x=math_1 * index, z=(basis_matrix.point.total(t_index) * reroute_2).props(hide=True))
        set_position = (
            g.Points(input_1)
            >> g.InstanceOnPoints(instance=g.MeshLine(input))
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SetPosition(position=g.CombineXYZ(x=math_1 * t_index, z=basis_matrix * reroute_2).o.vector.point.at(math_4))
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
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (99.21, -327.82), None, (("Index", "Math.009", "Value"), ("Value", "Combine XYZ", "Vector"), )),
            "Frame": ("NodeFrame", (-595.77, -550.02), None, ()),
            "Group Input": ("NodeGroupInput", (-1127.59, 227.31), None, ()),
            "Group Output": ("NodeGroupOutput", (1224.74, -89.57), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-186.48, 285.22), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-1296.78, -649.17), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (343.8, 99.04), None, (("Instance", "Mesh Line.002", "Mesh"), ("Points", "Points.002", "Points"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1005.84, 110.65), None, (("Geometry", "Set Position", "Geometry"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Map Range.002": ("ShaderNodeMapRange", (348.98, -103.83), "Frame", (("From Max", "Math.010", "Value"), ("To Min", "Math.010", "Value"), ("Value", "Math.012", "Value"), )),
            "Math": ("ShaderNodeMath", (-698.14, -11.82), None, (("Value", "Group Input", "Scale x"), ("Value#1", "Group Input", "Input"), )),
            "Math.001": ("ShaderNodeMath", (-308.33, 3.67), None, (("Value", "Math", "Value"), ("Value#1", "Group Input", "t index"), )),
            "Math.002": ("ShaderNodeMath", (-355.55, 167.15), None, (("Value", "Math", "Value"), ("Value#1", "Index.001", "Index"), )),
            "Math.003": ("ShaderNodeMath", (-309.02, -153.89), None, (("Value", "Group Input", "Basis matrix"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-417.29, 274.97), None, (("Value", "Accumulate Field", "Total"), ("Value#1", "Reroute.002", "Output"), )),
            "Math.005": ("ShaderNodeMath", (591.27, -182.02), "Frame", (("Value", "Math.011", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.006": ("ShaderNodeMath", (768.1, -391.04), "Frame", (("Value", "Math.007", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.007": ("ShaderNodeMath", (590.83, -391.84), "Frame", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.008": ("ShaderNodeMath", (774.55, -186.41), "Frame", (("Value", "Math.005", "Value"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.009": ("ShaderNodeMath", (982.33, -277.64), "Frame", (("Value", "Math.008", "Value"), ("Value#1", "Math.006", "Value"), )),
            "Math.010": ("ShaderNodeMath", (161.48, -212.35), "Frame", (("Value", "Group Input", "Input"), ("Value#1", "Group Input", "Input#1"), )),
            "Math.011": ("ShaderNodeMath", (529.79, -35.99), "Frame", (("Value", "Map Range.002", "Result"), )),
            "Math.012": ("ShaderNodeMath", (161.97, -56.92), "Frame", (("Value", "Reroute.004", "Output"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (171.28, 54.91), None, (("Count", "Group Input", "Input"), )),
            "Mesh Line.003": ("GeometryNodeMeshLine", (-276.79, 750.82), None, (("Count", "Group Input", "Input"), )),
            "Points.002": ("GeometryNodePoints", (172.22, 248.09), None, (("Count", "Group Input", "Input#1"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (531.78, 91.29), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Reroute.001": ("NodeReroute", (498.92, -386.41), "Frame", (("Input", "Group Input", "Input"), )),
            "Reroute.002": ("NodeReroute", (-479.7, 28.89), None, (("Input", "Group Input", "Scale y"), )),
            "Reroute.003": ("NodeReroute", (502.72, -408.49), "Frame", (("Input", "Group Input", "Input#1"), )),
            "Reroute.004": ("NodeReroute", (35.21, -362.87), "Frame", (("Input", "Index.001", "Index"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (105.71, 493.43), None, (("Geometry", "Group Input", "Basis support"), ("Index", "Index", "Index"), ("Value", "Combine XYZ.003", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (710.08, 52.43), None, (("Geometry", "Realize Instances", "Geometry"), ("Position", "Evaluate at Index", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (335.0, 677.48), None, (("Geometry", "Mesh Line.003", "Mesh"), ("Position", "Sample Index", "Value"), )),
        }