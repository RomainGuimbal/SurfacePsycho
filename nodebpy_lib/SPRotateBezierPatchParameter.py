from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropAndBiasBezierPatch import SPCropAndBiasBezierPatch
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPRotateBezierPatchParameter(CustomGeometryGroup):
    _name = "SP - Rotate Bezier Patch Parameter"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        angle = tree.inputs.float("Angle", 0.0, description="Angle to rotate the input vector by", subtype="ANGLE")
        additional_sample_u = tree.inputs.integer("Additional Sample U", 0, min_value=-10, max_value=10)
        additional_sample_v = tree.inputs.integer("Additional Sample V", 0, min_value=-10, max_value=10)
        range_u = tree.inputs.vector("Range U", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        range_v = tree.inputs.vector("Range V", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _dial_gizmo = g.DialGizmo(value=(angle,), position=(0.5, 0.5, 0.0), screen_space=False, radius=0.707105)
        _reroute = g.Reroute().props(label="Plot deviation", width=19.0)
        _reroute_1 = g.Reroute().props(label="Bias", width=19.0)
        reroute_2 = g.Reroute(input=range_u).props(width=19.0)
        reroute_3 = g.Reroute(input=range_v).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Add trim if no trim"):
            domain_size = g.DomainSize(separate_geometry.o.selection).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            store_named_attribute = ((SPGridMesh(**{"Shade Smooth": False}).props(width=254.36) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
            switch = g.Compare.integer.equal(domain_size.o.point_count, 0).o.result.switch.geometry(separate_geometry.o.selection, store_named_attribute)
        with g.Frame("Grid"):
            reroute_4 = g.Reroute(input=angle).props(width=19.0)
            reroute_5 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_5})
            integer_math = (sp_retrieve_grid_size.o.u_count + additional_sample_u).props(hide=True)
            integer_math_1 = (sp_retrieve_grid_size.o.v_count + additional_sample_v).props(hide=True)
            sp_grid_mesh = SPGridMesh(**{"U Count": integer_math, "V Count": integer_math_1}).props(width=254.36)
            with g.Frame("Crop"):
                sp_crop_and_bias_bezier_patch = SPCropAndBiasBezierPatch(Grid=sp_grid_mesh, **{"Range U": range_u, "Range V": range_v}).props(width=237.07)
            with g.Frame("Rotate"):
                set_position = (sp_crop_and_bias_bezier_patch >> g.SetPosition(position=g.VectorRotate(vector=g.Position(), angle=0.0 - reroute_4, center=(0.5, 0.5, 0.0)))).props(hide=True)
            sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": g.Reroute(input=reroute_5.o.output).props(width=19.0), "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "UV Mesh": set_position}).props(width=254.36)
            sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=sp_evaluate_bezier_patch, **{"U Count": integer_math, "V Count": integer_math_1}).props(width=265.68)
        with g.Frame("Contour"):
            with g.Frame("Rotate"):
                vector_rotate = g.VectorRotate(vector=g.Position(), angle=reroute_4, center=(0.5, 0.5, 0.0))
            with g.Frame("Crop"):
                output = g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output
                math_1 = (1.0 - output.y).props(hide=True)
                reroute_6 = g.Reroute(input=output.x).props(width=19.0)
                with g.Frame("Avoid 0 division"):
                    reroute_7 = g.Reroute(input=math_1).props(width=19.0)
                    reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
                    reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                    with g.Frame("Switch if t2 is closer to 1 than t1"):
                        compare = (abs((reroute_7.o.output - 1.0).props(hide=True)).props(hide=True) > abs((reroute_9.o.output - 1.0).props(hide=True)).props(hide=True)).props(width=100.0, hide=True)
                    reroute_10 = g.Reroute(input=compare).props(width=19.0)
                    reroute_11 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
                    switch_1 = reroute_10.o.output.switch.float(reroute_8, reroute_11)
                    switch_2 = reroute_10.o.output.switch.float(reroute_11, reroute_8)
                output_1 = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output
                math_2 = (1.0 - output_1.x).props(hide=True)
                reroute_12 = g.Reroute(input=output_1.y).props(width=19.0)
                with g.Frame("Avoid 0 division"):
                    reroute_13 = g.Reroute(input=math_2).props(width=19.0)
                    reroute_14 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
                    with g.Frame("Switch if t2 is closer to 1 than t1"):
                        compare_1 = (abs((reroute_14.o.output - 1.0).props(hide=True)).props(hide=True) > abs((reroute_13.o.output - 1.0).props(hide=True)).props(hide=True)).props(width=100.0, hide=True)
                    reroute_15 = g.Reroute(input=compare_1).props(width=19.0)
                    reroute_16 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
                    reroute_17 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
                    switch_3 = reroute_15.o.output.switch.float(reroute_17, reroute_16)
                    switch_4 = reroute_15.o.output.switch.float(reroute_16, reroute_17)
                with g.Frame("b-a / 1-a"):
                    reroute_18 = g.Reroute(input=switch_2).props(label="a", width=19.0)
                    math_3 = (g.Reroute(input=switch_1).props(label="b", width=19.0).o.output - reroute_18).props(hide=True)
                    math_4 = (math_3 / (1.0 - reroute_18).props(hide=True)).props(hide=True)
                with g.Frame("b-a / 1-a"):
                    reroute_19 = g.Reroute(input=switch_3).props(label="a", width=19.0)
                    math_5 = (g.Reroute(input=switch_4).props(label="b", width=19.0).o.output - reroute_19).props(hide=True)
                    math_6 = (math_5 / (1.0 - reroute_19).props(hide=True)).props(hide=True)
                map_range = vector_rotate.o.vector.map_range(g.CombineXYZ(x=math_1, y=math_2), clamp=False).map_range(from_max=g.CombineXYZ(x=math_4, y=math_6), clamp=False)
            set_position_1 = (g.Reroute(input=switch).props(width=19.0) >> g.SetPosition(position=map_range)).props(hide=True)
        join_geometry = g.JoinGeometry((sp_interpolate_bezier_patch_uniform, set_position_1))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1975.18, -151.19), "Frame.012", (("X", "Math.011", "Value"), ("Y", "Math.002", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (1974.92, -275.8), "Frame.012", (("X", "Math.008", "Value"), ("Y", "Math.014", "Value"), )),
            "Compare": ("FunctionNodeCompare", (375.39, -37.98), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (370.32, -66.1), "Frame.005", (("A", "Math.005", "Value"), ("B", "Math.006", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (370.2, -65.96), "Frame.008", (("A", "Math.012", "Value"), ("B", "Math.013", "Value"), )),
            "Dial Gizmo": ("GeometryNodeGizmoDial", (-1288.51, -517.34), None, (("Value", "Group Input", "Angle"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (206.14, -55.92), "Frame.002", (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Frame": ("NodeFrame", (196.18, -240.12), None, ()),
            "Frame.001": ("NodeFrame", (350.78, 757.51), None, ()),
            "Frame.002": ("NodeFrame", (-718.94, -95.91), None, ()),
            "Frame.003": ("NodeFrame", (505.28, -250.94), "Frame.012", ()),
            "Frame.004": ("NodeFrame", (1429.82, -329.45), "Frame.012", ()),
            "Frame.005": ("NodeFrame", (93.18, -42.56), "Frame.003", ()),
            "Frame.006": ("NodeFrame", (479.75, -632.12), "Frame.012", ()),
            "Frame.007": ("NodeFrame", (1404.28, -710.48), "Frame.012", ()),
            "Frame.008": ("NodeFrame", (93.31, -42.56), "Frame.006", ()),
            "Frame.009": ("NodeFrame", (1233.22, -331.09), "Frame.001", ()),
            "Frame.010": ("NodeFrame", (913.46, -344.65), "Frame.001", ()),
            "Frame.011": ("NodeFrame", (1143.76, -56.85), "Frame", ()),
            "Frame.012": ("NodeFrame", (30.18, -421.61), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-1653.87, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (3856.16, 196.33), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (94.09, -151.05), "Frame.001", (("Mesh Grid", "Reroute.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (30.14, -56.06), "Frame.010", (("Grid", "Group.031", "Mesh"), ("Range U", "Group Input", "Range U"), ("Range V", "Group Input", "Range V"), )),
            "Group.029": ("GeometryNodeGroup", (1489.42, -56.1), "Frame.001", (("Control Grid", "Reroute", "Output"), ("U Count", "Group.001", "U Count"), ("UV Mesh", "Set Position.001", "Geometry"), ("V Count", "Group.001", "V Count"), )),
            "Group.031": ("GeometryNodeGroup", (559.67, -229.0), "Frame.001", (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Group.032": ("GeometryNodeGroup", (30.06, -224.47), "Frame.002", ()),
            "Group.033": ("GeometryNodeGroup", (1818.02, -147.58), "Frame.001", (("Geometry", "Group.029", "3D Mesh"), ("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (340.02, -273.75), "Frame.001", (("Value", "Group.001", "U Count"), ("Value#1", "Group Input", "Additional Sample U"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (337.68, -306.77), "Frame.001", (("Value", "Group.001", "V Count"), ("Value#1", "Group Input", "Additional Sample V"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3484.58, 346.03), None, (("Geometry", "Group.033", "Geometry"), ("Geometry", "Set Position", "Geometry"), )),
            "Map Range.001": ("ShaderNodeMapRange", (2228.24, -36.0), "Frame.012", (("From Min#1", "Combine XYZ", "Vector"), ("Vector", "Vector Rotate", "Vector"), )),
            "Map Range.002": ("ShaderNodeMapRange", (2452.69, -45.13), "Frame.012", (("From Max#1", "Combine XYZ.001", "Vector"), ("Vector", "Map Range.001", "Vector"), )),
            "Math": ("ShaderNodeMath", (30.01, -334.05), "Frame.009", (("Value#1", "Reroute.009", "Output"), )),
            "Math.002": ("ShaderNodeMath", (254.82, -206.59), "Frame.012", (("Value#1", "Separate XYZ.001", "X"), )),
            "Math.003": ("ShaderNodeMath", (33.46, -40.15), "Frame.005", (("Value", "Reroute.006", "Output"), )),
            "Math.004": ("ShaderNodeMath", (33.33, -40.01), "Frame.008", (("Value", "Reroute.020", "Output"), )),
            "Math.005": ("ShaderNodeMath", (188.32, -79.62), "Frame.005", (("Value", "Math.007", "Value"), )),
            "Math.006": ("ShaderNodeMath", (188.32, -42.15), "Frame.005", (("Value", "Math.003", "Value"), )),
            "Math.007": ("ShaderNodeMath", (30.08, -76.51), "Frame.005", (("Value", "Reroute.010", "Output"), )),
            "Math.008": ("ShaderNodeMath", (278.23, -65.64), "Frame.004", (("Value", "Math.010", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.009": ("ShaderNodeMath", (111.87, -88.0), "Frame.004", (("Value#1", "Reroute.012", "Output"), )),
            "Math.010": ("ShaderNodeMath", (113.51, -48.99), "Frame.004", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.012", "Output"), )),
            "Math.011": ("ShaderNodeMath", (248.2, -112.7), "Frame.012", (("Value#1", "Separate XYZ", "Y"), )),
            "Math.012": ("ShaderNodeMath", (188.19, -79.48), "Frame.008", (("Value", "Math.017", "Value"), )),
            "Math.013": ("ShaderNodeMath", (188.19, -42.0), "Frame.008", (("Value", "Math.004", "Value"), )),
            "Math.014": ("ShaderNodeMath", (278.23, -65.64), "Frame.007", (("Value", "Math.016", "Value"), ("Value#1", "Math.015", "Value"), )),
            "Math.015": ("ShaderNodeMath", (111.87, -88.0), "Frame.007", (("Value#1", "Reroute.023", "Output"), )),
            "Math.016": ("ShaderNodeMath", (113.51, -48.99), "Frame.007", (("Value", "Reroute.024", "Output"), ("Value#1", "Reroute.023", "Output"), )),
            "Math.017": ("ShaderNodeMath", (29.95, -76.37), "Frame.008", (("Value", "Reroute.021", "Output"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-1423.38, 321.33), None, ()),
            "Position": ("GeometryNodeInputPosition", (29.96, -44.49), "Frame.011", ()),
            "Position.001": ("GeometryNodeInputPosition", (47.99, -253.94), "Frame.009", ()),
            "Reroute": ("NodeReroute", (63.83, -134.39), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -247.1), "Frame.001", (("Input", "Separate Geometry.001", "Inverted"), )),
            "Reroute.002": ("NodeReroute", (35.21, -218.28), "Frame.012", (("Input", "Reroute.008", "Output"), )),
            "Reroute.003": ("NodeReroute", (2703.21, -168.85), None, ()),
            "Reroute.004": ("NodeReroute", (2444.73, -180.34), None, ()),
            "Reroute.005": ("NodeReroute", (35.47, -195.39), "Frame.012", (("Input", "Reroute.007", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.51, -199.23), "Frame.003", (("Input", "Reroute.018", "Output"), )),
            "Reroute.007": ("NodeReroute", (-732.6, -676.82), None, (("Input", "Group Input", "Range U"), )),
            "Reroute.008": ("NodeReroute", (-738.81, -702.03), None, (("Input", "Group Input", "Range V"), )),
            "Reroute.009": ("NodeReroute", (626.61, -840.35), "Frame.001", (("Input", "Group Input", "Angle"), )),
            "Reroute.010": ("NodeReroute", (35.21, -219.36), "Frame.003", (("Input", "Math.011", "Value"), )),
            "Reroute.011": ("NodeReroute", (648.36, -122.39), "Frame.003", (("Input", "Compare.001", "Result"), )),
            "Reroute.012": ("NodeReroute", (43.08, -41.06), "Frame.004", (("Input", "Switch.002", "Output"), )),
            "Reroute.013": ("NodeReroute", (35.21, -117.1), "Frame.004", (("Input", "Switch.001", "Output"), )),
            "Reroute.014": ("NodeReroute", (627.24, -218.07), "Frame.003", (("Input", "Reroute.010", "Output"), )),
            "Reroute.015": ("NodeReroute", (579.65, -203.36), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.016": ("NodeReroute", (187.68, -50.65), "Frame", (("Input", "Switch", "Output"), )),
            "Reroute.018": ("NodeReroute", (394.38, -94.58), "Frame.012", (("Input", "Separate XYZ", "X"), )),
            "Reroute.019": ("NodeReroute", (386.76, -248.28), "Frame.012", (("Input", "Separate XYZ.001", "Y"), )),
            "Reroute.020": ("NodeReroute", (35.51, -199.08), "Frame.006", (("Input", "Math.002", "Value"), )),
            "Reroute.021": ("NodeReroute", (35.21, -219.21), "Frame.006", (("Input", "Reroute.019", "Output"), )),
            "Reroute.022": ("NodeReroute", (648.36, -122.25), "Frame.006", (("Input", "Compare.002", "Result"), )),
            "Reroute.023": ("NodeReroute", (43.08, -41.06), "Frame.007", (("Input", "Switch.003", "Output"), )),
            "Reroute.024": ("NodeReroute", (35.21, -117.1), "Frame.007", (("Input", "Switch.004", "Output"), )),
            "Reroute.025": ("NodeReroute", (627.24, -217.92), "Frame.006", (("Input", "Reroute.021", "Output"), )),
            "Reroute.026": ("NodeReroute", (579.65, -203.21), "Frame.006", (("Input", "Reroute.020", "Output"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-1190.06, 313.78), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (78.43, -58.38), "Frame.012", (("Vector", "Reroute.005", "Output"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (78.43, -190.32), "Frame.012", (("Vector", "Reroute.002", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (2624.43, -70.16), "Frame", (("Geometry", "Reroute.016", "Output"), ("Position", "Map Range.002", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (59.79, -69.88), "Frame.009", (("Geometry", "Group.002", "Grid"), ("Position", "Vector Rotate.001", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (301.56, -247.66), "Frame.002", (("Geometry", "Group.032", "Mesh"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (464.55, -221.1), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (686.11, -67.83), "Frame.002", (("False", "Separate Geometry.001", "Selection"), ("Switch", "Compare", "Result"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (717.43, -189.92), "Frame.003", (("False", "Reroute.014", "Output"), ("Switch", "Reroute.011", "Output"), ("True", "Reroute.015", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (716.5, -36.21), "Frame.003", (("False", "Reroute.015", "Output"), ("Switch", "Reroute.011", "Output"), ("True", "Reroute.014", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (716.5, -36.06), "Frame.006", (("False", "Reroute.026", "Output"), ("Switch", "Reroute.022", "Output"), ("True", "Reroute.025", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (717.43, -189.77), "Frame.006", (("False", "Reroute.025", "Output"), ("Switch", "Reroute.022", "Output"), ("True", "Reroute.026", "Output"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (195.32, -36.05), "Frame.011", (("Angle", "Reroute.009", "Output"), ("Vector", "Position", "Position"), )),
            "Vector Rotate.001": ("ShaderNodeVectorRotate", (226.78, -197.16), "Frame.009", (("Angle", "Math", "Value"), ("Vector", "Position.001", "Position"), )),
        }