import bpy
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class NumbersCurves(CustomGeometryGroup):
    _name = "Numbers curves"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.numbers_curves", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        fill = tree.inputs.boolean("Fill", False)
        size = tree.inputs.float("Size", 0.1, min_value=0.0, subtype="DISTANCE")
        geometry = tree.outputs.geometry("Geometry")

        string_to_curves = g.StringToCurves(size=size, string="0", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=192.94, hide=True)
        string_to_curves_1 = g.StringToCurves(size=size, string="1", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_2 = g.StringToCurves(size=size, string="3", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_3 = g.StringToCurves(size=size, string="2", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_4 = g.StringToCurves(size=size, string="4", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_5 = g.StringToCurves(size=size, string="5", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_6 = g.StringToCurves(size=size, string="6", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_7 = g.StringToCurves(size=size, string="7", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_8 = g.StringToCurves(size=size, string="8", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        string_to_curves_9 = g.StringToCurves(size=size, string="9", font=bpy.data.fonts.get("DejaVu Sans ExtraLight"), pivot_point="Bottom Left").props(width=190.0, hide=True)
        join_geometry = g.JoinGeometry((string_to_curves, string_to_curves_1, string_to_curves_3, string_to_curves_2, string_to_curves_4, string_to_curves_5, string_to_curves_6, string_to_curves_7, string_to_curves_8, string_to_curves_9))
        fill.switch.geometry(join_geometry, g.FillCurve(join_geometry)) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Fill Curve": ("GeometryNodeFillCurve", (389.6, 21.21), None, (("Curve", "Join Geometry", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-663.24, 44.78), None, ()),
            "Group Output": ("NodeGroupOutput", (776.61, 114.82), None, (("Geometry", "Switch", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (189.1, 60.19), None, (("Geometry", "String to Curves", "Curve Instances"), ("Geometry", "String to Curves.001", "Curve Instances"), ("Geometry", "String to Curves.002", "Curve Instances"), ("Geometry", "String to Curves.003", "Curve Instances"), ("Geometry", "String to Curves.004", "Curve Instances"), ("Geometry", "String to Curves.005", "Curve Instances"), ("Geometry", "String to Curves.006", "Curve Instances"), ("Geometry", "String to Curves.007", "Curve Instances"), ("Geometry", "String to Curves.008", "Curve Instances"), ("Geometry", "String to Curves.009", "Curve Instances"), )),
            "String to Curves": ("GeometryNodeStringToCurves", (-186.81, 272.25), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (-186.81, 211.75), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.002": ("GeometryNodeStringToCurves", (-186.81, 90.75), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.003": ("GeometryNodeStringToCurves", (-186.81, 151.25), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.004": ("GeometryNodeStringToCurves", (-186.81, 30.25), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.005": ("GeometryNodeStringToCurves", (-186.81, -30.25), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.006": ("GeometryNodeStringToCurves", (-186.81, -90.75), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.007": ("GeometryNodeStringToCurves", (-186.81, -151.25), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.008": ("GeometryNodeStringToCurves", (-186.81, -211.75), None, (("Size", "Group Input", "Size"), )),
            "String to Curves.009": ("GeometryNodeStringToCurves", (-186.81, -272.25), None, (("Size", "Group Input", "Size"), )),
            "Switch": ("GeometryNodeSwitch", (561.01, 146.15), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Group Input", "Fill"), ("True", "Fill Curve", "Mesh"), )),
        }