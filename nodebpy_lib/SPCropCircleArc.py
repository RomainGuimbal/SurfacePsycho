from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.evaluate.SPEvaluateCircleAtParameter import SPEvaluateCircleAtParameter
from nodebpy_lib.utils.SPArcRangeProportion import SPArcRangeProportion


class SPCropCircleArc(CustomGeometryGroup):
    _name = "SP - Crop Circle Arc"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_crop_circle_arc", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            boolean_math = (g.Compare.float.equal(end_1, 1.0, 0.0).props(hide=True).o.result & g.Compare.float.equal(end_2, 1.0, 0.0).props(hide=True)).props(hide=True)
        sp_arc_info = SPArcInfo(Geometry=geometry).props(width=189.2)
        sp_arc_range_proportion = SPArcRangeProportion(**{"End 1": end_1, "End 2": end_2, "Start Angle": sp_arc_info.o.start_angle}, Range=sp_arc_info.o.angle_range).props(width=230.81)
        sp_evaluate_circle_at_parameter = SPEvaluateCircleAtParameter(**{"Scaled Basis": sp_arc_info.o.scaled_basis, "Parameter (pseudo angle)": sp_arc_range_proportion}).props(width=216.78)
        reroute = g.Reroute(input=geometry).props(width=19.0)
        (
            boolean_math.switch.geometry(g.SetPosition(geometry=reroute, position=sp_evaluate_circle_at_parameter.o.position), reroute)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (202.65, -63.57), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (30.25, -39.25), "Frame.001", (("A", "Group Input", "End 1"), )),
            "Compare.001": ("FunctionNodeCompare", (31.33, -73.36), "Frame.001", (("A", "Group Input", "End 2"), )),
            "Frame.001": ("NodeFrame", (-45.53, 173.7), None, ()),
            "Group": ("GeometryNodeGroup", (-239.59, -311.31), None, (("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), ("Range", "Group.001", "Angle Range"), ("Start Angle", "Group.001", "Start Angle"), )),
            "Group Input": ("NodeGroupInput", (-1207.93, 8.32), None, ()),
            "Group Output": ("NodeGroupOutput", (943.92, 26.16), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-783.05, -170.42), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (72.18, -95.81), None, (("Parameter (pseudo angle)", "Group", "Parameter (pseudo angle)"), ("Scaled Basis", "Group.001", "Scaled Basis"), )),
            "Reroute.002": ("NodeReroute", (374.23, -49.82), None, (("Input", "Group Input", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (427.04, 42.74), None, (("Geometry", "Reroute.002", "Output"), ("Position", "Group.002", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (713.98, 104.73), None, (("False", "Set Position", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.002", "Output"), )),
        }