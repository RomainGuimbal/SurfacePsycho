import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateTorus import SPEvaluateTorus
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPToroidalMeshing(CustomGeometryGroup):
    _name = "SP - Toroidal Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_toroidal_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 32, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _menu_switch = g.MenuSwitch.boolean(items={"Fit Contour": False, "UV": True})
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").props(width=197.55).o.attribute)
        boolean_math = (g.DomainSize(separate_geometry.o.selection).o.point_count > 0) & trim_contour
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": boolean_math, "Res U": resolution_u, "Res V": resolution_v, "Trim Contour": separate_geometry.o.selection, "Min U": -math.pi, "Max U": math.pi, "Min V": -3.14159, "Max V": 3.14159}).props(width=226.77)
        sp_evaluate_torus = SPEvaluateTorus(**{"Control Geom": separate_geometry.o.inverted, "UV Space Geom": sp_uv_space_mesh >> g.SetShadeSmooth.face(), "Flip Normals": flip_normals}).props(width=371.89)
        with g.Frame():
            store_named_attribute = ((sp_evaluate_torus >> g.StoreNamedAttribute.point.vector(name="axis3_torus", value=sp_evaluate_torus.o[1])).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="radius", value=sp_evaluate_torus.o[2])).props(width=140.0)
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=store_named_attribute, Attributes=sp_uv_space_mesh.o.attributes).props(width=256.84)
        (
            MaterialPassThrough(**{"Geom To paint": boolean_math.switch.geometry(store_named_attribute, sp_store_uv_space_trim_contour), "Painted Geom": geometry})
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-18.02, 477.16), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Trim Contour"), )),
            "Compare": ("FunctionNodeCompare", (-203.61, 567.37), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-375.22, 558.61), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame.001": ("NodeFrame", (1283.82, 361.06), None, ()),
            "Group": ("GeometryNodeGroup", (2576.47, 290.43), None, (("Geom To paint", "Switch", "Output"), ("Painted Geom", "Group Input.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1002.03, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (2756.38, 297.16), None, (("Geometry", "Group", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (859.96, 337.71), None, (("Control Geom", "Separate Geometry", "Inverted"), ("Flip Normals", "Group Input", "Flip Normals"), ("UV Space Geom", "Set Shade Smooth", "Mesh"), )),
            "Group.002": ("GeometryNodeGroup", (151.18, 103.22), None, (("Grid or Trim", "Boolean Math", "Boolean"), ("Res U", "Group Input", "Resolution U"), ("Res V", "Group Input", "Resolution V"), ("Trim Contour", "Separate Geometry", "Selection"), )),
            "Group.014": ("GeometryNodeGroup", (1774.1, 123.76), None, (("Attributes", "Group.002", "Attributes"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-378.81, -185.4), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-865.28, 472.58), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-587.43, 438.96), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (456.48, 168.1), None, (("Mesh", "Group.002", "UV Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (30.29, -30.1), "Frame.001", (("Geometry", "Group.001", "Geometry"), ("Value", "Group.001", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (189.18, -74.3), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Group.001", "Output#1"), )),
            "Switch": ("GeometryNodeSwitch", (2193.55, 370.62), None, (("False", "Store Named Attribute.001", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.014", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (2230.11, 57.32),
                "parent": None,
                "links": [
                    ("Geometry", "Group", "Painted Geom"),
                ],
            },
        ]