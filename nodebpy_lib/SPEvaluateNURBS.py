from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class SPEvaluateNURBS(CustomGeometryGroup):
    _name = "SP - Evaluate NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_evaluate_nurbs", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        cp_count = tree.inputs.integer("CP Count", 0)
        cp_index = tree.inputs.integer("CP Index", 0)
        t_index = tree.inputs.integer("t Index", 0)
        parametric_space_geom = tree.inputs.geometry("Parametric Space Geom")
        basis_support = tree.inputs.geometry("Basis support", description="Size : Parametric P Count x CP Count")
        basis = tree.inputs.float("Basis", 0.0)
        evaluated_geom = tree.outputs.geometry("Evaluated Geom")

        sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": g.DomainSize(parametric_space_geom).o.point_count, "n (col count)": cp_count}, Matrix=basis)
        integer_math = (g.Index().props(width=100.0, hide=True).o.index * cp_count).props(width=100.0, hide=True)
        _random_value = g.RandomValue.float(id=sp_matrix_viewer.o.value)
        reroute = g.Reroute(input=g.Reroute(input=basis_support).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=t_index).props(width=19.0)
        reroute_2 = g.Reroute(input=basis).props(width=19.0)
        sample_index = g.SampleIndex.point.float(reroute, reroute_2.o.output.point.total(reroute_1).props(hide_outputs=["Leading", "Trailing"]), integer_math).props(hide=True)
        vector_math = (g.SampleIndex.point.vector(control_geom, g.Position(), cp_index).props(hide=True).o.value * reroute_2).props(hide=True)
        sample_index_1 = g.SampleIndex.point.vector(reroute, vector_math.point.total(reroute_1).props(hide_outputs=["Leading", "Trailing"]), integer_math).props(hide=True)
        set_position = g.SetPosition(geometry=parametric_space_geom, position=(sample_index_1.o.value / sample_index).props(hide=True)).props(hide=True)
        viewer = g.Viewer()
        viewer.items.geometry(name="Geometry")
        viewer.items.float(name="Value")

        set_position >> evaluated_geom

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (-129.53, -68.2), None, (("Group ID", "Reroute.014", "Output"), ("Value", "Reroute.019", "Output"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (-125.84, 93.46), None, (("Group ID", "Reroute.014", "Output"), ("Value", "Vector Math", "Vector"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-497.94, 574.04), None, (("Geometry", "Group Input", "Parametric Space Geom"), )),
            "Group": ("GeometryNodeGroup", (-184.64, 605.51), None, (("Matrix", "Group Input", "Basis"), ("m (row count)", "Domain Size", "Point Count"), ("n (col count)", "Group Input", "CP Count"), )),
            "Group Input": ("NodeGroupInput", (-1004.32, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (803.62, -47.6), None, (("Evaluated Geom", "Set Position.001", "Geometry"), )),
            "Index.003": ("GeometryNodeInputIndex", (-104.59, -256.74), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-104.19, -291.18), None, (("Value", "Index.003", "Index"), ("Value#1", "Group Input", "CP Count"), )),
            "Position": ("GeometryNodeInputPosition", (-673.86, 42.86), None, ()),
            "Random Value": ("FunctionNodeRandomValue", (313.29, 527.68), None, (("ID", "Group", "Value"), )),
            "Reroute": ("NodeReroute", (-636.34, 154.09), None, (("Input", "Group Input", "Basis support"), )),
            "Reroute.013": ("NodeReroute", (88.9, 158.71), None, (("Input", "Reroute", "Output"), )),
            "Reroute.014": ("NodeReroute", (-189.08, -84.16), None, (("Input", "Group Input", "t Index"), )),
            "Reroute.019": ("NodeReroute", (-343.62, -176.52), None, (("Input", "Group Input", "Basis"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-496.18, -34.32), None, (("Geometry", "Group Input", "Control Geom"), ("Index", "Group Input", "CP Index"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (149.66, 117.19), None, (("Geometry", "Reroute.013", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Accumulate Field.001", "Total"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (144.22, -110.44), None, (("Geometry", "Reroute.013", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (569.34, -73.28), None, (("Geometry", "Group Input", "Parametric Space Geom"), ("Position", "Vector Math.004", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-299.82, 5.85), None, (("Scale", "Reroute.019", "Output"), ("Vector", "Sample Index", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (364.48, -83.21), None, (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.005", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (475.44, 630.14), None, ()),
        }