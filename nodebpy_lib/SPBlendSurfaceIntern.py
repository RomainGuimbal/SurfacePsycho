from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareAndConnectBezierPatchIntern import SPPrepareAndConnectBezierPatchIntern


class SPBlendSurfaceIntern(CustomGeometryGroup):
    _name = "SP - Blend Surface [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        transform = tree.inputs.matrix("Transform", description="Transformation matrix containing the location, rotation and scale of the object")
        geometry = tree.inputs.geometry("Geometry")
        segment_index = tree.inputs.integer("Segment Index", 0)
        output = tree.inputs.float("Output", 0.0)
        output_1 = tree.inputs.boolean("Output", False)
        output_2 = tree.inputs.matrix("Output")
        output_3 = tree.inputs.geometry("Output")
        output_4 = tree.inputs.integer("Output", 0)
        output_5 = tree.inputs.float("Output", 0.0)
        output_6 = tree.inputs.integer("Output", 0)
        output_7 = tree.inputs.integer("Output", 0)
        portion_1 = tree.inputs.vector("Portion 1", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_2 = tree.inputs.vector("Portion 2", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, subtype="FACTOR")
        prolongate_if_straight = tree.inputs.boolean("Prolongate if Straight", False)
        offset_parallel_1 = tree.inputs.float("Offset parallel 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        offset_parallel_2 = tree.inputs.float("Offset parallel 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        bias_angle = tree.inputs.float("Bias Angle", 0.0, subtype="ANGLE")
        ignore_target_trim_contour_1 = tree.inputs.boolean("Ignore Target Trim Contour 1", False)
        ignore_target_trim_contour_2 = tree.inputs.boolean("Ignore Target Trim Contour 2", False)
        debug_tension_1 = tree.inputs.float("Debug Tension 1", -0.4)
        debug_tension_2 = tree.inputs.float("Debug Tension 2", 0.4)
        output_8 = tree.outputs.geometry("Output")

        integer_math = ((output_6 + 1).props(width=100.0, hide=True) + (output_7 + 1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        sp_prepare_and_connect_bezier_patch_intern = SPPrepareAndConnectBezierPatchIntern(Self=g.Grid(vertices_y=integer_math, vertices_x=2).props(hide=True), **{"Self Side": 1}, Invert=False, **{"Continuity Level": output_6}, Transform=transform, **{"Meshed Target": geometry, "Target Segment": segment_index, "Angle Bias": g.Reroute(input=bias_angle).props(width=19.0)}, Tension=output, **{"Debug Tension": g.Reroute(input=debug_tension_1).props(width=19.0)}, Portion=portion_1, **{"Perpendicular Offset": offset_parallel_1, "Ignore Trim Contour": ignore_target_trim_contour_1, "Prolongate If Straight": g.Reroute(input=prolongate_if_straight).props(width=19.0)}).props(width=300.0)
        (
            SPPrepareAndConnectBezierPatchIntern(Self=sp_prepare_and_connect_bezier_patch_intern, **{"Self Side": 3}, Invert=output_1, **{"Continuity Level": output_7}, Transform=output_2, **{"Meshed Target": output_3, "Target Segment": output_4, "Angle Bias": bias_angle}, Tension=output_5, **{"Debug Tension": debug_tension_2}, Portion=portion_2, **{"Perpendicular Offset": g.Reroute(input=offset_parallel_2).props(width=19.0), "Ignore Trim Contour": g.Reroute(input=ignore_target_trim_contour_2).props(width=19.0), "Prolongate If Straight": prolongate_if_straight}).props(width=300.0)
            >> output_8
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Grid": ("GeometryNodeMeshGrid", (91.13, 405.06), None, (("Vertices Y", "Integer Math.002", "Value"), )),
            "Group Input": ("NodeGroupInput", (-631.56, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1189.81, -210.43), None, (("Output", "Group.003", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (280.12, 481.79), None, (("Angle Bias", "Reroute.004", "Output"), ("Continuity Level", "Group Input", "Output#6"), ("Debug Tension", "Reroute.002", "Output"), ("Ignore Trim Contour", "Group Input", "Ignore Target Trim Contour 1"), ("Meshed Target", "Group Input", "Geometry"), ("Perpendicular Offset", "Group Input", "Offset parallel 1"), ("Portion", "Group Input", "Portion 1"), ("Prolongate If Straight", "Reroute.003", "Output"), ("Self", "Grid", "Mesh"), ("Target Segment", "Group Input", "Segment Index"), ("Tension", "Group Input", "Output"), ("Transform", "Group Input", "Transform"), )),
            "Group.003": ("GeometryNodeGroup", (671.61, -206.25), None, (("Angle Bias", "Group Input", "Bias Angle"), ("Continuity Level", "Group Input", "Output#7"), ("Debug Tension", "Group Input", "Debug Tension 2"), ("Ignore Trim Contour", "Reroute", "Output"), ("Invert", "Group Input", "Output#1"), ("Meshed Target", "Group Input", "Output#3"), ("Perpendicular Offset", "Reroute.001", "Output"), ("Portion", "Group Input", "Portion 2"), ("Prolongate If Straight", "Group Input", "Prolongate if Straight"), ("Self", "Group.002", "Output"), ("Target Segment", "Group Input", "Output#4"), ("Tension", "Group Input", "Output#5"), ("Transform", "Group Input", "Output#2"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-166.36, 407.79), None, (("Value", "Group Input", "Output#6"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-169.07, 373.87), None, (("Value", "Group Input", "Output#7"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-43.34, 392.58), None, (("Value", "Integer Math", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Reroute": ("NodeReroute", (91.84, -534.86), None, (("Input", "Group Input", "Ignore Target Trim Contour 2"), )),
            "Reroute.001": ("NodeReroute", (336.15, -722.44), None, (("Input", "Group Input", "Offset parallel 2"), )),
            "Reroute.002": ("NodeReroute", (127.29, -197.01), None, (("Input", "Group Input", "Debug Tension 1"), )),
            "Reroute.003": ("NodeReroute", (70.46, -120.96), None, (("Input", "Group Input", "Prolongate if Straight"), )),
            "Reroute.004": ("NodeReroute", (104.16, -151.79), None, (("Input", "Group Input", "Bias Angle"), )),
        }