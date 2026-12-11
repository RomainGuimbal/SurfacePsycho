from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPFundamentalFormsFromDerivatives(CustomGeometryGroup):
    _name = "SP - Fundamental Forms from Derivatives"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_fundamental_forms_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        su = tree.inputs.vector("Su", (0.0, 0.0, 0.0), hide_value=True)
        suu = tree.inputs.vector("Suu", (0.0, 0.0, 0.0), hide_value=True)
        suv = tree.inputs.vector("Suv", (0.0, 0.0, 0.0), hide_value=True)
        svv = tree.inputs.vector("Svv", (0.0, 0.0, 0.0), hide_value=True)
        sv = tree.inputs.vector("Sv", (0.0, 0.0, 0.0), hide_value=True)
        flipped_normal = tree.inputs.boolean("Flipped Normal", False)
        e = tree.outputs.float("E")
        f = tree.outputs.float("F")
        g_ = tree.outputs.float("G")
        l = tree.outputs.float("L")
        m = tree.outputs.float("M")
        n = tree.outputs.float("N")
        normal = tree.outputs.vector("Normal")
        u_derivative = tree.outputs.vector("U Derivative")
        v_derivative = tree.outputs.vector("V Derivative")
        fundamental_forms = tree.outputs.bundle("Fundamental Forms")

        reroute = g.Reroute(input=su).props(width=19.0)
        with g.Frame("Normal"):
            with g.Frame():
                reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
                switch = flipped_normal.switch.vector(reroute_1, ((0.0, 0.0, 0.0) - reroute_1).props(hide=True)).props(hide=True)
            vector_math = switch.cross(sv).normalize()
        with g.Frame("Metric tensor"):
            reroute_2 = g.Reroute(input=suu).props(label="x_uu", width=19.0)
            reroute_3 = g.Reroute(input=suv).props(label="x_uv", width=19.0)
            reroute_4 = g.Reroute(input=svv).props(label="x_vv", width=19.0)
        reroute_5 = g.Reroute(input=sv).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
        with g.Frame():
            reroute_7 = g.Reroute(input=reroute_6.o.output).props(label="x_u", width=19.0)
            reroute_8 = g.Reroute(input=reroute_5.o.output).props(label="x_v", width=19.0)
            reroute_9 = g.Reroute(input=reroute_7.o.output.dot(reroute_7)).props(label="g11", width=19.0)
            reroute_10 = g.Reroute(input=reroute_7.o.output.dot(reroute_8)).props(label="g12", width=19.0)
            reroute_11 = g.Reroute(input=reroute_8.o.output.dot(reroute_8)).props(label="g22", width=19.0)
        with g.Frame():
            reroute_12 = g.Reroute(input=vector_math).props(label="normal", width=19.0)
            reroute_13 = g.Reroute(input=reroute_2.o.output.dot(reroute_12)).props(label="h11", width=19.0)
            reroute_14 = g.Reroute(input=reroute_3.o.output.dot(reroute_12)).props(label="h12", width=19.0)
            reroute_15 = g.Reroute(input=reroute_4.o.output.dot(reroute_12)).props(label="h22", width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.float(reroute_9, "E")
        combine_bundle.items.float(reroute_10, "F")
        combine_bundle.items.float(reroute_11, "G")
        combine_bundle.items.float(reroute_13, "L")
        combine_bundle.items.float(reroute_14, "M")
        combine_bundle.items.float(reroute_15, "N")
        combine_bundle.items.vector(vector_math, "Normal")
        combine_bundle.items.vector(su, "U Derivative")
        combine_bundle.items.vector(sv, "V Derivative")

        reroute_9 >> e
        reroute_10 >> f
        reroute_11 >> g_
        reroute_13 >> l
        reroute_14 >> m
        reroute_15 >> n
        vector_math >> normal
        su >> u_derivative
        sv >> v_derivative
        combine_bundle.o.bundle >> fundamental_forms

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (1906.9, 23.49), None, (("E", "Reroute.051", "Output"), ("F", "Reroute.053", "Output"), ("G", "Reroute.052", "Output"), ("L", "Reroute.062", "Output"), ("M", "Reroute.115", "Output"), ("N", "Reroute.073", "Output"), ("Normal", "Vector Math.006", "Vector"), ("U Derivative", "Group Input", "Su"), ("V Derivative", "Group Input", "Sv"), )),
            "Frame": ("NodeFrame", (673.84, -130.76), None, ()),
            "Frame.002": ("NodeFrame", (1016.15, 786.18), None, ()),
            "Frame.003": ("NodeFrame", (1042.05, -63.0), None, ()),
            "Frame.005": ("NodeFrame", (393.6, 171.62), None, ()),
            "Frame.006": ("NodeFrame", (30.18, -36.04), "Frame.005", ()),
            "Group Input": ("NodeGroupInput", (-37.39, 243.73), None, ()),
            "Group Output": ("NodeGroupOutput", (2194.01, 408.65), None, (("E", "Reroute.051", "Output"), ("F", "Reroute.053", "Output"), ("Fundamental Forms", "Combine Bundle", "Bundle"), ("G", "Reroute.052", "Output"), ("L", "Reroute.062", "Output"), ("M", "Reroute.115", "Output"), ("N", "Reroute.073", "Output"), ("Normal", "Vector Math.006", "Vector"), ("U Derivative", "Group Input", "Su"), ("V Derivative", "Group Input", "Sv"), )),
            "Reroute": ("NodeReroute", (35.21, -75.36), "Frame.006", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (237.14, 360.85), None, (("Input", "Group Input", "Su"), )),
            "Reroute.002": ("NodeReroute", (36.41, -41.06), "Frame", (("Input", "Group Input", "Suu"), )),
            "Reroute.003": ("NodeReroute", (251.81, 328.28), None, (("Input", "Group Input", "Sv"), )),
            "Reroute.005": ("NodeReroute", (36.01, -73.18), "Frame", (("Input", "Group Input", "Suv"), )),
            "Reroute.006": ("NodeReroute", (35.21, -103.42), "Frame", (("Input", "Group Input", "Svv"), )),
            "Reroute.009": ("NodeReroute", (792.66, 538.7), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.048": ("NodeReroute", (35.21, -216.86), "Frame.003", (("Input", "Vector Math.006", "Vector"), )),
            "Reroute.049": ("NodeReroute", (38.2, -139.56), "Frame.002", (("Input", "Reroute.009", "Output"), )),
            "Reroute.050": ("NodeReroute", (35.21, -346.5), "Frame.002", (("Input", "Reroute.003", "Output"), )),
            "Reroute.051": ("NodeReroute", (293.46, -71.62), "Frame.002", (("Input", "Vector Math", "Value"), )),
            "Reroute.052": ("NodeReroute", (293.46, -331.27), "Frame.002", (("Input", "Vector Math.003", "Value"), )),
            "Reroute.053": ("NodeReroute", (293.46, -201.44), "Frame.002", (("Input", "Vector Math.002", "Value"), )),
            "Reroute.062": ("NodeReroute", (287.9, -74.24), "Frame.003", (("Input", "Vector Math.010", "Value"), )),
            "Reroute.073": ("NodeReroute", (287.9, -332.78), "Frame.003", (("Input", "Vector Math.012", "Value"), )),
            "Reroute.115": ("NodeReroute", (287.9, -203.51), "Frame.003", (("Input", "Vector Math.011", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (60.8, -39.01), "Frame.006", (("False", "Reroute", "Output"), ("Switch", "Group Input", "Flipped Normal"), ("True", "Vector Math.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (92.89, -30.37), "Frame.002", (("Vector", "Reroute.049", "Output"), ("Vector#1", "Reroute.049", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (61.2, -80.94), "Frame.006", (("Vector#1", "Reroute", "Output"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (92.89, -161.32), "Frame.002", (("Vector", "Reroute.049", "Output"), ("Vector#1", "Reroute.050", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (92.89, -292.27), "Frame.002", (("Vector", "Reroute.050", "Output"), ("Vector#1", "Reroute.050", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (286.93, -86.5), "Frame.005", (("Vector", "Switch", "Output"), ("Vector#1", "Group Input", "Sv"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (448.24, -88.54), "Frame.005", (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (80.51, -30.02), "Frame.003", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.048", "Output"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (79.21, -168.01), "Frame.003", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Reroute.048", "Output"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (79.1, -306.68), "Frame.003", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.048", "Output"), )),
        }