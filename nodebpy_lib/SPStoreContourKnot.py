from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPStoreContourKnot(CustomGeometryGroup):
    _name = "SP - Store Contour Knot"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_store_contour_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to store a new attribute with the given name on")
        knot_support = tree.inputs.geometry("Knot Support")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Knot aligned"):
            domain_size = g.DomainSize(knot_support).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            index = g.Index()
            reroute = g.Reroute(input=knot_support).props(width=19.0)
            sample_index = g.SampleIndex.point.integer(reroute, g.NamedAttribute.integer("Multiplicity").o.attribute, index)
            sample_index_1 = g.SampleIndex.point.integer(reroute, g.NamedAttribute.integer("knot_segment").o.attribute, index)
            (
                (((geometry >> g.StoreNamedAttribute.point.float(name="Knot", value=g.SampleIndex.point.float(reroute, g.NamedAttribute.float("Knot").o.attribute, index))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity", value=sample_index)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="knot_segment", value=(g.Index() >= domain_size.o.point_count).switch.integer(sample_index_1, -1))).props(width=140.0)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (237.3, -707.02), "Frame.010", (("A", "Index", "Index"), ("B", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.16, -838.08), "Frame.010", (("Geometry", "Group Input", "Knot Support"), )),
            "Frame.010": ("NodeFrame", (-335.12, 291.21), None, ()),
            "Group Input": ("NodeGroupInput", (-576.23, 427.61), None, ()),
            "Group Output": ("NodeGroupOutput", (563.07, 255.79), None, (("Geometry", "Store Named Attribute.021", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (38.41, -755.03), "Frame.010", ()),
            "Index.009": ("GeometryNodeInputIndex", (179.46, -602.58), "Frame.010", ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (165.19, -60.57), "Frame.010", ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (168.04, -237.0), "Frame.010", ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (172.75, -419.49), "Frame.010", ()),
            "Reroute.001": ("NodeReroute", (330.66, -90.03), "Frame.010", (("Input", "Group Input", "Knot Support"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (374.43, -36.04), "Frame.010", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.009", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (374.43, -235.83), "Frame.010", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.009", "Index"), ("Value", "Named Attribute.003", "Attribute"), )),
            "Sample Index.016": ("GeometryNodeSampleIndex", (374.43, -435.62), "Frame.010", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.009", "Index"), ("Value", "Named Attribute.004", "Attribute"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (535.28, -68.59), "Frame.010", (("Geometry", "Group Input", "Geometry"), ("Value", "Sample Index.013", "Value"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (535.28, -266.49), "Frame.010", (("Geometry", "Store Named Attribute.007", "Geometry"), ("Value", "Sample Index.014", "Value"), )),
            "Store Named Attribute.021": ("GeometryNodeStoreNamedAttribute", (535.28, -464.4), "Frame.010", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Value", "Switch.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (394.95, -703.14), "Frame.010", (("False", "Sample Index.016", "Value"), ("Switch", "Compare", "Result"), )),
        }