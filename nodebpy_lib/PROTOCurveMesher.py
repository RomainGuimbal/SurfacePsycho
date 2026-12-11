from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPInterpolateContour import SPInterpolateContour


class PROTOCurveMesher(CustomGeometryGroup):
    _name = "PROTO curve mesher"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.proto_curve_mesher", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution = tree.inputs.integer("Resolution", 64, min_value=1, max_value=256, structure_type="SINGLE", subtype="", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.5, min_value=0.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_interpolate_contour = SPInterpolateContour(**{"Contour Control Points": geometry}, Parametrization="Chord-length").props(width=305.84)
        (
            SPCurveMeshing(Geometry=sp_interpolate_contour, Resolution=resolution, **{"Control Polygon": True}, Combs=True, Scale=scale).props(width=305.84)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-313.97, -285.36), None, ()),
            "Group Output": ("NodeGroupOutput", (1063.4, -53.0), None, (("Geometry", "Group.016", "Geometry"), )),
            "Group.016": ("GeometryNodeGroup", (640.24, -213.43), None, (("Geometry", "Group.017", "Sampled Contour"), ("Resolution", "Group Input", "Resolution"), ("Scale", "Group Input", "Scale"), )),
            "Group.017": ("GeometryNodeGroup", (-38.24, -172.13), None, (("Contour Control Points", "Group Input", "Geometry"), )),
        }