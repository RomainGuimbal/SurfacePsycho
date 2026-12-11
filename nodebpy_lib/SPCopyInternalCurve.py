from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInternalCurvesToWires import SPInternalCurvesToWires


class SPCopyInternalCurve(CustomGeometryGroup):
    _name = "SP - Copy Internal Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_convert_internal_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_components = g.SeparateComponents(g.ObjectInfo(object=object, transform_space="RELATIVE").o.geometry).props(width=140.0)
        (
            SPInternalCurvesToWires(Geometry=separate_components.o.curve).props(width=260.21)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (254.31, 286.75), None, ()),
            "Group Output": ("NodeGroupOutput", (1239.36, 342.65), None, (("Geometry", "Group.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (873.1, 351.19), None, (("Geometry", "Separate Components", "Curve"), )),
            "Object Info": ("GeometryNodeObjectInfo", (489.25, 376.22), None, (("Object", "Group Input", "Object"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (683.92, 371.54), None, (("Geometry", "Object Info", "Geometry"), )),
        }