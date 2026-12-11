from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNumberingOverlay import SPNumberingOverlay


class SPNumbering(CustomGeometryGroup):
    _name = "SP - Numbering"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable = tree.inputs.boolean("Enable", False, structure_type="SINGLE", force_non_field=True)
        all = tree.inputs.geometry("All", description="For size")
        points = tree.inputs.geometry("Points", description="Points to instance on")
        scale = tree.inputs.float("Scale", 25.0, min_value=-10_000.0, max_value=10_000.0)
        z_offset = tree.inputs.float("Z Offset", 0.0, min_value=-10_000.0, max_value=10_000.0)
        rotation = tree.inputs.rotation("Rotation", (0.0, 0.0, 0.0), description="Rotation of the instances", hide_value=True)
        y_offset_factor = tree.inputs.float("Y Offset factor", 0.25, min_value=-10_000.0, max_value=10_000.0)
        output = tree.outputs.geometry("Output")

        bounding_box = g.BoundingBox(geometry=all, use_radius=False).props(width=118.86)
        named_attribute = g.NamedAttribute.integer("Segment Id")
        switch = g.SampleIndex.point.boolean(points, named_attribute.o.exists).props(hide=True).o.value.switch.integer(g.Index().props(width=100.0, hide=True), named_attribute.o.attribute)
        vector_math = bounding_box.o.min.distance(bounding_box.o.max)
        combine_xyz = g.CombineXYZ(y=(vector_math * (scale * y_offset_factor)).props(hide=True), z=(z_offset * vector_math).props(hide=True) + 0.001)
        translate_instances = (
            SPNumberingOverlay(Points=points, Integer=switch, **{"Font Scale": vector_math * scale}, Rotation=rotation)
            >> g.TranslateInstances(translation=combine_xyz)
        )
        enable.switch.geometry(true=translate_instances).props(hide=True) >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Bounding Box": ("GeometryNodeBoundBox", (-487.94, -132.75), None, (("Geometry", "Group Input", "All"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (70.92, -116.67), None, (("Y", "Math.001", "Value"), ("Z", "Math.004", "Value"), )),
            "Group Input": ("NodeGroupInput", (-753.41, 300.41), None, ()),
            "Group Output": ("NodeGroupOutput", (657.84, 292.74), None, (("Output", "Switch.001", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (57.77, 109.96), None, (("Font Scale", "Math", "Value"), ("Integer", "Switch", "Output"), ("Points", "Group Input", "Points"), ("Rotation", "Group Input", "Rotation"), )),
            "Index": ("GeometryNodeInputIndex", (-284.13, -5.49), None, ()),
            "Math": ("ShaderNodeMath", (-153.89, -111.03), None, (("Value", "Vector Math", "Value"), ("Value#1", "Group Input", "Scale"), )),
            "Math.001": ("ShaderNodeMath", (-138.39, -276.46), None, (("Value", "Vector Math", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-482.38, -327.6), None, (("Value", "Group Input", "Scale"), ("Value#1", "Group Input", "Y Offset factor"), )),
            "Math.003": ("ShaderNodeMath", (-155.78, -326.87), None, (("Value", "Group Input", "Z Offset"), ("Value#1", "Vector Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (25.05, -323.27), None, (("Value", "Math.003", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-469.73, 121.6), None, ()),
            "Sample Index": ("GeometryNodeSampleIndex", (-299.81, 180.25), None, (("Geometry", "Group Input", "Points"), ("Value", "Named Attribute", "Exists"), )),
            "Switch": ("GeometryNodeSwitch", (-117.13, 143.89), None, (("False", "Index", "Index"), ("Switch", "Sample Index", "Value"), ("True", "Named Attribute", "Attribute"), )),
            "Switch.001": ("GeometryNodeSwitch", (461.8, 259.42), None, (("Switch", "Group Input", "Enable"), ("True", "Translate Instances", "Instances"), )),
            "Translate Instances": ("GeometryNodeTranslateInstances", (272.43, 88.88), None, (("Instances", "Group.014", "Geometry"), ("Translation", "Combine XYZ", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-330.96, -148.17), None, (("Vector", "Bounding Box", "Min"), ("Vector#1", "Bounding Box", "Max"), )),
        }