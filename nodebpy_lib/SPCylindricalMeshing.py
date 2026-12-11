from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCylinderMeshing import SPCylinderMeshing
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPCylindricalMeshing(CustomGeometryGroup):
    _name = "SP - Cylindrical Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_cylindrical_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        control_geometry = tree.inputs.boolean("Control Geometry", False)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
        with tree.inputs.panel("Advanced", default_closed=True):
            force_v_density = tree.inputs.boolean("Force V Density", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        _cube = g.Cube()
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").props(width=197.55).o.attribute)
        boolean_math = ((g.DomainSize(separate_geometry.o.selection).o.point_count > 0) & trim_contour).props(hide=True)
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": boolean_math, "Res U": resolution_u, "Res V": (boolean_math | force_v_density).switch.integer(1, resolution_v).props(hide=True), "Trim Contour": separate_geometry.o.selection, "Min U": -3.14159, "Max U": 3.14159}).props(width=304.89)
        with g.Frame("Viewers"):
            reroute = g.Reroute(input=geometry).props(width=19.0)
            join_geometry = g.JoinGeometry((g.JoinGeometry((reroute, g.MeshToPoints(mesh=reroute, radius=0.0))).props(hide=True), sp_uv_space_mesh.o.uv_cp, sp_uv_space_mesh.o.uv_meshed_contour))
            store_named_attribute = g.StoreNamedAttribute.point.boolean(join_geometry, name="Control Poly", value=True).props(width=140.0)
            switch = control_geometry.switch.geometry(true=store_named_attribute)
        sp_cylinder_meshing = SPCylinderMeshing(**{"Control Geom": separate_geometry.o.inverted, "UV Space Geom": sp_uv_space_mesh >> g.SetShadeSmooth.face(), "Flip Normal": flip_normals}).props(width=371.89)
        with g.Frame():
            store_named_attribute_1 = ((sp_cylinder_meshing >> g.StoreNamedAttribute.point.vector(name="axis3_cylinder", value=sp_cylinder_meshing.o.axis3)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="radius_length", value=sp_cylinder_meshing.o.radius_length)).props(width=140.0)
        reroute_1 = g.Reroute(input=store_named_attribute_1.o.geometry).props(width=19.0)
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=reroute_1, Attributes=sp_uv_space_mesh.o.attributes).props(width=256.84)
        material_pass_through = MaterialPassThrough(**{"Geom To paint": boolean_math.switch.geometry(reroute_1, sp_store_uv_space_trim_contour), "Painted Geom": geometry}).props(width=255.96)
        join_geometry_1 = g.JoinGeometry((material_pass_through, switch))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-106.32, 418.94), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Trim Contour"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-541.03, -187.15), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Group Input", "Force V Density"), )),
            "Compare": ("FunctionNodeCompare", (-268.07, 565.83), None, (("A", "Domain Size", "Point Count"), )),
            "Cube": ("GeometryNodeMeshCube", (1666.79, 659.36), None, ()),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-439.68, 557.07), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame.001": ("NodeFrame", (1360.06, 207.53), None, ()),
            "Frame.007": ("NodeFrame", (1621.86, 1148.86), None, ()),
            "Group": ("GeometryNodeGroup", (2524.64, 337.74), None, (("Geom To paint", "Switch.002", "Output"), ("Painted Geom", "Group Input.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1002.03, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (3120.25, 324.3), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (936.59, 187.61), None, (("Control Geom", "Separate Geometry", "Inverted"), ("Flip Normal", "Group Input", "Flip Normals"), ("UV Space Geom", "Set Shade Smooth", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (159.64, -13.09), None, (("Grid or Trim", "Boolean Math", "Boolean"), ("Res U", "Group Input", "Resolution U"), ("Res V", "Switch.001", "Output"), ("Trim Contour", "Separate Geometry", "Selection"), )),
            "Group.014": ("GeometryNodeGroup", (1881.56, -22.33), None, (("Attributes", "Group.003", "Attributes"), ("Geometry", "Reroute.002", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2933.3, 294.44), None, (("Geometry", "Group", "Output"), ("Geometry", "Switch.003", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (222.79, -101.37), "Frame.007", (("Geometry", "Mesh to Points", "Points"), ("Geometry", "Reroute.003", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (437.22, -35.82), "Frame.007", (("Geometry", "Group.003", "UV CP"), ("Geometry", "Group.003", "UV Meshed Contour"), ("Geometry", "Join Geometry.002", "Geometry"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (48.93, -141.65), "Frame.007", (("Mesh", "Reroute.003", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1037.83, 486.66), None, ()),
            "Reroute.002": ("NodeReroute", (1808.73, 80.63), None, (("Input", "Store Named Attribute.001", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (35.21, -116.05), "Frame.007", (("Input", "Group Input", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-759.98, 453.04), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (641.55, 119.35), None, (("Mesh", "Group.003", "UV Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (30.26, -30.05), "Frame.001", (("Geometry", "Group.001", "Geometry"), ("Value", "Group.001", "axis3"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (188.5, -86.02), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Group.001", "radius_length"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (610.77, -58.24), "Frame.007", (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (-188.79, -248.44), None, (("Switch", "Boolean Math.001", "Boolean"), ("True", "Group Input", "Resolution V"), )),
            "Switch.002": ("GeometryNodeSwitch", (2258.71, 436.23), None, (("False", "Reroute.002", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.014", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (805.13, -181.32), "Frame.007", (("Switch", "Group Input", "Control Geometry"), ("True", "Store Named Attribute.007", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (2282.71, 252.89),
                "parent": None,
                "links": [
                    ("Geometry", "Group", "Painted Geom"),
                ],
            },
        ]