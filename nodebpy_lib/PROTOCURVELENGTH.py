from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOCURVELENGTH(CustomGeometryGroup):
    _name = "PROTO CURVE LENGTH"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.proto_curve_length", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        count = tree.inputs.integer("Count", 32, description="Number of vertices on the line", min_value=1, max_value=10000)
        value = tree.inputs.integer("Value", 1)
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        mesh_line = g.MeshLine(count)
        for_each = g.ForEachGeometryElementZone(geometry=mesh_line)
        length = for_each.main_items.float(name="Length")
        value_1 = for_each.main_items.integer(name="Value")
        for_each.generated_items.geometry(name="Geometry")
        curve_to_mesh = ((geometry >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        reroute = g.Reroute(input=for_each.index + value).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh, "Fallback Resolution": reroute.o.output * 1}).props(width=180.0)
        curve_length = (
            (SPEvaluateSegment(**{"Segment CP": curve_to_mesh, "Segment Info": sp_segment_info}).props(width=213.2) >> g.MeshToCurve()).props(hide=True)
            >> g.CurveLength()
        )
        curve_length >> length.input
        reroute >> value_1.input
        domain_size = g.DomainSize(for_each.output)
        math_1 = (index.o.index / domain_size.o.edge_count).props(hide=True)
        reroute_1 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_2, "Segment Info": SPSegmentInfo(**{"Segment CP": reroute_1, "Fallback Resolution": 13}).props(width=180.0)}).props(width=213.2)
        sample_index = g.SampleIndex.point.float(for_each.output, length.output, index)
        combine_xyz = g.CombineXYZ(x=math_1, y=sample_index)
        with g.Frame("Text Values"):
            for_each_1 = g.ForEachGeometryElementZone(geometry=for_each.output)
            length_1 = for_each_1.items.float(length.output, "Length")
            vector = for_each_1.items.vector(combine_xyz, "Vector")
            geometry_2 = for_each_1.generated_items.geometry(name="Geometry")
            string_to_curves = g.StringToCurves(string=length_1.output.to_string(5), size=0.015, align_x="Center", pivot_point="Bottom Left").props(width=190.0)
            transform_geometry = g.TransformGeometry(geometry=string_to_curves, translation=vector.output + (0.0, 0.02, 0.0)).props(width=140.0)
            transform_geometry >> geometry_2.input
        sample_index_1 = g.SampleIndex.point.float(for_each.output, length.output, domain_size.o.edge_count)
        mesh_line_1 = g.MeshLine.end_points(2, g.CombineXYZ(y=sample_index_1), g.CombineXYZ(y=sample_index_1, x=1.0))
        set_position = g.SetPosition(geometry=mesh_line, position=g.CombineXYZ(x=math_1, y=sample_index))
        join_geometry = g.JoinGeometry((g.MeshLine.end_points(2, g.CombineXYZ(), g.CombineXYZ(1.0)), mesh_line_1, g.MeshToPoints(mesh=set_position, radius=0.01), reroute_2, set_position, geometry_2.output, sp_evaluate_segment))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1988.29, 203.09), None, (("X", "Math", "Value"), ("Y", "Sample Index", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1877.55, 586.38), None, (("Y", "Sample Index.001", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (1878.08, 458.07), None, (("Y", "Sample Index.001", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (1878.53, 929.11), None, ()),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (1871.97, 785.58), None, ()),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (1994.6, -42.34), None, (("X", "Math", "Value"), ("Y", "Sample Index", "Value"), )),
            "Curve Length": ("GeometryNodeCurveLength", (952.83, 122.54), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-719.9, -63.42), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1477.88, -31.77), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-338.2, 243.5), None, (("Geometry", "Mesh Line", "Mesh"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (29.99, -93.19), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Length", "For Each Geometry Element Output", "Length"), ("Vector", "Combine XYZ.005", "Vector"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1124.71, 145.16), None, (("Length", "Curve Length", "Length"), ("Value", "Reroute.001", "Output"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (901.18, -118.28), "Frame", (("Geometry", "Transform Geometry", "Geometry"), )),
            "Frame": ("NodeFrame", (1966.24, -175.32), None, ()),
            "Group Input": ("NodeGroupInput", (-1291.73, -31.44), None, ()),
            "Group Output": ("NodeGroupOutput", (3273.99, 253.54), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (253.74, -4.57), None, (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group.004": ("GeometryNodeGroup", (544.91, -439.59), None, (("Segment CP", "Reroute.003", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (483.72, 178.57), None, (("Segment CP", "Curve to Mesh", "Mesh"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Group.009": ("GeometryNodeGroup", (834.85, -348.83), None, (("Segment CP", "Reroute.005", "Output"), ("Segment Info", "Group.004", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (1481.33, 35.51), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-24.61, 70.38), None, (("Value", "Reroute.001", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-183.31, 179.11), None, (("Value", "For Each Geometry Element Input", "Index"), ("Value#1", "Group Input", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3027.18, 266.78), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Geometry", "Group.009", "Meshed"), ("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Mesh Line.002", "Mesh"), ("Geometry", "Mesh to Points.001", "Points"), ("Geometry", "Reroute.005", "Output"), ("Geometry", "Set Position", "Geometry"), )),
            "Math": ("ShaderNodeMath", (1725.64, -19.67), None, (("Value", "Index", "Index"), ("Value#1", "Domain Size", "Edge Count"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-590.17, 384.13), None, (("Count", "Group Input", "Count"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (2069.02, 577.48), None, (("Offset", "Combine XYZ.002", "Vector"), ("Start Location", "Combine XYZ.001", "Vector"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (2070.0, 920.2), None, (("Offset", "Combine XYZ.004", "Vector"), ("Start Location", "Combine XYZ.003", "Vector"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-880.04, -64.44), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (771.36, 76.69), None, (("Mesh", "Group.008", "Meshed"), )),
            "Mesh to Points.001": ("GeometryNodeMeshToPoints", (2396.64, 266.93), None, (("Mesh", "Set Position", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (-11.08, 95.34), None, (("Input", "Integer Math.001", "Value"), )),
            "Reroute.003": ("NodeReroute", (481.19, -352.16), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.005": ("NodeReroute", (741.72, -352.23), None, (("Input", "Reroute.003", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1723.35, 216.51), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Length"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1691.49, 535.93), None, (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Domain Size", "Edge Count"), ("Value", "For Each Geometry Element Output", "Length"), )),
            "Set Position": ("GeometryNodeSetPosition", (2190.9, 293.22), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Combine XYZ", "Vector"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (457.22, -56.16), "Frame", (("String", "Value to String", "String"), )),
            "Transform Geometry": ("GeometryNodeTransform", (694.81, -61.76), "Frame", (("Geometry", "String to Curves.001", "Curve Instances"), ("Translation", "Vector Math", "Vector"), )),
            "Value to String": ("FunctionNodeValueToString", (250.27, -118.77), "Frame", (("Value", "For Each Geometry Element Input.001", "Length"), )),
            "Vector Math": ("ShaderNodeVectorMath", (263.13, -309.44), "Frame", (("Vector", "For Each Geometry Element Input.001", "Vector"), )),
        }