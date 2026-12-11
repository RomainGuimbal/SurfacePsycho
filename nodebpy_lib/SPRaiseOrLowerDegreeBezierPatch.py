import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPChangeDegreeBezierPatchIntern import SPChangeDegreeBezierPatchIntern
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough
from nodebpy_lib.utils.math_utils.Argmax import Argmax


class SPRaiseOrLowerDegreeBezierPatch(CustomGeometryGroup):
    _name = "SP - Raise or Lower Degree Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_raise_or_lower_degree_bezier_patch", "show_modifier_manage_panel": False, "is_modifier": True, "is_tool": True, "is_mode_object": True, "is_mode_edit": True, "is_mode_sculpt": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cvs_grid = tree.inputs.geometry("CVs Grid")
        u_iterations = tree.inputs.integer("U Iterations", 1, description="Negative value to lower order and positive to raise", min_value=-10, max_value=20, structure_type="SINGLE", force_non_field=True)
        v_iterations = tree.inputs.integer("V Iterations", 1, min_value=-10, max_value=20, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Deviation", description="Compute Deviation", default_closed=True):
            deviation = tree.inputs.boolean("Deviation", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
            resolution = tree.inputs.integer("Resolution", 16, min_value=1, max_value=512)
        cvs_grid_1 = tree.outputs.geometry("CVs Grid")

        boolean_math = deviation & ((u_iterations < 0) | (v_iterations < 0))
        with g.Frame():
            reroute = g.Reroute(input=cvs_grid).props(width=19.0)
            separate_geometry = g.SeparateGeometry.point(cvs_grid, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.33)
        reroute_2 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        reroute_3 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        sp_change_degree_bezier_patch_intern = SPChangeDegreeBezierPatchIntern(Grid=reroute_3, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "U Iteration": u_iterations, "V Iteration": v_iterations}).props(width=318.15)
        with g.Frame():
            with g.Frame("Deviation"):
                index = g.Index()
                integer_math = (resolution + 1).props(width=100.0, hide=True)
                sp_grid_mesh = SPGridMesh(**{"U Count": integer_math, "V Count": integer_math, "Shade Smooth": False}).props(width=171.66)
                position = g.Position()
                reroute_4 = g.Reroute(input=boolean_math).props(width=19.0)
                reroute_5 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
                sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": reroute_5, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "UV Mesh": sp_grid_mesh})
                sp_evaluate_bezier_patch_1 = SPEvaluateBezierPatch(**{"Control Grid": sp_change_degree_bezier_patch_intern, "U Count": sp_change_degree_bezier_patch_intern.o.u_count, "V Count": sp_change_degree_bezier_patch_intern.o.v_count, "UV Mesh": sp_grid_mesh})
                switch = reroute_4.o.output.switch.geometry(true=sp_evaluate_bezier_patch)
                switch_1 = reroute_4.o.output.switch.geometry(true=sp_evaluate_bezier_patch_1)
                vector_math = g.SampleIndex.point.vector(switch, position, index).props(hide=True).o.value - g.SampleIndex.point.vector(switch_1, position, index).props(hide=True)
                with g.Frame("Correct scale"):
                    object_info = g.ObjectInfo(g.SelfObject().props(width=100.0, hide=True)).props(hide=True, hide_inputs=["As Instance"], hide_outputs=["Transform", "Location", "Rotation", "Geometry"])
                    vector_math_1 = (object_info.o.scale * vector_math).props(width=100.0, hide=True)
                vector_math_2 = vector_math_1.length()
            with g.Frame("Statistics"):
                reroute_6 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
                string = g.String("mm")
                attribute_statistic = g.AttributeStatistic.point.float(switch, attribute=vector_math_2)
                join_strings = g.JoinStrings((g.String("Max"), attribute_statistic.o.max.to_string(3), string), delimiter=" ")
                join_strings_1 = g.JoinStrings((g.String("Mean"), attribute_statistic.o.mean.to_string(3), string), delimiter=" ")
                _warning = g.Warning.info(reroute_6, join_strings_1)
                _warning_1 = g.Warning.info(reroute_6, join_strings)
            with g.Frame("Max point"):
                _argmax = Argmax()
                bounding_box = g.BoundingBox(reroute_5)
                _domain_size = g.DomainSize(switch_1).props(hide=True)
                sample_index = g.SampleIndex.point.vector(switch_1, position)
                string_to_curves = g.StringToCurves(string=join_strings, size=(bounding_box.o.max - bounding_box.o.min).length() / 50.0, font=None, align_x="Center", pivot_point="Bottom Left").props(width=190.0)
                transform_geometry = g.TransformGeometry(geometry=string_to_curves, translation=sample_index.o.value + (0.0, 0.0, 0.1), rotation=(math.pi / 2, 0.0, 0.0)).props(width=140.0)
                geometry_to_instance = g.GeometryToInstance(g.Points(position=sample_index, radius=0.05), transform_geometry)
            switch_2 = reroute_6.o.output.switch.geometry(true=geometry_to_instance)
        reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        with g.Frame():
            sp_smooth_shading_pass_through = SPSmoothShadingPassThrough(New=sp_change_degree_bezier_patch_intern, Reference=reroute_7).props(width=294.45)
            material_pass_through = MaterialPassThrough(**{"Geom To paint": g.JoinGeometry((sp_smooth_shading_pass_through, reroute_2)), "Painted Geom": reroute_1}).props(width=236.83)
        join_geometry = g.JoinGeometry((material_pass_through, switch_2))

        join_geometry >> cvs_grid_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Argmax": ("GeometryNodeGroup", (580.77, -105.82), "Frame.004", ()),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (30.12, -163.84), "Frame.005", (("Attribute", "Vector Math.001", "Value"), ("Geometry", "Switch", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (-576.78, -131.84), None, (("Boolean", "Group Input", "Deviation"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-807.78, -259.78), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (30.07, -426.56), "Frame.004", (("Geometry", "Reroute.005", "Output"), )),
            "Compare": ("FunctionNodeCompare", (-981.12, -212.9), None, (("A", "Group Input", "U Iterations"), )),
            "Compare.001": ("FunctionNodeCompare", (-981.78, -371.62), None, (("A", "Group Input", "V Iterations"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (350.34, -173.99), "Frame.004", (("Geometry", "Switch.001", "Output"), )),
            "Frame": ("NodeFrame", (185.29, 139.12), None, ()),
            "Frame.001": ("NodeFrame", (-1063.59, 257.81), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -30.18), "Frame.003", ()),
            "Frame.003": ("NodeFrame", (-274.76, -216.56), None, ()),
            "Frame.004": ("NodeFrame", (765.0, -590.88), "Frame.003", ()),
            "Frame.005": ("NodeFrame", (1347.88, -45.47), "Frame.003", ()),
            "Frame.006": ("NodeFrame", (798.35, -77.97), "Frame.002", ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1192.9, -147.13), "Frame.004", (("Geometry", "Points.001", "Points"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-294.85, 100.4), None, (("Grid", "Reroute.014", "Output"), ("U Count", "Group.002", "U Count"), ("U Iteration", "Group Input", "U Iterations"), ("V Count", "Group.002", "V Count"), ("V Iteration", "Group Input", "V Iterations"), )),
            "Group Input": ("NodeGroupInput", (-1303.68, -8.26), None, ()),
            "Group Output": ("NodeGroupOutput", (2648.85, -166.85), None, (("CVs Grid", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.1, -67.03), "Frame", (("New", "Group", "Grid"), ("Reference", "Reroute.016", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-673.53, 94.01), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group.006": ("GeometryNodeGroup", (154.51, -204.95), "Frame.002", (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math", "Value"), )),
            "Group.027": ("GeometryNodeGroup", (677.64, -50.28), "Frame", (("Geom To paint", "Join Geometry", "Geometry"), ("Painted Geom", "Reroute.003", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (556.18, -446.94), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.02, -283.95), "Frame.002", (("Value", "Group Input", "Resolution"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (520.31, -54.82), "Frame", (("Geometry", "Group.001", "New"), ("Geometry", "Reroute.012", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2359.15, 2.83), None, (("Geometry", "Group.027", "Output"), ("Geometry", "Switch.002", "Output"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (417.76, -325.71), "Frame.005", (("Strings", "String.002", "String"), ("Strings", "String.003", "String"), ("Strings", "Value to String.001", "String"), )),
            "Join Strings.003": ("GeometryNodeStringJoin", (413.58, -214.4), "Frame.005", (("Strings", "String.003", "String"), ("Strings", "String.004", "String"), ("Strings", "Value to String.003", "String"), )),
            "Math": ("ShaderNodeMath", (419.71, -412.02), "Frame.004", (("Value", "Vector Math.003", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.37, -64.41), "Frame.001", ()),
            "Object Info": ("GeometryNodeObjectInfo", (146.85, -42.48), "Frame.006", (("Object", "Self Object", "Self Object"), )),
            "Points.001": ("GeometryNodePoints", (1002.98, -76.23), "Frame.004", (("Position", "Sample Index.002", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (557.32, -387.93), "Frame.002", ()),
            "Reroute": ("NodeReroute", (531.75, -70.84), "Frame.005", (("Input", "Reroute.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (207.27, -35.21), "Frame.001", (("Input", "Group Input", "CVs Grid"), )),
            "Reroute.003": ("NodeReroute", (461.29, 222.57), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (521.89, -41.06), "Frame.002", (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.005": ("NodeReroute", (52.48, -155.87), "Frame.002", (("Input", "Reroute.014", "Output"), )),
            "Reroute.012": ("NodeReroute", (482.73, 173.86), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.014": ("NodeReroute", (-425.62, 151.55), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.016": ("NodeReroute", (85.03, 151.24), None, (("Input", "Reroute.014", "Output"), )),
            "SP - Evaluate Bezier Patch": ("GeometryNodeGroup", (381.21, -73.13), "Frame.002", (("Control Grid", "Reroute.005", "Output"), ("U Count", "Group.002", "U Count"), ("UV Mesh", "Group.006", "Mesh"), ("V Count", "Group.002", "V Count"), )),
            "SP - Evaluate Bezier Patch.001": ("GeometryNodeGroup", (380.12, -262.25), "Frame.002", (("Control Grid", "Group", "Grid"), ("U Count", "Group", "U Count"), ("UV Mesh", "Group.006", "Mesh"), ("V Count", "Group", "V Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (772.65, -259.56), "Frame.002", (("Geometry", "Switch", "Output"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (767.12, -313.18), "Frame.002", (("Geometry", "Switch.001", "Output"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (812.56, -56.26), "Frame.004", (("Geometry", "Switch.001", "Output"), ("Value", "Position", "Position"), )),
            "Self Object": ("GeometryNodeSelfObject", (30.2, -39.88), "Frame.006", ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (203.5, -50.74), "Frame.001", (("Geometry", "Group Input", "CVs Grid"), ("Selection", "Named Attribute", "Attribute"), )),
            "String to Curves": ("GeometryNodeStringToCurves", (579.24, -273.35), "Frame.004", (("Size", "Math", "Value"), ("String", "Join Strings.002", "String"), )),
            "String.002": ("FunctionNodeInputString", (203.63, -227.92), "Frame.005", ()),
            "String.003": ("FunctionNodeInputString", (196.46, -425.4), "Frame.005", ()),
            "String.004": ("FunctionNodeInputString", (200.89, -36.25), "Frame.005", ()),
            "Switch": ("GeometryNodeSwitch", (567.19, -65.43), "Frame.002", (("Switch", "Reroute.004", "Output"), ("True", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Switch.001": ("GeometryNodeSwitch", (562.11, -222.8), "Frame.002", (("Switch", "Reroute.004", "Output"), ("True", "SP - Evaluate Bezier Patch.001", "3D Mesh"), )),
            "Switch.002": ("GeometryNodeSwitch", (2195.08, -180.76), "Frame.003", (("Switch", "Reroute", "Output"), ("True", "Geometry to Instance", "Instances"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1007.01, -244.48), "Frame.004", (("Geometry", "String to Curves", "Curve Instances"), ("Translation", "Vector Math.004", "Vector"), )),
            "Value to String.001": ("FunctionNodeValueToString", (203.63, -287.42), "Frame.005", (("Value", "Attribute Statistic", "Max"), )),
            "Value to String.003": ("FunctionNodeValueToString", (200.9, -95.75), "Frame.005", (("Value", "Attribute Statistic", "Mean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (940.2, -216.16), "Frame.002", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1104.87, -228.4), "Frame.002", (("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (227.0, -504.47), "Frame.004", (("Vector", "Bounding Box", "Max"), ("Vector#1", "Bounding Box", "Min"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (241.06, -386.46), "Frame.004", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (840.04, -306.91), "Frame.004", (("Vector", "Sample Index.002", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (304.34, -41.23), "Frame.006", (("Vector", "Object Info", "Scale"), ("Vector#1", "Vector Math", "Vector"), )),
            "Warning.001": ("GeometryNodeWarning", (591.85, -196.37), "Frame.005", (("Message", "Join Strings.003", "String"), ("Show", "Reroute", "Output"), )),
            "Warning.003": ("GeometryNodeWarning", (591.29, -302.97), "Frame.005", (("Message", "Join Strings.002", "String"), ("Show", "Reroute", "Output"), )),
        }