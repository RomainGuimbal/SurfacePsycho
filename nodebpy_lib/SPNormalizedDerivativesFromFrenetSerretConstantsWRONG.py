from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPNormalizedDerivativesFromFrenetSerretConstantsWRONG(CustomGeometryGroup):
    _name = "SP - Normalized Derivatives from Frenet-Serret Constants WRONG"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 360, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tension = tree.inputs.float("Tension", 1.0, structure_type="SINGLE", force_non_field=True)
        tangent = tree.inputs.vector("Tangent", (0.0, 0.0, 0.0), hide_value=True)
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 0.0), hide_value=True)
        binormal = tree.inputs.vector("Binormal", (0.0, 0.0, 0.0), hide_value=True)
        k = tree.inputs.float("k", 0.0)
        dk_ds = tree.inputs.float("dk/ds", 0.0)
        d2k_ds2 = tree.inputs.float("d²k/ds²", 0.0)
        node = tree.inputs.float("τ", 0.0)
        d_ds = tree.inputs.float("dτ/ds", 0.0)
        velocity = tree.outputs.vector("Velocity")
        acceleration = tree.outputs.vector("Acceleration")
        jerk = tree.outputs.vector("Jerk")
        snap = tree.outputs.vector("Snap")

        reroute = g.Reroute(input=(tension * d_ds).props(hide=True)).props(width=19.0)
        reroute_1 = g.Reroute(input=d2k_ds2).props(width=19.0)
        reroute_2 = g.Reroute(input=(tension * dk_ds).props(hide=True)).props(width=19.0)
        reroute_3 = g.Reroute(input=tangent).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=normal).props(width=19.0)
        reroute_6 = g.Reroute(input=g.Reroute(input=g.Reroute(input=tension).props(width=19.0).o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=node).props(width=19.0)
        reroute_8 = g.Reroute(input=binormal).props(width=19.0)
        reroute_9 = g.Reroute(input=k).props(width=19.0)
        with g.Frame():
            reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            math_1 = (reroute_13.o.output * (reroute_12.o.output * reroute_12).props(hide=True)).props(hide=True)
            math_2 = (g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output - (reroute_13.o.output ** 3.0 + math_1).props(hide=True)).props(hide=True)
            math_3 = (reroute_13.o.output * g.Reroute(input=reroute.o.output).props(width=19.0)).props(hide=True)
            vector_math = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output * ((2.0 * reroute_10 * reroute_11).props(hide=True) + math_3).props(hide=True)
            vector_math_1 = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output * ((reroute_13.o.output * reroute_10).props(hide=True) * 3.0)
            vector_math_2 = (g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output * math_2 - vector_math_1).props(hide=True)
            vector_math_3 = (vector_math_2 + vector_math).props(hide=True)
        with g.Frame():
            reroute_14 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            vector_math_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output * (reroute_15.o.output * reroute_15).props(hide=True)
            vector_math_5 = g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output * (reroute_7.o.output * reroute_14).props(hide=True)
            vector_math_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output * g.Reroute(input=reroute_2.o.output).props(width=19.0)
            vector_math_7 = ((vector_math_6 - vector_math_4).props(hide=True) + vector_math_5).props(hide=True)
        vector_math_8 = reroute_5.o.output * reroute_9
        with g.Frame():
            reroute_16 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_17 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_4.o.output * reroute_16 >> velocity
            vector_math_8 * (reroute_17.o.output * reroute_17) >> acceleration
            vector_math_7 * reroute_6.o.output ** 3.0 >> jerk
            vector_math_3 * reroute_6.o.output ** 4.0 >> snap
        viewer = g.Viewer()
        viewer.items.float(reroute_16, "Tension")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-567.47, 39.18), None, ()),
            "Frame.001": ("NodeFrame", (691.93, 649.59), None, ()),
            "Frame.010": ("NodeFrame", (-544.61, 523.06), None, ()),
            "Group Input": ("NodeGroupInput", (-1512.93, 322.57), None, ()),
            "Group Output": ("NodeGroupOutput", (1241.2, 458.34), None, (("Acceleration", "Vector Math.003", "Vector"), ("Jerk", "Vector Math.002", "Vector"), ("Snap", "Vector Math.001", "Vector"), ("Velocity", "Vector Math.004", "Vector"), )),
            "Math": ("ShaderNodeMath", (66.34, -529.55), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Math.001": ("ShaderNodeMath", (66.34, -362.01), "Frame.001", (("Value", "Reroute.017", "Output"), )),
            "Math.002": ("ShaderNodeMath", (-1147.55, 186.22), None, (("Value", "Group Input", "Tension"), ("Value#1", "Group Input", "dk/ds"), )),
            "Math.003": ("ShaderNodeMath", (66.34, -191.32), "Frame.001", (("Value", "Reroute.019", "Output"), ("Value#1", "Reroute.019", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-1149.26, 114.31), None, (("Value", "Group Input", "Tension"), ("Value#1", "Group Input", "dτ/ds"), )),
            "Math.005": ("ShaderNodeMath", (255.38, -123.24), "Frame.010", (("Value", "Reroute.008", "Output"), ("Value#1", "Reroute.008", "Output"), )),
            "Math.006": ("ShaderNodeMath", (527.79, -333.65), "Frame", (("Value", "Reroute.009", "Output"), ("Value#1", "Math.011", "Value"), )),
            "Math.007": ("ShaderNodeMath", (172.16, -262.39), "Frame", (("Value", "Reroute.010", "Output"), )),
            "Math.009": ("ShaderNodeMath", (177.45, -189.66), "Frame", (("Value", "Reroute.010", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.010": ("ShaderNodeMath", (177.56, -30.39), "Frame", (("Value", "Math.009", "Value"), )),
            "Math.011": ("ShaderNodeMath", (354.42, -363.43), "Frame", (("Value", "Math.007", "Value"), ("Value#1", "Math.012", "Value"), )),
            "Math.012": ("ShaderNodeMath", (175.37, -425.53), "Frame", (("Value", "Reroute.010", "Output"), ("Value#1", "Math.014", "Value"), )),
            "Math.013": ("ShaderNodeMath", (233.13, -409.3), "Frame.010", (("Value", "Reroute.026", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Math.014": ("ShaderNodeMath", (176.78, -462.54), "Frame", (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.015": ("ShaderNodeMath", (169.0, -681.41), "Frame", (("Value", "Math.016", "Value"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.016": ("ShaderNodeMath", (169.87, -520.14), "Frame", (("Value#1", "Reroute.006", "Output"), )),
            "Math.017": ("ShaderNodeMath", (540.12, -514.78), "Frame", (("Value", "Math.015", "Value"), ("Value#1", "Math.018", "Value"), )),
            "Math.018": ("ShaderNodeMath", (169.0, -719.96), "Frame", (("Value", "Reroute.010", "Output"), ("Value#1", "Reroute.007", "Output"), )),
            "Reroute": ("NodeReroute", (39.85, -293.89), "Frame.010", (("Input", "Reroute.028", "Output"), )),
            "Reroute.001": ("NodeReroute", (-133.45, 794.66), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.002": ("NodeReroute", (48.65, -146.26), "Frame.001", (("Input", "Reroute.017", "Output"), )),
            "Reroute.003": ("NodeReroute", (40.69, -318.67), "Frame.010", (("Input", "Reroute.022", "Output"), )),
            "Reroute.004": ("NodeReroute", (157.73, -472.77), "Frame", (("Input", "Reroute.011", "Output"), )),
            "Reroute.005": ("NodeReroute", (45.42, -140.37), "Frame", (("Input", "Reroute.024", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -385.01), "Frame", (("Input", "Reroute.022", "Output"), )),
            "Reroute.007": ("NodeReroute", (35.21, -487.01), "Frame", (("Input", "Reroute.020", "Output"), )),
            "Reroute.008": ("NodeReroute", (217.83, -130.65), "Frame.010", (("Input", "Reroute", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -419.01), "Frame", (("Input", "Reroute.021", "Output"), )),
            "Reroute.010": ("NodeReroute", (35.21, -351.01), "Frame", (("Input", "Reroute.028", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -453.01), "Frame", (("Input", "Reroute.026", "Output"), )),
            "Reroute.012": ("NodeReroute", (45.42, -119.04), "Frame", (("Input", "Reroute.023", "Output"), )),
            "Reroute.013": ("NodeReroute", (45.42, -161.71), "Frame", (("Input", "Reroute.027", "Output"), )),
            "Reroute.014": ("NodeReroute", (35.52, -238.01), "Frame.010", (("Input", "Reroute.024", "Output"), )),
            "Reroute.015": ("NodeReroute", (39.76, -211.19), "Frame.010", (("Input", "Reroute.023", "Output"), )),
            "Reroute.016": ("NodeReroute", (35.21, -265.55), "Frame.010", (("Input", "Reroute.027", "Output"), )),
            "Reroute.017": ("NodeReroute", (368.38, 869.88), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.018": ("NodeReroute", (-106.67, 876.28), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.019": ("NodeReroute", (35.21, -277.79), "Frame.001", (("Input", "Reroute.017", "Output"), )),
            "Reroute.020": ("NodeReroute", (-798.68, 105.11), None, (("Input", "Math.004", "Value"), )),
            "Reroute.021": ("NodeReroute", (-794.86, 154.03), None, (("Input", "Group Input", "d²k/ds²"), )),
            "Reroute.022": ("NodeReroute", (-794.86, 176.34), None, (("Input", "Math.002", "Value"), )),
            "Reroute.023": ("NodeReroute", (-794.86, 265.58), None, (("Input", "Group Input", "Tangent"), )),
            "Reroute.024": ("NodeReroute", (-794.86, 243.27), None, (("Input", "Group Input", "Normal"), )),
            "Reroute.025": ("NodeReroute", (-794.86, 287.89), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.026": ("NodeReroute", (-794.86, 131.72), None, (("Input", "Group Input", "τ"), )),
            "Reroute.027": ("NodeReroute", (-794.86, 220.96), None, (("Input", "Group Input", "Binormal"), )),
            "Reroute.028": ("NodeReroute", (-794.86, 198.65), None, (("Input", "Group Input", "k"), )),
            "Vector Math": ("ShaderNodeVectorMath", (858.48, -169.43), "Frame.010", (("Vector", "Vector Math.035", "Vector"), ("Vector#1", "Vector Math.038", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (280.77, -495.75), "Frame.001", (("Scale", "Math", "Value"), ("Vector", "Vector Math.040", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (273.32, -333.8), "Frame.001", (("Scale", "Math.001", "Value"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (266.81, -173.71), "Frame.001", (("Scale", "Math.003", "Value"), ("Vector", "Vector Math.031", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (258.43, -30.37), "Frame.001", (("Scale", "Reroute.002", "Output"), ("Vector", "Reroute.001", "Output"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (711.52, -389.58), "Frame", (("Scale", "Math.017", "Value"), ("Vector", "Reroute.013", "Output"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (-173.84, 742.71), None, (("Scale", "Reroute.028", "Output"), ("Vector", "Reroute.024", "Output"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (426.08, -30.44), "Frame.010", (("Scale", "Math.005", "Value"), ("Vector", "Reroute.015", "Output"), )),
            "Vector Math.035": ("ShaderNodeVectorMath", (681.65, -123.25), "Frame.010", (("Vector", "Vector Math.039", "Vector"), ("Vector#1", "Vector Math.034", "Vector"), )),
            "Vector Math.038": ("ShaderNodeVectorMath", (420.6, -311.57), "Frame.010", (("Scale", "Math.013", "Value"), ("Vector", "Reroute.016", "Output"), )),
            "Vector Math.039": ("ShaderNodeVectorMath", (427.42, -170.38), "Frame.010", (("Scale", "Reroute.003", "Output"), ("Vector", "Reroute.014", "Output"), )),
            "Vector Math.040": ("ShaderNodeVectorMath", (975.14, -285.58), "Frame", (("Vector", "Vector Math.041", "Vector"), ("Vector#1", "Vector Math.027", "Vector"), )),
            "Vector Math.041": ("ShaderNodeVectorMath", (974.29, -247.89), "Frame", (("Vector", "Vector Math.045", "Vector"), ("Vector#1", "Vector Math.044", "Vector"), )),
            "Vector Math.044": ("ShaderNodeVectorMath", (706.28, -75.56), "Frame", (("Scale", "Math.010", "Value"), ("Vector", "Reroute.012", "Output"), )),
            "Vector Math.045": ("ShaderNodeVectorMath", (712.39, -231.83), "Frame", (("Scale", "Math.006", "Value"), ("Vector", "Reroute.005", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1135.8, 307.56), None, (("Tension", "Reroute.002", "Output"), )),
        }