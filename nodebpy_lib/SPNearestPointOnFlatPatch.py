from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPNearestPointOnFlatPatch(CustomGeometryGroup):
    _name = "SP - Nearest Point on Flat Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_project_on_flat_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        flat_patch = tree.inputs.geometry("Flat Patch")
        flat_patch_transform = tree.inputs.matrix("Flat Patch Transform", structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            sample_index = g.SampleIndex.point.vector(flat_patch, g.NamedAttribute.vector("planar_offset").props(width=173.1).o.attribute)
            reroute = g.Reroute(input=sample_index.o.value).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.vector(flat_patch, g.NamedAttribute.vector("planar_orient").props(width=176.46).o.attribute)
            compare = g.Compare(a=sample_index_1, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            switch = compare.o.result.switch.vector(sample_index_1, (0.0, 0.0, 1.0))
        position = g.Position()
        reroute_1 = g.Reroute(input=switch.rotate(flat_patch_transform.rotation)).props(width=19.0)
        vector_math = reroute_1.o.output * (position.o.position - reroute.o.output.transform(flat_patch_transform)).dot(reroute_1)
        (
            geometry
            >> g.SetPosition(position=g.Reroute(input=position.o.position).props(width=19.0).o.output - vector_math)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (474.28, -39.23), "Frame", (("A", "Sample Index.001", "Value"), )),
            "Frame": ("NodeFrame", (-1826.47, -313.36), None, ()),
            "Group Input": ("NodeGroupInput", (-2081.64, -108.84), None, ()),
            "Group Output": ("NodeGroupOutput", (841.72, -142.41), None, (("Geometry", "Set Position", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (31.68, -469.38), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.33, -336.85), "Frame", ()),
            "Position": ("GeometryNodeInputPosition", (-625.49, -28.43), None, ()),
            "Reroute": ("NodeReroute", (-194.63, -97.33), None, (("Input", "Rotate Vector", "Vector"), )),
            "Reroute.003": ("NodeReroute", (135.7, -62.62), None, (("Input", "Position", "Position"), )),
            "Reroute.005": ("NodeReroute", (756.91, -348.32), "Frame", (("Input", "Sample Index", "Value"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (-624.06, -215.09), None, (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Switch.002", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (358.0, -316.93), "Frame", (("Geometry", "Group Input", "Flat Patch"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (359.74, -105.28), "Frame", (("Geometry", "Group Input", "Flat Patch"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (-1765.1, 95.8), None, (("Transform", "Group Input", "Flat Patch Transform"), )),
            "Set Position": ("GeometryNodeSetPosition", (460.72, -141.82), None, (("Geometry", "Group Input", "Geometry"), ("Position", "Vector Math.004", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (643.68, -39.86), "Frame", (("False", "Sample Index.001", "Value"), ("Switch", "Compare.002", "Result"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (-627.99, -297.31), None, (("Transform", "Group Input", "Flat Patch Transform"), ("Vector", "Reroute.005", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-167.35, 108.89), None, (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (188.99, 105.78), None, (("Vector", "Reroute.003", "Output"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (7.81, 103.83), None, (("Scale", "Vector Math.003", "Value"), ("Vector", "Reroute", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (-360.39, 106.89), None, (("Vector", "Position", "Position"), ("Vector#1", "Transform Point", "Vector"), )),
        }