from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.SPIsoparametricCurveIntern import SPIsoparametricCurveIntern
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern


class SPCurveContinuousWithSurface(CustomGeometryGroup):
    _name = "SP - Curve Continuous with Surface "
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_curve_continuous_with_surface_", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        target_curve = tree.inputs.object("Target Curve", optional_label=True)
        _menu = tree.inputs.menu("Menu", expanded=True, optional_label=True)
        length = tree.inputs.float("Length", 0.7, min_value=0.0, max_value=3.0, structure_type="SINGLE", force_non_field=True)
        parameter = tree.inputs.float("Parameter", 0.7256637, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern().props(width=348.45)
        with g.Frame():
            math_1 = length + 1.0
            reroute = g.Reroute(input=parameter).props(width=19.0)
            compare = reroute > 0.5
            compare_1 = reroute.o.output % 0.5 > 0.25
            reroute_1 = g.Reroute(input=compare).props(width=19.0)
            mix = g.Mix.float(reroute_1, math_1)
            mix_1 = g.Mix.float(reroute_1, b=math_1)
            reroute_2 = g.Reroute(input=reroute.o.output * 4.0 % 1.0).props(width=19.0)
            switch = (compare_1 ^ compare).switch.float(1.0 - reroute_2, reroute_2)
        object_info = g.ObjectInfo(object=target_curve, transform_space="RELATIVE")
        _reroute_3 = g.Reroute().props(label="TODO keep only first/last span", width=19.0)
        sp_isoparametric_curve_intern = SPIsoparametricCurveIntern(**{"Target Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry, "Direction U/V": compare_1}, Parameter=switch).props(width=314.44)
        (
            SPCropOrExtendCurve(Geometry=g.Reroute(input=sp_isoparametric_curve_intern.o.output).props(width=19.0), **{"End 1": mix.o.result_float, "End 2": mix_1.o.result_float}).props(width=226.1)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (535.1, -415.52), "Frame.005", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (321.26, -205.0), "Frame.005", (("A", "Math.001", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (130.72, -483.43), "Frame.005", (("A", "Reroute.005", "Output"), )),
            "Frame.005": ("NodeFrame", (365.67, -55.59), None, ()),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2801.17, -218.74), None, (("Geometry", "Group.003", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1643.64, 144.98), None, (("Direction U/V", "Compare.001", "Result"), ("Meshed Patch", "Object Info", "Geometry"), ("Parameter", "Switch.001", "Output"), ("Target Transform", "Object Info", "Transform"), )),
            "Group.003": ("GeometryNodeGroup", (2498.43, -189.58), None, (("End 1", "Mix.001", "Result"), ("End 2", "Mix.002", "Result"), ("Geometry", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (2020.55, -43.06), None, ()),
            "Math": ("ShaderNodeMath", (779.98, -499.34), "Frame.005", (("Value#1", "Reroute.006", "Output"), )),
            "Math.001": ("ShaderNodeMath", (157.71, -211.38), "Frame.005", (("Value", "Reroute.005", "Output"), )),
            "Math.002": ("ShaderNodeMath", (182.38, -35.49), "Frame.005", (("Value", "Reroute.005", "Output"), )),
            "Math.003": ("ShaderNodeMath", (359.58, -30.04), "Frame.005", (("Value", "Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (333.0, -804.76), "Frame.005", (("Value", "Group Input", "Length"), )),
            "Mix.001": ("ShaderNodeMix", (668.72, -676.36), "Frame.005", (("A", "Math.004", "Value"), ("Factor", "Reroute.002", "Output"), )),
            "Mix.002": ("ShaderNodeMix", (663.89, -867.2), "Frame.005", (("B", "Math.004", "Value"), ("Factor", "Reroute.002", "Output"), )),
            "Object Info": ("GeometryNodeObjectInfo", (127.41, 179.95), None, (("Object", "Group Input", "Target Curve"), )),
            "Reroute": ("NodeReroute", (2463.08, -31.0), None, ()),
            "Reroute.001": ("NodeReroute", (2434.54, -225.99), None, (("Input", "Group.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (581.47, -782.55), "Frame.005", (("Input", "Compare.005", "Result"), )),
            "Reroute.005": ("NodeReroute", (35.21, -194.38), "Frame.005", (("Input", "Group Input", "Parameter"), )),
            "Reroute.006": ("NodeReroute", (743.86, -498.11), "Frame.005", (("Input", "Math.003", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (993.73, -370.83), "Frame.005", (("False", "Math", "Value"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.006", "Output"), )),
        }