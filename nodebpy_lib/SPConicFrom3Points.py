from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPConicFrom3Points(CustomGeometryGroup):
    _name = "SP - Conic from 3 Points"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        factor = tree.inputs.float("Factor", 0.5, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry = tree.outputs.geometry("Geometry")

        compare = g.Compare.integer.equal(g.Index(), 1)
        position = g.Position()
        reroute = g.Reroute(input=factor).props(label="s", width=9.5)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=9.5)
        math_1 = (1.0 - reroute_1).props(width=100.0, hide=True)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=9.5)
        with g.Frame("TODO"):
            _reroute_3 = g.Reroute().props(label="Ellipse arcs on the whole range [0;0.5]", width=9.5)
            _reroute_4 = g.Reroute().props(width=9.5)
        reroute_5 = g.Reroute(input=g.SampleIndex.point.vector(input, position, 1).o.value).props(label="S", width=9.5)
        sample_index = g.SampleIndex.point.vector(input, position)
        sample_index_1 = g.SampleIndex.point.vector(input, position, 2)
        reroute_6 = g.Reroute(input=g.Mix.vector(0.5, sample_index, sample_index_1).props(hide=True).o.result_vector).props(label="M", width=9.5)
        with g.Frame("180 degree sweep ellipse"):
            reroute_7 = g.Reroute(input=sample_index.o.value).props(width=9.5)
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=9.5)
            reroute_9 = g.Reroute(input=sample_index_1.o.value).props(width=9.5)
            vector_math = (g.Reroute(input=reroute_5.o.output).props(width=9.5).o.output - reroute_8).props(hide=True)
            vector = (reroute_7.o.output - reroute_9).props(hide=True) * 0.5
            combine_matrix = g.CombineMatrix(column_1_row_1=vector.x, column_1_row_2=vector.y, column_1_row_3=vector.z, column_2_row_1=vector_math.x, column_2_row_2=vector_math.y, column_2_row_3=vector_math.z, column_4_row_1=reroute_8.o.output.x, column_4_row_2=reroute_8.o.output.y, column_4_row_3=reroute_8.o.output.z, column_3_row_3=0.0)
            index_switch = g.IndexSwitch.vector(g.Index(), (reroute_7, g.TransformPoint(transform=combine_matrix, vector=(1.0, 0.0, 0.0)), g.TransformPoint(transform=combine_matrix), g.TransformPoint(transform=combine_matrix, vector=(0.0, 1.0, 0.0)), reroute_9))
            store_named_attribute = (g.MeshLine(count=5, offset=(0.0, 0.0, 0.0)).props(hide=True) >> g.SetPosition(position=index_switch) >> g.StoreNamedAttribute.point.integer(name="Type", value=4)).props(width=140.0)
            reroute_10 = g.Reroute(input=store_named_attribute.o.geometry).props(label="Ellipse", width=9.5)
        switch = compare.o.result.switch.float(1.0, (reroute_1.o.output / math_1).props(width=100.0, hide=True)).props(hide=True)
        vector_math_1 = (reroute_5.o.output - (reroute_6.o.output * math_1).props(hide=True)).props(hide=True) / reroute
        set_position = g.SetPosition(geometry=input, selection=compare, position=vector_math_1)
        store_named_attribute_1 = g.StoreNamedAttribute.point.float(set_position, name="Weight", value=switch).props(width=140.0)
        store_named_attribute_2 = g.StoreNamedAttribute.point.boolean(set_position, compare, "Endpoints", True).props(width=140.0)
        switch_1 = g.Compare.float.equal(reroute_2, 1.0, 0.0).o.result.switch.geometry(store_named_attribute_1, store_named_attribute_2)
        switch_2 = g.Compare.float.equal(reroute_2, 0.5, 0.0).o.result.switch.geometry(switch_1, set_position)
        (
            g.Compare.float.equal(reroute_2, 0.0, 0.0).o.result.switch.geometry(switch_2, reroute_10)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (678.86, -333.47), "Frame", (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.001", "X"), ("Column 2 Row 2", "Separate XYZ.001", "Y"), ("Column 2 Row 3", "Separate XYZ.001", "Z"), ("Column 4 Row 1", "Separate XYZ.002", "X"), ("Column 4 Row 2", "Separate XYZ.002", "Y"), ("Column 4 Row 3", "Separate XYZ.002", "Z"), )),
            "Compare": ("FunctionNodeCompare", (501.9, 210.3), None, (("A", "Index", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (1014.09, 1086.24), None, (("A", "Reroute.009", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (1029.33, 703.25), None, (("A", "Reroute.009", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (1021.91, 889.65), None, (("A", "Reroute.009", "Output"), )),
            "Frame": ("NodeFrame", (-203.3, -607.73), None, ()),
            "Frame.001": ("NodeFrame", (1417.88, -389.78), None, ()),
            "Group Input": ("NodeGroupInput", (-1083.82, -3.21), None, ()),
            "Group Output": ("NodeGroupOutput", (2188.93, -40.51), None, (("Geometry", "Switch.003", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (324.58, 149.58), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1233.8, -152.93), "Frame", (("0", "Reroute.006", "Output"), ("1", "Transform Point", "Vector"), ("2", "Transform Point.001", "Vector"), ("3", "Transform Point.002", "Vector"), ("4", "Reroute.008", "Output"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (988.89, -35.66), "Frame", ()),
            "Math": ("ShaderNodeMath", (7.29, 58.98), None, (("Value", "Reroute", "Output"), ("Value#1", "Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-162.28, 37.48), None, (("Value#1", "Reroute", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1248.1, -101.46), "Frame", ()),
            "Mix": ("ShaderNodeMix", (-496.86, -432.48), None, (("A#1", "Sample Index.004", "Value"), ("B#1", "Sample Index.005", "Value"), )),
            "Position.003": ("GeometryNodeInputPosition", (-977.18, -277.48), None, ()),
            "Reroute": ("NodeReroute", (-190.73, 48.11), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (-388.06, -254.25), None, (("Input", "Sample Index.003", "Value"), )),
            "Reroute.002": ("NodeReroute", (-232.55, -450.7), None, (("Input", "Mix", "Result#1"), )),
            "Reroute.003": ("NodeReroute", (-437.2, -61.87), None, (("Input", "Group Input", "Factor"), )),
            "Reroute.004": ("NodeReroute", (1777.8, -167.29), "Frame", (("Input", "Store Named Attribute.002", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (151.15, -192.15), "Frame", (("Input", "Reroute.002", "Output"), )),
            "Reroute.006": ("NodeReroute", (95.32, -251.13), "Frame", (("Input", "Sample Index.004", "Value"), )),
            "Reroute.007": ("NodeReroute", (115.11, -223.25), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -313.91), "Frame", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.009": ("NodeReroute", (783.57, 794.85), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.010": ("NodeReroute", (35.21, -76.84), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (36.83, -41.06), "Frame.001", ()),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-752.87, -100.47), None, (("Geometry", "Group Input", "Input"), ("Value", "Position.003", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-755.75, -319.29), None, (("Geometry", "Group Input", "Input"), ("Value", "Position.003", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-756.48, -532.33), None, (("Geometry", "Group Input", "Input"), ("Value", "Position.003", "Position"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (490.82, -391.88), "Frame", (("Vector", "Vector Math.006", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (489.47, -532.4), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (486.2, -676.72), "Frame", (("Vector", "Reroute.005", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (1411.38, -111.07), "Frame", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (763.83, -10.09), None, (("Geometry", "Group Input", "Input"), ("Position", "Vector Math.003", "Vector"), ("Selection", "Compare", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1033.72, 197.18), None, (("Geometry", "Set Position.001", "Geometry"), ("Value", "Switch", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1025.93, 392.97), None, (("Geometry", "Set Position.001", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1581.51, -83.32), "Frame", (("Geometry", "Set Position", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (754.15, 76.48), None, (("Switch", "Compare", "Result"), ("True", "Math", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (1557.4, 230.1), None, (("False", "Switch.002", "Output"), ("Switch", "Compare.004", "Result"), ("True", "Set Position.001", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (1311.73, 332.16), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "Compare.003", "Result"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (1890.43, 254.11), None, (("False", "Switch.001", "Output"), ("Switch", "Compare.002", "Result"), ("True", "Reroute.004", "Output"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (990.12, -106.92), "Frame", (("Transform", "Combine Matrix", "Matrix"), )),
            "Transform Point.001": ("FunctionNodeTransformPoint", (991.26, -245.1), "Frame", (("Transform", "Combine Matrix", "Matrix"), )),
            "Transform Point.002": ("FunctionNodeTransformPoint", (991.56, -384.19), "Frame", (("Transform", "Combine Matrix", "Matrix"), )),
            "Vector Math": ("ShaderNodeVectorMath", (288.05, -586.74), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (21.2, -370.76), None, (("Vector", "Reroute.001", "Output"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-144.6, -394.84), None, (("Scale", "Math.001", "Value"), ("Vector", "Reroute.002", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (204.51, -327.69), None, (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (119.95, -458.75), "Frame", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.008", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (291.62, -448.4), "Frame", (("Vector", "Vector Math.004", "Vector"), )),
        }