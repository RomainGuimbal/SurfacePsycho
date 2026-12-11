from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPLinePlaneIntersection import SPLinePlaneIntersection


class SPProjectOnFlatPatch(CustomGeometryGroup):
    _name = "SP - Project on Flat Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_project_on_flat_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self_cvs = tree.inputs.geometry("Self CVs")
        project_direction = tree.inputs.vector("Project Direction", (0.0, 0.0, -1.0))
        flat_patch = tree.inputs.geometry("Flat Patch")
        flat_patch_transform = tree.inputs.matrix("Flat Patch Transform", structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Inputs"):
            sample_index = g.SampleIndex.point.vector(flat_patch, g.NamedAttribute.vector("planar_offset").props(width=173.1).o.attribute)
            sample_index_1 = g.SampleIndex.point.vector(flat_patch, g.NamedAttribute.vector("planar_orient").props(width=176.46).o.attribute)
            compare = g.Compare(a=sample_index_1, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            switch = compare.o.result.switch.vector(sample_index_1, (0.0, 0.0, 1.0))
        position = g.Position()
        sp_line_plane_intersection = SPLinePlaneIntersection(**{"First Point": position, "Last Point": (position.o.position + project_direction).props(hide=True)}, Normal=switch.rotate(flat_patch_transform.rotation), Point=sample_index.o.value.transform(flat_patch_transform)).props(width=219.52)
        self_cvs >> g.SetPosition(position=sp_line_plane_intersection) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (314.68, -66.43), "Frame", (("A", "Sample Index.001", "Value"), )),
            "Frame": ("NodeFrame", (-832.24, -386.44), None, ()),
            "Group Input": ("NodeGroupInput", (-873.81, -108.84), None, ()),
            "Group Output": ("NodeGroupOutput", (989.28, -122.1), None, (("Geometry", "Set Position", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (31.69, -426.64), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.35, -294.12), "Frame", ()),
            "Position": ("GeometryNodeInputPosition", (0.46, -206.54), None, ()),
            "Rotate Vector": ("FunctionNodeRotateVector", (137.29, -358.29), None, (("Rotation", "Separate Transform", "Rotation"), ("Vector", "Switch.002", "Output"), )),
            "SP - Line-Plane Intersection": ("GeometryNodeGroup", (348.56, -159.44), None, (("First Point", "Position", "Position"), ("Last Point", "Vector Math.002", "Vector"), ("Normal", "Rotate Vector", "Vector"), ("Point", "Transform Point", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (265.73, -345.2), "Frame", (("Geometry", "Group Input", "Flat Patch"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (267.47, -133.55), "Frame", (("Geometry", "Group Input", "Flat Patch"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (-110.59, -290.11), None, (("Transform", "Group Input", "Flat Patch Transform"), )),
            "Set Position": ("GeometryNodeSetPosition", (608.27, -121.51), None, (("Geometry", "Group Input", "Self CVs"), ("Position", "SP - Line-Plane Intersection", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (512.3, -36.02), "Frame", (("False", "Sample Index.001", "Value"), ("Switch", "Compare.002", "Result"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (136.16, -434.73), None, (("Transform", "Group Input", "Flat Patch Transform"), ("Vector", "Sample Index", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (170.1, -280.68), None, (("Vector", "Position", "Position"), ("Vector#1", "Group Input", "Project Direction"), )),
        }