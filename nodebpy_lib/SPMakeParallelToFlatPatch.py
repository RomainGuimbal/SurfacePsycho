from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareFlatPatchCP import SPPrepareFlatPatchCP
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPMakeParallelToFlatPatch(CustomGeometryGroup):
    _name = "SP - Make Parallel to Flat Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        method = tree.inputs.menu("Method", "Project", expanded=True, optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_flatpatch_cp = SPPrepareFlatPatchCP(Geometry=geometry, Orient=True).props(width=239.14)
        named_attribute = g.NamedAttribute.vector("planar_orient")
        object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
        sample_index = g.SampleIndex.point.vector(object_info.o.geometry, named_attribute.o.attribute).props(hide=True)
        sample_index_1 = g.SampleIndex.point.boolean(object_info.o.geometry, named_attribute.o.exists).props(hide=True)
        separate_matrix = g.SeparateMatrix(sp_prepare_flatpatch_cp.o.transform).props(hide=True, hide_outputs=["Column 1 Row 1", "Column 1 Row 2", "Column 1 Row 3", "Column 1 Row 4", "Column 2 Row 1", "Column 2 Row 2", "Column 2 Row 3", "Column 2 Row 4", "Column 3 Row 1", "Column 3 Row 2", "Column 3 Row 3", "Column 3 Row 4", "Column 4 Row 4"])
        combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_4_row_1, y=separate_matrix.o.column_4_row_2, z=separate_matrix.o.column_4_row_3).props(hide=True)
        transform_direction = sample_index_1.o.value.switch.vector((0.0, 0.0, 1.0), sample_index).props(hide=True).transform_direction(object_info.o.transform)
        sp_orient_back = SPOrientBack(Input=sp_prepare_flatpatch_cp.o.cp_flat, Orient=True, Offset=combine_xyz, Normal=transform_direction)
        sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": g.Position()}, Normal=transform_direction, Origin=combine_xyz)
        (
            g.MenuSwitch.boolean(method, {"Project": False, "Rotate": True}).o.output.switch.geometry(g.SetPosition(geometry=geometry, position=sp_project_point_on_plane), sp_orient_back)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (342.09, -537.97), None, (("X", "Separate Matrix", "Column 4 Row 1"), ("Y", "Separate Matrix", "Column 4 Row 2"), ("Z", "Separate Matrix", "Column 4 Row 3"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1466.5, 35.28), None, (("Geometry", "Switch", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-88.86, -453.83), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group.009": ("GeometryNodeGroup", (871.28, -345.98), None, (("Input", "Group.003", "CP Flat"), ("Normal", "Transform Direction", "Direction"), ("Offset", "Combine XYZ", "Vector"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (817.59, 280.91), None, (("Menu", "Group Input", "Method"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-90.49, -281.56), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-86.45, -55.87), None, (("Object", "Group Input", "Target"), )),
            "Position": ("GeometryNodeInputPosition", (462.26, -53.4), None, ()),
            "SP - Project Point on Plane": ("GeometryNodeGroup", (703.52, -55.88), None, (("Normal", "Transform Direction", "Direction"), ("Origin", "Combine XYZ", "Vector"), ("Point postion", "Position", "Position"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (82.73, -230.72), None, (("Geometry", "Object Info", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (79.34, -293.7), None, (("Geometry", "Object Info", "Geometry"), ("Value", "Named Attribute", "Exists"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (181.55, -536.49), None, (("Matrix", "Group.003", "Transform"), )),
            "Set Position": ("GeometryNodeSetPosition", (889.2, -8.91), None, (("Geometry", "Group Input", "Geometry"), ("Position", "SP - Project Point on Plane", "Projected Position"), )),
            "Switch": ("GeometryNodeSwitch", (1189.3, 3.18), None, (("False", "Set Position", "Geometry"), ("Switch", "Menu Switch", "Output"), ("True", "Group.009", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (261.03, -256.44), None, (("Switch", "Sample Index.001", "Value"), ("True", "Sample Index", "Value"), )),
            "Transform Direction": ("FunctionNodeTransformDirection", (459.13, -117.74), None, (("Direction", "Switch.001", "Output"), ("Transform", "Object Info", "Transform"), )),
        }