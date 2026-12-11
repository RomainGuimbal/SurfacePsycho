import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSphere import SPEvaluateSphere
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPSphericalMeshing(CustomGeometryGroup):
    _name = "SP - Spherical Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_spherical_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 32, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        control_geometry = tree.inputs.boolean("Control Geometry", False, structure_type="SINGLE", force_non_field=True)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour"):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _menu_switch = g.MenuSwitch.boolean(items={"Fit Contour": False, "UV": True})
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").props(width=197.55).o.attribute)
        boolean_math = ((g.DomainSize(separate_geometry.o.selection).o.point_count > 0) & trim_contour).props(hide=True)
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": boolean_math, "Res U": resolution_u, "Res V": resolution_v, "Trim Contour": separate_geometry.o.selection, "Min U": -math.pi, "Max U": math.pi, "Min V": -math.pi / 2, "Max V": math.pi / 2}).props(width=304.89)
        join_geometry = g.JoinGeometry((separate_geometry.o.inverted, sp_uv_space_mesh.o.uv_cp, sp_uv_space_mesh.o.uv_meshed_contour))
        sp_evaluate_sphere = SPEvaluateSphere(**{"Control Geom": separate_geometry.o.inverted, "UV Space Geom": sp_uv_space_mesh >> g.SetShadeSmooth.face(), "Flip Normals": flip_normals}).props(width=300.63)
        with g.Frame():
            compare = g.Compare.integer.equal(g.Index().props(width=100.0, hide=True), 0).props(width=100.0, hide=True)
            store_named_attribute = ((sp_evaluate_sphere >> g.StoreNamedAttribute.point.vector(name="axis3_sphere", value=sp_evaluate_sphere.o.output)).props(width=140.0) >> g.StoreNamedAttribute.point.float(selection=compare, name="radius", value=sp_evaluate_sphere.o.radius)).props(width=140.0)
        reroute = g.Reroute(input=store_named_attribute.o.geometry).props(width=19.0)
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=reroute, Attributes=sp_uv_space_mesh.o.attributes).props(width=256.84)
        store_named_attribute_1 = g.StoreNamedAttribute.point.boolean(join_geometry, name="Control Poly").props(width=140.0)
        material_pass_through = MaterialPassThrough(**{"Geom To paint": boolean_math.switch.geometry(reroute, sp_store_uv_space_trim_contour), "Painted Geom": geometry}).props(width=255.96)
        join_geometry_1 = g.JoinGeometry((material_pass_through, control_geometry.switch.geometry(true=store_named_attribute_1)))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (66.23, 404.87), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Trim Contour"), )),
            "Compare": ("FunctionNodeCompare", (-95.52, 551.75), None, (("A", "Domain Size", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (201.28, -42.26), "Frame.001", (("A", "Index", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-267.12, 543.0), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame.001": ("NodeFrame", (1429.41, 421.2), None, ()),
            "Group": ("GeometryNodeGroup", (2659.5, 469.77), None, (("Geom To paint", "Switch", "Output"), ("Painted Geom", "Group Input.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1002.03, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (3284.03, 467.47), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (995.38, 406.9), None, (("Control Geom", "Separate Geometry", "Inverted"), ("Flip Normals", "Group Input", "Flip Normals"), ("UV Space Geom", "Set Shade Smooth", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (265.75, 122.29), None, (("Grid or Trim", "Boolean Math", "Boolean"), ("Res U", "Group Input", "Resolution U"), ("Res V", "Group Input", "Resolution V"), ("Trim Contour", "Separate Geometry", "Selection"), )),
            "Group.014": ("GeometryNodeGroup", (1985.15, 153.89), None, (("Attributes", "Group.003", "Attributes"), ("Geometry", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (81.54, -34.18), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1750.06, 832.85), None, (("Geometry", "Group.003", "UV CP"), ("Geometry", "Group.003", "UV Meshed Contour"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3004.11, 444.66), None, (("Geometry", "Group", "Output"), ("Geometry", "Switch.001", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-546.98, -72.13), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-865.28, 472.58), None, ()),
            "Reroute": ("NodeReroute", (1933.62, 269.29), None, (("Input", "Store Named Attribute.001", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-587.43, 438.96), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (609.87, 134.75), None, (("Mesh", "Group.003", "UV Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (30.11, -72.58), "Frame.001", (("Geometry", "Group.001", "Geometry"), ("Value", "Group.001", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (191.86, -80.67), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.001", "Result"), ("Value", "Group.001", "Radius"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1948.67, 894.74), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (2417.15, 546.4), None, (("False", "Reroute", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.014", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (2334.44, 826.34), None, (("Switch", "Group Input", "Control Geometry"), ("True", "Store Named Attribute.002", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (2417.57, 384.91),
                "parent": None,
                "links": [
                    ("Geometry", "Group", "Painted Geom"),
                ],
            },
        ]