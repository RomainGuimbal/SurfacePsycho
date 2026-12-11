import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateCone import SPEvaluateCone
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPConicalMeshing(CustomGeometryGroup):
    _name = "SP - Conical Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_conical_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 32, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        control_geometry = tree.inputs.boolean("Control Geometry", False)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").props(width=197.55).o.attribute)
        boolean_math = ((g.DomainSize(separate_geometry.o.selection).o.point_count > 0) & trim_contour).props(hide=True)
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": boolean_math, "Res U": resolution_u, "Res V": resolution_v, "Trim Contour": separate_geometry.o.selection, "Min U": -math.pi, "Max U": math.pi}).props(width=304.89)
        with g.Frame("Viewers"):
            join_geometry = g.JoinGeometry((separate_geometry.o.inverted, sp_uv_space_mesh.o.uv_cp, sp_uv_space_mesh.o.uv_meshed_contour))
            join_geometry_1 = g.JoinGeometry((join_geometry, g.MeshToPoints(mesh=join_geometry, radius=0.0).props(hide=True))).props(hide=True)
            store_named_attribute = g.StoreNamedAttribute.point.boolean(join_geometry_1, name="Control Poly", value=True).props(width=140.0)
            switch = control_geometry.switch.geometry(true=store_named_attribute)
        sp_evaluate_cone = SPEvaluateCone(**{"Control Geom": separate_geometry.o.inverted, "UV Space Geom": sp_uv_space_mesh >> g.SetShadeSmooth.face(), "Flip Normals": flip_normals}).props(width=191.73)
        with g.Frame("Store attributes"):
            store_named_attribute_1 = ((sp_evaluate_cone >> g.StoreNamedAttribute.point.vector(name="axis3_cone", value=sp_evaluate_cone.o.axis3)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="angle_radius", value=sp_evaluate_cone.o.angle_radius)).props(width=140.0)
            sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=store_named_attribute_1, Attributes=sp_uv_space_mesh.o.attributes).props(width=256.84)
            switch_1 = boolean_math.switch.geometry(store_named_attribute_1, sp_store_uv_space_trim_contour)
        material_pass_through = MaterialPassThrough(**{"Geom To paint": switch_1, "Painted Geom": geometry}).props(width=255.96)
        join_geometry_2 = g.JoinGeometry((material_pass_through, switch))

        join_geometry_2 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (77.48, 432.99), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Trim Contour"), )),
            "Compare": ("FunctionNodeCompare", (-95.52, 551.75), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-267.12, 543.0), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame.001": ("NodeFrame", (1573.94, 246.21), None, ()),
            "Frame.007": ("NodeFrame", (1632.18, 857.15), None, ()),
            "Group": ("GeometryNodeGroup", (3016.64, 402.61), None, (("Geom To paint", "Switch", "Output"), ("Painted Geom", "Group Input.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1002.03, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (3516.43, 474.86), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1201.51, 247.13), None, (("Control Geom", "Separate Geometry", "Inverted"), ("Flip Normals", "Group Input", "Flip Normals"), ("UV Space Geom", "Set Shade Smooth", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (378.18, 45.59), None, (("Grid or Trim", "Boolean Math", "Boolean"), ("Res U", "Group Input", "Resolution U"), ("Res V", "Group Input", "Resolution V"), ("Trim Contour", "Separate Geometry", "Selection"), )),
            "Group.014": ("GeometryNodeGroup", (626.77, -200.51), "Frame.001", (("Attributes", "Group.003", "Attributes"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3345.08, 467.7), None, (("Geometry", "Group", "Output"), ("Geometry", "Switch.001", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (215.59, -114.79), "Frame.007", (("Geometry", "Join Geometry.002", "Geometry"), ("Geometry", "Mesh to Points", "Points"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (29.98, -118.51), "Frame.007", (("Geometry", "Group.003", "UV CP"), ("Geometry", "Group.003", "UV Meshed Contour"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (215.29, -171.15), "Frame.007", (("Mesh", "Join Geometry.002", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-865.28, 472.58), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-595.95, 383.12), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (881.54, 51.52), None, (("Mesh", "Group.003", "UV Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (30.1, -94.2), "Frame.001", (("Geometry", "Group.001", "Geometry"), ("Value", "Group.001", "Axis3"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (188.99, -95.7), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Group.001", "Angle & Radius"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (398.88, -35.95), "Frame.007", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (952.49, -36.1), "Frame.001", (("False", "Store Named Attribute.001", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.014", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (593.23, -159.03), "Frame.007", (("Switch", "Group Input", "Control Geometry"), ("True", "Store Named Attribute.007", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (2811.11, 257.06),
                "parent": None,
                "links": [
                    ("Geometry", "Group", "Painted Geom"),
                ],
            },
        ]