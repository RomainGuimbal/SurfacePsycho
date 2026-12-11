from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPOblongWireIntern import SPOblongWireIntern
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.utils.SPUVTranslateGizmo import SPUVTranslateGizmo


class SPOblongWire(CustomGeometryGroup):
    _name = "SP - Oblong Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_oblong_wire", "show_modifier_manage_panel": False, "is_modifier": True, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 1.0, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        point_1 = tree.inputs.vector("Point 1", (0.0, 0.0), dimensions=2, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        point_2 = tree.inputs.vector("Point 2", (0.0, 1.0), dimensions=2, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        as_new_wire = tree.inputs.boolean("As New Wire", True, structure_type="SINGLE", force_non_field=True)
        _transform = tree.inputs.matrix("Transform")
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_uv_translate_gizmo = SPUVTranslateGizmo(Position=point_1).props(width=239.35)
        _sp_uv_translate_gizmo_1 = SPUVTranslateGizmo(Position=point_2).props(width=242.77)
        sp_oblong_wire_intern = SPOblongWireIntern(Radius=radius, **{"Point 1": point_1, "Point 2": point_2}).props(width=225.77)
        reroute = g.Reroute(input=g.GetGeometryComponent(geometry).o.component).props(width=19.0)
        store_named_attribute = g.StoreNamedAttribute.point.boolean(sp_oblong_wire_intern, name="Trim Contour", value=True).props(width=140.0)
        switch = g.SampleIndex.point.boolean(reroute, g.NamedAttribute.float("Trim Contour").o.exists).o.value.switch.geometry(sp_oblong_wire_intern, store_named_attribute)
        join_geometry = g.JoinGeometry((g.Reroute(input=as_new_wire).props(width=19.0).o.output.switch.geometry(true=reroute), SPPassTrough(Geom=switch, All=geometry)))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (4826.57, -355.69), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (4629.28, -853.78), None, (("Position", "Group Input", "Point 1"), )),
            "Group Input": ("NodeGroupInput", (4078.69, -388.86), None, ()),
            "Group Output": ("NodeGroupOutput", (6261.43, -329.03), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (4624.49, -953.84), None, (("Position", "Group Input", "Point 2"), )),
            "Group.002": ("GeometryNodeGroup", (5625.91, -430.35), None, (("All", "Group Input", "Geometry"), ("Geom", "Switch", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (4663.31, -629.09), None, (("Point 1", "Group Input", "Point 1"), ("Point 2", "Group Input", "Point 2"), ("Radius", "Group Input", "Radius"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (5836.89, -331.95), None, (("Geometry", "Group.002", "Geom"), ("Geometry", "Switch.007", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (5019.97, -509.79), None, ()),
            "Reroute": ("NodeReroute", (4767.37, -284.38), None, (("Input", "Group Input", "As New Wire"), )),
            "Reroute.003": ("NodeReroute", (5116.28, -404.8), None, (("Input", "Get Geometry Component", "Component"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (5217.18, -414.22), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (5222.49, -645.05), None, (("Geometry", "Group.003", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (5393.21, -526.22), None, (("False", "Group.003", "Geometry"), ("Switch", "Sample Index", "Value"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Switch.007": ("GeometryNodeSwitch", (5622.16, -209.15), None, (("Switch", "Reroute", "Output"), ("True", "Reroute.003", "Output"), )),
        }