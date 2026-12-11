from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchIsoparametric import SPBezierPatchIsoparametric
from nodebpy_lib.SPNURBSPatchIsoparametric import SPNURBSPatchIsoparametric
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPIsoparametricCurveIntern(CustomGeometryGroup):
    _name = "SP - Isoparametric Curve [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_transform = tree.inputs.matrix("Target Transform")
        meshed_patch = tree.inputs.geometry("Meshed Patch")
        direction_u_v = tree.inputs.boolean("Direction U/V", False)
        parameter = tree.inputs.float("Parameter", 0.5, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        output = tree.outputs.geometry("Output")

        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": target_transform, "Meshed Patch": meshed_patch}).props(width=259.48)
        sp_bezier_patch_isoparametric = SPBezierPatchIsoparametric(Input=sp_rebuild_patch_control_geom, **{"U Count": sp_rebuild_patch_control_geom.o.u_count, "V Count": sp_rebuild_patch_control_geom.o.v_count, "Direction U/V": direction_u_v}, Parameter=parameter).props(width=252.45)
        sp_nurbs_patch_isoparametric = SPNURBSPatchIsoparametric(**{"Geom Info": sp_rebuild_patch_control_geom.o.geom_info, "Direction U/V": direction_u_v}, Parameter=parameter).props(width=260.89)
        with g.Frame("Is NURBS"):
            compare = g.Compare.integer.equal(SPObjectType(**{"Object Geometry": meshed_patch}), SPObjectTypeID(**{"Object Type": "Nurbs Surface"}))
        (
            compare.o.result.switch.geometry(sp_bezier_patch_isoparametric, sp_nurbs_patch_isoparametric)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (259.98, -77.62), "Frame", (("A", "SP - Object Type", "Type"), ("B", "SP - Object Type.001", "ID"), )),
            "Frame": ("NodeFrame", (-570.18, -308.73), None, ()),
            "Group": ("GeometryNodeGroup", (95.96, 349.36), None, (("Direction U/V", "Group Input", "Direction U/V"), ("Input", "Group.003", "Control Grid"), ("Parameter", "Group Input", "Parameter"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group Input": ("NodeGroupInput", (-962.31, 181.14), None, ()),
            "Group Output": ("NodeGroupOutput", (867.58, 0.0), None, (("Output", "Switch.004", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (87.38, 142.91), None, (("Direction U/V", "Group Input", "Direction U/V"), ("Geom Info", "Group.003", "Geom Info"), ("Parameter", "Group Input", "Parameter"), )),
            "Group.003": ("GeometryNodeGroup", (-424.79, 32.33), None, (("Meshed Patch", "Group Input", "Meshed Patch"), ("Object Transform", "Group Input", "Target Transform"), )),
            "SP - Object Type": ("GeometryNodeGroup", (33.37, -55.92), "Frame", (("Object Geometry", "Group Input", "Meshed Patch"), )),
            "SP - Object Type.001": ("GeometryNodeGroup", (30.31, -169.67), "Frame", ()),
            "Switch.004": ("GeometryNodeSwitch", (677.58, 192.18), None, (("False", "Group", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Group.001", "Selection"), )),
        }