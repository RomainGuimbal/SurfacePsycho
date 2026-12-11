import bpy
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentLengthSimpsonRichardson import SPSegmentLengthSimpsonRichardson


class PROTOCURVELENGTHSIMPSON(CustomGeometryGroup):
    _name = "PROTO CURVE LENGTH SIMPSON"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.proto_curve_length_simpson", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        count = tree.inputs.integer("Count", 32, description="Number of vertices on the line", min_value=1, max_value=10000)
        value = tree.inputs.integer("Value", 1)
        font = tree.inputs.font("Font", bpy.data.fonts.get("Bfont Regular"), optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Zero Line"):
            mesh_line = g.MeshLine.end_points(2, g.CombineXYZ(), g.CombineXYZ(1.0))
        mesh_line_1 = g.MeshLine(count)
        curve_to_mesh = ((geometry >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh}).props(width=180.0)
        with g.Frame("Not a loop, just to plot"):
            for_each = g.ForEachGeometryElementZone(geometry=mesh_line_1)
            length = for_each.main_items.float(name="Length")
            value_1 = for_each.main_items.integer(name="Value")
            error = for_each.main_items.float(name="Error")
            for_each.generated_items.geometry(name="Geometry")
            sp_segment_length_simpson_richardson = SPSegmentLengthSimpsonRichardson(**{"Interval Count": for_each.index + value}, Segment=curve_to_mesh, **{"Segment Info": sp_segment_info}).props(width=357.78)
            sp_segment_length_simpson_richardson >> length.input
            sp_segment_length_simpson_richardson.o.sample_count >> value_1.input
            sp_segment_length_simpson_richardson.o.error >> error.input
        with g.Frame("Abscisses"):
            index = g.Index()
            domain_size = g.DomainSize(for_each.output)
            math_1 = (index.o.index / domain_size.o.edge_count).props(hide=True)
        with g.Frame("Error Graph"):
            math_2 = abs(g.SampleIndex.point.float(for_each.output, error.output, g.Index()).o.value).props(hide=True)
            set_position = g.SetPosition(geometry=mesh_line_1, position=g.CombineXYZ(x=math_1, y=math_2 * 100.0)).props(hide=True)
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": curve_to_mesh, "Segment Info": sp_segment_info}).props(width=213.2)
        reroute = g.Reroute(input=font).props(width=19.0)
        with g.Frame("Length graph"):
            combine_xyz = g.CombineXYZ(x=math_1, y=g.SampleIndex.point.float(for_each.output, length.output, index))
            set_position_1 = g.SetPosition(geometry=mesh_line_1, position=combine_xyz)
            mesh_to_points = g.MeshToPoints(mesh=set_position_1, radius=0.01)
            _set_position_2 = g.SetPosition(geometry=mesh_line_1, position=combine_xyz)
        with g.Frame("Text values"):
            for_each_1 = g.ForEachGeometryElementZone(geometry=for_each.output)
            length_1 = for_each_1.items.float(length.output, "Length")
            vector = for_each_1.items.vector(combine_xyz, "Vector")
            geometry_2 = for_each_1.generated_items.geometry(name="Geometry")
            string_to_curves = g.StringToCurves(string=length_1.output.to_string(5), font=reroute, size=0.015, align_x="Center").props(width=190.0)
            transform_geometry = g.TransformGeometry(geometry=string_to_curves, translation=vector.output + (0.0, 0.02, 0.0)).props(width=140.0)
            transform_geometry >> geometry_2.input
        with g.Frame("Final Value"):
            sample_index = g.SampleIndex.point.float(for_each.output, length.output, domain_size.o.edge_count)
            mesh_line_2 = g.MeshLine.end_points(2, g.CombineXYZ(y=sample_index), g.CombineXYZ(y=sample_index, x=1.0))
        string_to_curves_1 = g.StringToCurves(font=reroute, string="Sample count (NOT iteration)", size=0.06).props(width=190.0)
        transform_geometry_1 = g.TransformGeometry(geometry=string_to_curves_1, translation=(0.0, -0.06, 0.0)).props(width=140.0)
        join_geometry = g.JoinGeometry((mesh_line, mesh_line_2, mesh_to_points, set_position_1, curve_to_mesh, set_position, geometry_2.output, sp_evaluate_segment, transform_geometry_1))
        _warning = g.Warning.info(message=((count * 3 + 1) * 2).to_string())

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (258.57, -148.48), "Frame.002", (("X", "Math", "Value"), ("Y", "Sample Index", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (216.44, -47.03), "Frame.004", (("Y", "Sample Index.001", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (216.98, -175.34), "Frame.004", (("Y", "Sample Index.001", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (36.87, -36.22), "Frame.005", ()),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (30.31, -179.74), "Frame.005", ()),
            "Combine XYZ.006": ("ShaderNodeCombineXYZ", (662.74, -52.32), "Frame.001", (("X", "Math", "Value"), ("Y", "Math.001", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-308.08, -133.76), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.15, -56.29), "Frame.003", (("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (29.96, -82.07), "Frame.006", (("Geometry", "Mesh Line", "Mesh"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (30.18, -87.24), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Length", "For Each Geometry Element Output", "Length"), ("Vector", "Combine XYZ", "Vector"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (873.36, -106.32), "Frame.006", (("Error", "Group.002", "Error"), ("Length", "Group.002", "Length"), ("Value", "Group.002", "Sample Count"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (901.36, -112.34), "Frame", (("Geometry", "Transform Geometry", "Geometry"), )),
            "Frame": ("NodeFrame", (1963.06, -230.38), None, ()),
            "Frame.001": ("NodeFrame", (1821.71, -1019.94), None, ()),
            "Frame.002": ("NodeFrame", (2028.18, 265.68), None, ()),
            "Frame.003": ("NodeFrame", (1253.65, 270.45), None, ()),
            "Frame.004": ("NodeFrame", (1490.29, 729.98), None, ()),
            "Frame.005": ("NodeFrame", (1632.71, 1115.51), None, ()),
            "Frame.006": ("NodeFrame", (-86.29, 257.09), None, ()),
            "Group Input": ("NodeGroupInput", (-918.74, -31.44), None, ()),
            "Group Output": ("NodeGroupOutput", (3881.21, 160.94), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (448.39, -75.94), "Frame.006", (("Interval Count", "Integer Math.007", "Value"), ("Segment", "Curve to Mesh", "Mesh"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Group.003": ("GeometryNodeGroup", (-35.37, -236.52), None, (("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group.009": ("GeometryNodeGroup", (620.18, -303.44), None, (("Segment CP", "Curve to Mesh", "Mesh"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (197.73, -163.02), "Frame.003", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.33, -239.82), "Frame.001", ()),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-109.75, -817.57), None, (("Value", "Group Input", "Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (48.64, -821.31), None, (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (213.95, -824.21), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (227.33, -108.14), "Frame.006", (("Value", "For Each Geometry Element Input", "Index"), ("Value#1", "Group Input", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3453.74, 189.64), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Geometry", "Group.009", "Meshed"), ("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Mesh Line.002", "Mesh"), ("Geometry", "Mesh to Points.001", "Points"), ("Geometry", "Set Position", "Geometry"), ("Geometry", "Set Position.002", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (398.3, -219.11), "Frame.003", (("Value", "Index", "Index"), ("Value#1", "Domain Size", "Edge Count"), )),
            "Math.001": ("ShaderNodeMath", (517.11, -181.08), "Frame.001", (("Value", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (358.59, -180.6), "Frame.001", (("Value", "Sample Index.002", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-383.88, 329.6), None, (("Count", "Group Input", "Count"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (407.92, -55.93), "Frame.004", (("Offset", "Combine XYZ.002", "Vector"), ("Start Location", "Combine XYZ.001", "Vector"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (227.18, -98.89), "Frame.005", (("Offset", "Combine XYZ.004", "Vector"), ("Start Location", "Combine XYZ.003", "Vector"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-476.26, -124.59), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Points.001": ("GeometryNodeMeshToPoints", (692.29, -146.64), "Frame.002", (("Mesh", "Set Position", "Geometry"), )),
            "Reroute": ("NodeReroute", (1642.71, -394.16), None, (("Input", "Group Input", "Font"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (30.19, -133.0), "Frame.002", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Length"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (30.39, -97.48), "Frame.004", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Domain Size", "Edge Count"), ("Value", "For Each Geometry Element Output", "Length"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (212.28, -104.8), "Frame.001", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "For Each Geometry Element Output", "Error"), )),
            "Set Position": ("GeometryNodeSetPosition", (497.74, -56.29), "Frame.002", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Combine XYZ", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (497.74, -56.29), "Frame.002", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Combine XYZ", "Vector"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (898.93, -70.17), "Frame.001", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Combine XYZ.006", "Vector"), )),
            "String to Curves": ("GeometryNodeStringToCurves", (3262.42, -301.28), None, (("Font", "Reroute", "Output"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (457.55, -91.28), "Frame", (("Font", "Reroute", "Output"), ("String", "Value to String", "String"), )),
            "Transform Geometry": ("GeometryNodeTransform", (695.0, -55.81), "Frame", (("Geometry", "String to Curves.001", "Curve Instances"), ("Translation", "Vector Math", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (3527.93, -157.21), None, (("Geometry", "String to Curves", "Curve Instances"), )),
            "Value to String": ("FunctionNodeValueToString", (250.46, -112.83), "Frame", (("Value", "For Each Geometry Element Input.001", "Length"), )),
            "Value to String.001": ("FunctionNodeValueToString", (378.77, -822.15), None, (("Value", "Integer Math.006", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (258.15, -313.11), "Frame", (("Vector", "For Each Geometry Element Input.001", "Vector"), )),
            "Warning": ("GeometryNodeWarning", (538.17, -829.47), None, (("Message", "Value to String.001", "String"), )),
        }