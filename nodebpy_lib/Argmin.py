from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class Argmin(CustomGeometryGroup):
    _name = "Argmin"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.argmin", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        attribute = tree.inputs.float("Attribute", 0.0)
        point_count = tree.inputs.integer("Point Count", 0, structure_type="SINGLE", force_non_field=True)
        argmin = tree.outputs.integer("Argmin")
        value = tree.outputs.float("Value")

        capture = g.CaptureAttribute.point(geometry=geometry)
        index = capture.items.integer(g.Index(), "Index")
        attribute_1 = capture.items.float(attribute, "Attribute")
        integer_math = (point_count - 1).props(hide=True)
        sort_elements = (
            capture.o.geometry
            >> g.SortElements.point(sort_weight=1.0 / attribute)
        )
        sample_index = g.SampleIndex.point.integer(sort_elements, index.output, integer_math)
        sample_index_1 = g.SampleIndex.point.float(sort_elements, attribute_1.output, integer_math)

        sample_index >> argmin
        sample_index_1 >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (558.16, 103.99), None, (("Attribute", "Group Input", "Attribute"), ("Geometry", "Group Input", "Geometry"), ("Index", "Index.003", "Index"), )),
            "Group Input": ("NodeGroupInput", (247.22, 7.2), None, ()),
            "Group Output": ("NodeGroupOutput", (1282.76, 66.3), None, (("Argmin", "Sample Index.001", "Value"), ("Value", "Sample Index.002", "Value"), )),
            "Index.003": ("GeometryNodeInputIndex", (343.34, 126.5), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (843.12, -158.7), None, (("Value", "Group Input", "Point Count"), )),
            "Math": ("ShaderNodeMath", (562.98, -142.86), None, (("Value#1", "Group Input", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1091.37, 71.28), None, (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Capture Attribute", "Index"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1090.08, -150.18), None, (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Capture Attribute", "Attribute"), )),
            "Sort Elements": ("GeometryNodeSortElements", (830.29, 142.36), None, (("Geometry", "Capture Attribute", "Geometry"), ("Sort Weight", "Math", "Value"), )),
        }