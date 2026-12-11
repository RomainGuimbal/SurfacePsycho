from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPStoreSegmentIndexOfTrimmedPatch(CustomGeometryGroup):
    _name = "SP - Store segment index of Trimmed patch"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_store_segment_index_of_trimmed_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        uv_mesh = tree.inputs.geometry("UV Mesh")
        contour = tree.inputs.geometry("Contour")
        uv_mesh_1 = tree.outputs.geometry("UV Mesh")

        reroute = g.Reroute(input=contour).props(width=19.0)
        sample_index = g.SampleIndex.edge.integer(reroute, g.NamedAttribute.integer("segment_id").o.attribute, g.Index())
        (
            (uv_mesh >> g.StoreNamedAttribute.edge.integer(name="segment_id", value=sample_index.o.value.point.at(g.SampleNearest.edge(reroute)))).props(width=140.0)
            >> uv_mesh_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (101.11, 25.54), None, (("Index", "Sample Nearest", "Index"), ("Value", "Sample Index.005", "Value"), )),
            "Group Input": ("NodeGroupInput", (-465.82, 120.72), None, ()),
            "Group Output": ("NodeGroupOutput", (494.01, 0.0), None, (("UV Mesh", "Store Named Attribute.001", "Geometry"), )),
            "Index.001": ("GeometryNodeInputIndex", (-281.81, -233.66), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-286.71, -78.87), None, ()),
            "Reroute.011": ("NodeReroute", (-141.14, -30.46), None, (("Input", "Group Input", "Contour"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-70.35, 91.95), None, (("Geometry", "Reroute.011", "Output"), ("Index", "Index.001", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (-69.34, -127.93), None, (("Geometry", "Reroute.011", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (273.66, 73.64), None, (("Geometry", "Group Input", "UV Mesh"), ("Value", "Evaluate at Index.001", "Value"), )),
        }