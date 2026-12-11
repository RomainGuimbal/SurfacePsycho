from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPResolutionOfContour(CustomGeometryGroup):
    _name = "SP - Resolution of Contour"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_resolution_of_contour", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        res_u = tree.inputs.integer("Res U", 0, structure_type="SINGLE", force_non_field=True)
        res_v = tree.inputs.integer("Res V", 0, structure_type="SINGLE", force_non_field=True)
        res_contour = tree.outputs.integer("Res Contour")

        float_to_integer = g.FloatToInteger(float=g.CombineXYZ(x=res_u, y=res_v).o.vector.length(), rounding_mode="CEILING")

        float_to_integer >> res_contour

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-106.22, -24.14), None, (("X", "Group Input", "Res U"), ("Y", "Group Input", "Res V"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (69.48, -61.16), None, (("Float", "Vector Math", "Value"), )),
            "Group Input": ("NodeGroupInput", (-329.09, -34.45), None, ()),
            "Group Output": ("NodeGroupOutput", (260.73, 0.0), None, (("Res Contour", "Float to Integer", "Integer"), )),
            "Vector Math": ("ShaderNodeVectorMath", (71.09, 49.23), None, (("Vector", "Combine XYZ", "Vector"), )),
        }