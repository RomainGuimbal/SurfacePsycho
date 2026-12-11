from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom


class PROTO4lmwoe(CustomGeometryGroup):
    _name = "PROTO 4lmwoe"
    _tree_properties = {"default_group_node_width": 120}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to split into separate components")
        meshed_surface = tree.outputs.geometry("Meshed Surface")

        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Meshed Patch": g.SeparateComponents(geometry).props(width=140.0).o.mesh}).props(width=321.62)
        separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        sp_grid_mesh = SPGridMesh(**{"U Count": u_count.output, "V Count": v_count.output, "Shade Smooth": False}).props(width=321.62)
        (
            SPEvaluateBezierPatch(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_grid_mesh}).props(width=321.62)
            >> meshed_surface
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-799.43, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (971.06, 0.0), None, (("Meshed Surface", "Group.009", "3D Mesh"), )),
            "Group.008": ("GeometryNodeGroup", (-437.49, 161.49), None, (("Meshed Patch", "Separate Components", "Mesh"), )),
            "Group.009": ("GeometryNodeGroup", (599.43, -42.78), None, (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Mesh", "Group.010", "Mesh"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.010": ("GeometryNodeGroup", (185.84, -161.49), None, (("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-38.97, 124.21), None, (("Bundle", "Group.008", "Geom Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-599.43, 33.14), None, (("Geometry", "Group Input", "Geometry"), )),
        }