from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class OLDResamplePatch(CustomGeometryGroup):
    _name = "OLD Resample Patch"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_resample_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        cp = tree.inputs.vector("CP", (0.0, 0.0, 0.0), hide_value=True)
        cp_count = tree.inputs.integer("CP Count", 0)
        resampled_count = tree.inputs.integer("Resampled Count", 0)
        curve_points = tree.outputs.vector("Curve Points")

        reroute = g.Reroute(input=cp_count).props(width=19.0)
        with g.Frame("Spline parameter"):
            math_1 = (g.Index().o.index / reroute).floor() / (resampled_count - 1.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(mesh, cp, g.Math.floored_modulo(g.Index(), reroute).props(hide=True))
        repeat_zone = g.RepeatZone(reroute_1.o.output - 1.0)
        geometry = repeat_zone.items.geometry(g.Points((resampled_count + 1.0) * reroute_1), "Geometry")
        result = repeat_zone.items.vector(sample_index, "Result")
        mix = g.Mix.vector(math_1, result.current, result.current.point.at(g.Index().o.index + 1.0), clamp_factor=False)
        capture = g.CaptureAttribute.point(geometry=geometry.current)
        value = capture.items.vector(mix.o.result_vector, "Value")
        capture.o.geometry >> geometry.next
        value.output >> result.next
        (
            geometry.result
            >> g.SampleIndex.point.vector(value=result.result, index=g.Math.multiply(g.Index(), reroute))
            >> curve_points
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (653.91, 366.02), None, (("Geometry", "Repeat Input", "Geometry"), ("Value", "Mix.003", "Result#1"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (184.26, 126.88), None, (("Index", "Math.014", "Value"), ("Value", "Repeat Input", "Result"), )),
            "Frame.001": ("NodeFrame", (-552.71, -265.73), None, ()),
            "Group Input": ("NodeGroupInput", (-1137.86, -27.61), None, ()),
            "Group Output": ("NodeGroupOutput", (1190.99, 388.49), None, (("Curve Points", "Sample Index.001", "Value"), )),
            "Index.003": ("GeometryNodeInputIndex", (29.96, -48.2), "Frame.001", ()),
            "Index.004": ("GeometryNodeInputIndex", (497.4, -145.55), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (-177.22, 65.3), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (-722.0, -101.49), None, ()),
            "Math": ("ShaderNodeMath", (211.83, -36.77), "Frame.001", (("Value", "Index.003", "Index"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.005": ("ShaderNodeMath", (391.94, -182.41), "Frame.001", (("Value", "Group Input", "Resampled Count"), )),
            "Math.007": ("ShaderNodeMath", (664.67, -86.33), None, (("Value", "Index.004", "Index"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.008": ("ShaderNodeMath", (-812.18, 206.74), None, (("Value", "Group Input", "Resampled Count"), )),
            "Math.009": ("ShaderNodeMath", (389.77, -51.42), "Frame.001", (("Value", "Math", "Value"), )),
            "Math.010": ("ShaderNodeMath", (-370.42, 384.14), None, (("Value", "Reroute.006", "Output"), )),
            "Math.013": ("ShaderNodeMath", (-536.65, 206.18), None, (("Value", "Math.008", "Value"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.014": ("ShaderNodeMath", (-11.84, 116.73), None, (("Value", "Index.005", "Index"), )),
            "Math.016": ("ShaderNodeMath", (-556.0, -141.0), None, (("Value", "Index.006", "Index"), ("Value#1", "Reroute.007", "Output"), )),
            "Math.017": ("ShaderNodeMath", (577.92, -35.78), "Frame.001", (("Value", "Math.009", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Mix.003": ("ShaderNodeMix", (387.95, 251.94), None, (("A#1", "Repeat Input", "Result"), ("B#1", "Evaluate at Index", "Value"), ("Factor", "Math.017", "Value"), )),
            "Points": ("GeometryNodePoints", (-371.95, 229.43), None, (("Count", "Math.013", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-176.94, 351.74), None, (("Geometry", "Points", "Points"), ("Iterations", "Math.010", "Value"), ("Result", "Sample Index.004", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (827.89, 375.73), None, (("Geometry", "Capture Attribute", "Geometry"), ("Result", "Capture Attribute", "Value"), )),
            "Reroute.006": ("NodeReroute", (-615.97, 120.49), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (-787.24, -199.03), None, (("Input", "Group Input", "CP Count"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1009.58, 401.48), None, (("Geometry", "Repeat Output", "Geometry"), ("Index", "Math.007", "Value"), ("Value", "Repeat Output", "Result"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-372.85, 23.67), None, (("Geometry", "Group Input", "Mesh"), ("Index", "Math.016", "Value"), ("Value", "Group Input", "CP"), )),
        }