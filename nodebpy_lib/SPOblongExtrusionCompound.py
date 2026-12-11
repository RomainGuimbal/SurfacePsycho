from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPExtrudeCompound import SPExtrudeCompound
from nodebpy_lib.SPOblongWire import SPOblongWire


class SPOblongExtrusionCompound(CustomGeometryGroup):
    _name = "SP - Oblong Extrusion Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_oblong_extrusion_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.5, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        height = tree.inputs.float("Height", 0.1, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        hollow = tree.inputs.boolean("Hollow", False)
        thickness = tree.inputs.float("Thickness", 0.1, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        point_1 = tree.inputs.vector("Point 1", (0.5, 0.0, 0.0), dimensions=2, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        point_2 = tree.inputs.vector("Point 2", (-0.5, 0.0, 0.0), dimensions=2, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _linear_gizmo = g.LinearGizmo(value=(height,), position=g.CombineXYZ(z=height), draw_style="BOX")
        sp_oblong_wire = SPOblongWire(Geometry=geometry, Radius=radius, **{"Point 1": point_1, "Point 2": point_2, "As New Wire": False})
        sp_oblong_wire_1 = SPOblongWire(Geometry=sp_oblong_wire, Radius=(radius - thickness).props(hide=True), **{"Point 1": point_1, "Point 2": point_2})
        (
            SPExtrudeCompound(Geometry=hollow.switch.geometry(sp_oblong_wire, sp_oblong_wire_1), **{"Exrude Self": True}, Offset=height).props(width=219.31)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-481.14, -512.2), None, (("Z", "Group Input", "Height"), )),
            "Group Input": ("NodeGroupInput", (-826.35, -51.52), None, ()),
            "Group Output": ("NodeGroupOutput", (771.33, -10.98), None, (("Geometry", "SP - Oblong Wire.003", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (-293.52, -402.58), None, (("Position", "Combine XYZ", "Vector"), ("Value", "Group Input", "Height"), )),
            "Math": ("ShaderNodeMath", (-354.41, -265.08), None, (("Value", "Group Input", "Radius"), ("Value#1", "Group Input", "Thickness"), )),
            "SP - Oblong Wire": ("GeometryNodeGroup", (-338.98, 52.57), None, (("Geometry", "Group Input", "Geometry"), ("Point 1", "Group Input", "Point 1"), ("Point 2", "Group Input", "Point 2"), ("Radius", "Group Input", "Radius"), )),
            "SP - Oblong Wire.001": ("GeometryNodeGroup", (-78.07, -113.92), None, (("Geometry", "SP - Oblong Wire", "Geometry"), ("Point 1", "Group Input", "Point 1"), ("Point 2", "Group Input", "Point 2"), ("Radius", "Math", "Value"), )),
            "SP - Oblong Wire.003": ("GeometryNodeGroup", (431.1, -12.91), None, (("Geometry", "Switch", "Output"), ("Offset", "Group Input", "Height"), )),
            "Switch": ("GeometryNodeSwitch", (107.72, 96.86), None, (("False", "SP - Oblong Wire", "Geometry"), ("Switch", "Group Input", "Hollow"), ("True", "SP - Oblong Wire.001", "Geometry"), )),
        }