from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ThinRodMomentOfInertia(CustomGeometryGroup):
    _name = "Thin Rod Moment of Inertia"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mass = tree.inputs.float("Mass", 0.0, hide_value=True)
        moment_of_inertia = tree.outputs.vector("Moment of Inertia")

        offset_point_in_curve = g.OffsetPointInCurve(offset=1).props(width=140.0)
        math_1 = (mass + mass.point.at(offset_point_in_curve.o.point_index).props(hide=True)).props(hide=True)
        position = g.Position()
        vector_math = (position.o.position.point.at(offset_point_in_curve.o.point_index).props(hide=True) - position).props(hide=True)
        math_2 = ((math_1 * vector_math.dot(vector_math).props(hide=True)).props(hide=True) * 0.08333334).props(label="1/12", hide=True)
        combine_xyz = g.CombineXYZ(x=math_2, y=math_2)

        combine_xyz >> moment_of_inertia

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (480.0, 60.0), None, (("X", "Math.002", "Value"), ("Y", "Math.002", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-240.0, -40.0), None, (("Index", "Offset Point in Curve", "Point Index"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (-240.0, 20.0), None, (("Index", "Offset Point in Curve", "Point Index"), ("Value", "Group Input", "Mass"), )),
            "Group Input": ("NodeGroupInput", (-420.0, 100.0), None, ()),
            "Group Output": ("NodeGroupOutput", (660.0, 60.0), None, (("Moment of Inertia", "Combine XYZ", "Vector"), )),
            "Math": ("ShaderNodeMath", (-60.0, 60.0), None, (("Value", "Group Input", "Mass"), ("Value#1", "Evaluate at Index.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (120.0, 20.0), None, (("Value", "Math", "Value"), ("Value#1", "Vector Math.001", "Value"), )),
            "Math.002": ("ShaderNodeMath", (300.0, 20.0), None, (("Value", "Math.001", "Value"), )),
            "Offset Point in Curve": ("GeometryNodeOffsetPointInCurve", (-420.0, -100.0), None, ()),
            "Position": ("GeometryNodeInputPosition", (-420.0, -40.0), None, ()),
            "Vector Math": ("ShaderNodeVectorMath", (-60.0, -60.0), None, (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Position", "Position"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-60.0, -20.0), None, (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math", "Vector"), )),
        }