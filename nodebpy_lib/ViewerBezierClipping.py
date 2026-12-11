from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ViewerBezierClipping(CustomGeometryGroup):
    _name = "Viewer bezier clipping"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.viewer_bezier_clipping", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        value = tree.inputs.vector("Value", (0.0, 0.0, 0.0), hide_value=True)
        value_1 = tree.inputs.boolean("Value", False, hide_value=True)
        value_2 = tree.inputs.float("Value", 0.0)
        input_1 = tree.inputs.float("Input", 0.0)
        input_2 = tree.inputs.float("Input", 0.0)
        radius = tree.inputs.float("Radius", 0.02, description="The radii of the new points", min_value=0.0, subtype="DISTANCE")
        geometry = tree.outputs.geometry("Geometry")
        value_3 = tree.outputs.boolean("Value")
        value_4 = tree.outputs.float("Value")

        index = g.Index().props(hide=True)
        reroute = g.Reroute(input=input).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
        reroute_1 = g.Reroute(input=input_1).props(width=19.0)
        mesh_line = g.MeshLine.end_points(2, g.CombineXYZ(y=reroute_1), g.CombineXYZ(x=g.Reroute(input=input_2).props(width=19.0), y=reroute_1))
        points = g.Points(count=domain_size.o.edge_count, position=g.SampleIndex.edge.vector(reroute, value, index).props(hide=True), radius=radius)
        capture = g.CaptureAttribute.point(geometry=points)
        value_5 = capture.items.boolean(True, "Value")
        join_geometry = g.JoinGeometry((reroute, capture.o.geometry, mesh_line))
        (
            (g.SampleIndex.edge.boolean(reroute, value_1, index).props(hide=True).o.value & value_5.output)
            >> value_3
        )
        sample_index = g.SampleIndex.edge.float(reroute, value_2, index).props(hide=True)

        join_geometry >> geometry
        sample_index >> value_4

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (331.61, -43.31), None, (("Boolean", "Sample Index.003", "Value"), ("Boolean#1", "Capture Attribute", "Value"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (314.67, 178.61), None, (("Geometry", "Points", "Points"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-92.32, -413.5), None, (("X", "Reroute.005", "Output"), ("Y", "Reroute.006", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (-96.29, -277.28), None, (("Y", "Reroute.006", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-231.79, 88.52), None, (("Geometry", "Reroute.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-498.81, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (518.82, 0.0), None, (("Geometry", "Join Geometry", "Geometry"), ("Value", "Boolean Math", "Boolean"), ("Value#1", "Sample Index.004", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (-252.39, -120.98), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (325.99, 30.73), None, (("Geometry", "Capture Attribute", "Geometry"), ("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Reroute.003", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (96.73, -268.65), None, (("Offset", "Combine XYZ.001", "Vector"), ("Start Location", "Combine XYZ.002", "Vector"), )),
            "Points": ("GeometryNodePoints", (132.96, 152.58), None, (("Count", "Domain Size.002", "Edge Count"), ("Position", "Sample Index.002", "Value"), ("Radius", "Group Input", "Radius"), )),
            "Reroute.003": ("NodeReroute", (-258.82, -49.25), None, (("Input", "Group Input", "Input"), )),
            "Reroute.005": ("NodeReroute", (-150.52, -465.12), None, (("Input", "Group Input", "Input#2"), )),
            "Reroute.006": ("NodeReroute", (-151.82, -444.36), None, (("Input", "Group Input", "Input#1"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-84.12, -70.13), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.001", "Index"), ("Value", "Group Input", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-77.41, -127.76), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.001", "Index"), ("Value", "Group Input", "Value#1"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-80.02, -219.2), None, (("Geometry", "Reroute.003", "Output"), ("Index", "Index.001", "Index"), ("Value", "Group Input", "Value#2"), )),
        }