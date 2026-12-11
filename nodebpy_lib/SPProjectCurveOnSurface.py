from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNearestCurveOnBezierPatchIntern import SPNearestCurveOnBezierPatchIntern
from nodebpy_lib.SPNearestPointOnFlatPatch import SPNearestPointOnFlatPatch
from nodebpy_lib.SPProjectCurveOnBezierPatchIntern import SPProjectCurveOnBezierPatchIntern
from nodebpy_lib.SPProjectOnFlatPatch import SPProjectOnFlatPatch
from nodebpy_lib.utils.SPIsAlreadyMeshed import SPIsAlreadyMeshed
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType


class SPProjectCurveOnSurface(CustomGeometryGroup):
    _name = "SP - Project Curve on Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_project_curve_on_bezier_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_patch = tree.inputs.object("Target Patch", optional_label=True)
        method = tree.inputs.menu("Method", "Project", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        samples = tree.inputs.integer("Samples", 32, min_value=2, subtype="")
        degree = tree.inputs.integer("Degree", 3, min_value=1, max_value=10, structure_type="SINGLE", force_non_field=True)
        tolerence = tree.inputs.integer("Tolerence", -6, structure_type="SINGLE", force_non_field=True)
        max_iterations = tree.inputs.integer("Max Iterations", 12, min_value=0)
        initial_patch_resolution = tree.inputs.integer("Initial patch resolution", 16)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=target_patch, transform_space="RELATIVE")
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=333.72)
        object_info_1 = g.ObjectInfo(object=target_patch, transform_space="RELATIVE")
        compare = g.Compare.integer.equal(SPObjectType(**{"Object Geometry": object_info_1.o.geometry}).props(width=160.0), 0)
        with g.Frame("Project"):
            sp_project_curve_on_bezier_patch_intern = SPProjectCurveOnBezierPatchIntern(**{"Curve CVs": geometry, "Patch Geom Info": sp_rebuild_patch_control_geom.o.geom_info}, Samples=samples, Degree=degree, Tolerence=tolerence, **{"Max Iterations": max_iterations, "Initial Patch Resolution": initial_patch_resolution}).props(width=262.06)
            sp_project_on_flat_patch = SPProjectOnFlatPatch(**{"Self CVs": geometry, "Flat Patch": object_info_1.o.geometry, "Flat Patch Transform": object_info_1.o.transform}).props(width=260.0)
            switch = compare.o.result.switch.geometry(sp_project_curve_on_bezier_patch_intern.o._3d_curve, sp_project_on_flat_patch)
        with g.Frame("Nearest"):
            sp_nearest_curve_on_bezier_patch_intern = SPNearestCurveOnBezierPatchIntern(**{"Curve CVs": geometry, "Geo Info": sp_rebuild_patch_control_geom.o.geom_info}, Samples=samples, Degree=degree, Tolerence=tolerence, **{"Max Iterations": max_iterations, "Initial Patch Resolution": initial_patch_resolution}).props(width=260.0)
            sp_nearest_point_on_flat_patch = SPNearestPointOnFlatPatch(Geometry=geometry, **{"Flat Patch": object_info_1.o.geometry, "Flat Patch Transform": object_info_1.o.transform}).props(width=260.0)
            switch_1 = compare.o.result.switch.geometry(sp_nearest_curve_on_bezier_patch_intern.o._3d_curve, sp_nearest_point_on_flat_patch)
        menu_switch = g.MenuSwitch.geometry(method, {"Project": switch, "Nearest": switch_1})
        with g.Frame("Skip"):
            compare_1 = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            boolean_math = (SPIsAlreadyMeshed(**{"Object Geometry": geometry}).props(width=215.63).o.value | compare_1).props(width=100.0, hide=True)
            boolean_math.switch.geometry(menu_switch, geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (309.52, -115.59), "Frame.001", (("Boolean", "Group.001", "Value"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (2234.31, -1719.38), None, (("A", "Group.005", "Type"), )),
            "Compare.001": ("FunctionNodeCompare", (92.01, -163.11), "Frame.001", (("A", "Object Info.001", "Scale"), )),
            "Frame": ("NodeFrame", (2067.35, -1245.14), None, ()),
            "Frame.001": ("NodeFrame", (2715.35, -329.79), None, ()),
            "Frame.002": ("NodeFrame", (2070.0, -544.2), None, ()),
            "Group": ("GeometryNodeGroup", (30.0, -35.8), "Frame.002", (("Curve CVs", "Group Input.002", "Geometry"), ("Degree", "Group Input.002", "Degree"), ("Initial Patch Resolution", "Group Input.002", "Initial patch resolution"), ("Max Iterations", "Group Input.002", "Max Iterations"), ("Patch Geom Info", "Group.003", "Geom Info"), ("Samples", "Group Input.002", "Samples"), ("Tolerence", "Group Input.002", "Tolerence"), )),
            "Group Input.002": ("NodeGroupInput", (1035.94, -595.6), None, ()),
            "Group Output.001": ("NodeGroupOutput", (3480.05, -515.01), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (30.1, -35.96), "Frame.001", (("Object Geometry", "Group Input.002", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (34.38, -35.85), "Frame", (("Curve CVs", "Group Input.002", "Geometry"), ("Degree", "Group Input.002", "Degree"), ("Geo Info", "Group.003", "Geom Info"), ("Initial Patch Resolution", "Group Input.002", "Initial patch resolution"), ("Max Iterations", "Group Input.002", "Max Iterations"), ("Samples", "Group Input.002", "Samples"), ("Tolerence", "Group Input.002", "Tolerence"), )),
            "Group.003": ("GeometryNodeGroup", (1432.73, -299.44), None, (("Meshed Patch", "Object Info.001", "Geometry"), ("Object Transform", "Object Info.001", "Transform"), )),
            "Group.004": ("GeometryNodeGroup", (34.56, -395.06), "Frame.002", (("Flat Patch", "Object Info.002", "Geometry"), ("Flat Patch Transform", "Object Info.002", "Transform"), ("Self CVs", "Group Input.002", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (2039.99, -1734.43), None, (("Object Geometry", "Object Info.002", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (30.03, -277.19), "Frame", (("Flat Patch", "Object Info.002", "Geometry"), ("Flat Patch Transform", "Object Info.002", "Transform"), ("Geometry", "Group Input.002", "Geometry"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (2741.05, -921.99), None, (("Menu", "Group Input.002", "Method"), ("Nearest", "Switch.002", "Output"), ("Project", "Switch", "Output"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (1251.57, -374.31), None, (("Object", "Group Input.002", "Target Patch"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (1501.67, -1142.6), None, (("Object", "Group Input.002", "Target Patch"), )),
            "Switch": ("GeometryNodeSwitch", (438.54, -247.95), "Frame.002", (("False", "Group", "3D Curve"), ("Switch", "Compare", "Result"), ("True", "Group.004", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (469.67, -119.82), "Frame.001", (("False", "Menu Switch", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input.003", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (418.22, -135.31), "Frame", (("False", "Group.002", "3D Curve"), ("Switch", "Compare", "Result"), ("True", "Group.006", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.003",
                "location": (270.29, -214.6),
                "parent": "Frame.001",
                "links": [
                    ("Geometry", "Switch.001", "True"),
                ],
            },
        ]