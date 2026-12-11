from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPDetectedSegmentTypesToType import SPDetectedSegmentTypesToType


class SPSegmentType(CustomGeometryGroup):
    _name = "SP - Segment Type"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_segment_type", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        segment_count = tree.inputs.integer("Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True, structure_type="SINGLE", force_non_field=True)
        closed_wire = tree.inputs.boolean("Closed Wire", False, structure_type="SINGLE", force_non_field=True)
        is_rational = tree.inputs.boolean("Is Rational", False, structure_type="SINGLE", force_non_field=True)
        segment_type = tree.outputs.integer("Segment Type")
        degree = tree.outputs.integer("Degree")
        cyclic = tree.outputs.boolean("Cyclic")

        with g.Frame("Is Cycilc"):
            sample_index = g.SampleIndex.spline.boolean(g.MeshToCurve(segment_cp).props(hide=True), g.IsSplineCyclic()).props(hide=True)
            boolean_math = ((segment_count <= 1).props(hide=True) & (closed_wire | sample_index).props(hide=True)).props(width=100.0, hide=True)
        domain_size = g.DomainSize(segment_cp).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        named_attribute = g.NamedAttribute.integer("Type")
        reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        with g.Frame("Degree"):
            named_attribute_1 = g.NamedAttribute.integer("Degree")
            reroute_1 = g.Reroute(input=clamped).props(width=19.0)
            reroute_2 = g.Reroute(input=segment_cp).props(width=19.0)
            boolean_math_1 = (~g.SampleIndex.point.boolean(reroute_2, named_attribute_1.o.exists).props(hide=True).o.value).props(width=100.0, hide=True)
            reroute_3 = g.Reroute(input=boolean_math_1).props(label="Doesn't exist", width=19.0)
            boolean_math_2 = (~(reroute_1.o.output & boolean_math).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            sample_index_1 = g.SampleIndex.point.integer(reroute_2, named_attribute_1.o.attribute).props(hide=True)
            with g.Frame("Clamp Degree"):
                integer_math = g.IntegerMath.subtract(reroute, boolean_math_2).props(hide=True)
                reroute_4 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
                switch = g.Compare.integer.equal(reroute_4, 0).props(hide=True).o.result.switch.integer(reroute_4.o.output.min(integer_math).props(hide=True), integer_math).props(width=141.39, hide=True)
                compare = g.Compare.integer.equal(integer_math, switch).props(width=100.0, hide=True)
        compare_1 = g.Compare.integer.equal(reroute, 2).props(label="=2", width=100.0, hide=True)
        reroute_5 = g.Reroute(input=g.Reroute(input=is_rational).props(width=19.0).o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        with g.Frame("Is Bezier"):
            boolean_math_3 = (reroute_6.o.output & (~boolean_math).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            reroute_7 = g.Reroute(input=boolean_math).props(width=19.0)
            boolean_math_4 = ((reroute_4 < 2).props(label="<2", width=100.0, hide=True) & (~reroute_7.o.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_5 = (boolean_math_3 & (compare.o.result | reroute_3).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_6 = (boolean_math_5 & (~reroute_5.o.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_7 = ((boolean_math_6 | compare_1).props(width=100.0, hide=True) | boolean_math_4).props(width=100.0, hide=True)
            reroute_8 = g.Reroute(input=boolean_math_7).props(label="Is Bezier", width=19.0)
        reroute_9 = g.Reroute(input=segment_cp).props(width=19.0)
        with g.Frame("Circle"):
            with g.Frame("Arc if several segments"):
                reroute_10 = g.Reroute(input=(segment_count > 1).props(width=100.0, hide=True)).props(label="S", width=19.0)
            with g.Frame("Count"):
                reroute_11 = g.Reroute(input=reroute.o.output).props(width=19.0)
                compare_2 = g.Compare.integer.equal(reroute_11, 2).props(label="=2", width=100.0, hide=True)
                compare_3 = g.Compare.integer.equal(reroute_11, 3).props(label="=3", width=100.0, hide=True)
            reroute_12 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.integer(reroute_12, named_attribute.o.attribute, 1)
            with g.Frame("Circle Arc"):
                compare_4 = g.Compare.integer.equal(sample_index_2, 2)
            sample_index_3 = g.SampleIndex.point.integer(reroute_12, named_attribute.o.attribute)
            with g.Frame("Circle"):
                boolean_math_8 = (g.Compare.integer.equal(sample_index_2, 3).o.result | g.Compare.integer.equal(sample_index_3, 3)).props(hide=True)
            with g.Frame("Attr"):
                reroute_13 = g.Reroute(input=compare_4.o.result).props(label="Aa", width=19.0)
                reroute_14 = g.Reroute(input=boolean_math_8).props(label="Ac", width=19.0)
            with g.Frame():
                boolean_math_9 = ((~reroute_13.o.output).props(width=100.0, hide=True) & compare_3).props(width=100.0, hide=True)
                boolean_math_10 = ((boolean_math_9 | compare_2).props(width=100.0, hide=True) & (~reroute_10.o.output).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                reroute_15 = g.Reroute(input=(reroute_14.o.output & boolean_math_10).props(width=100.0, hide=True)).props(label="Is circle", width=19.0)
            with g.Frame():
                boolean_math_11 = (reroute_13.o.output | (reroute_14.o.output & reroute_10).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                reroute_16 = g.Reroute(input=(boolean_math_11 & compare_3).props(width=100.0, hide=True)).props(label="Is arc", width=19.0)
        with g.Frame("Ellipse"):
            boolean_math_12 = (g.Compare.integer.equal(named_attribute.o.attribute, 4).o.result | g.Compare.integer.equal(named_attribute.o.attribute, 5)).props(width=100.0, hide=True)
            reroute_17 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_18 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            boolean_math_13 = (g.SampleIndex.point.boolean(reroute_18, boolean_math_12, 1).o.value | g.SampleIndex.point.boolean(reroute_18, boolean_math_12)).props(hide=True)
            boolean_math_14 = (g.SampleIndex.point.boolean(reroute_18, boolean_math_12, 3).o.value | g.SampleIndex.point.boolean(reroute_18, boolean_math_12, 2)).props(hide=True)
            boolean_math_15 = (boolean_math_14 | boolean_math_13).props(hide=True)
            boolean_math_16 = (boolean_math_15 & g.Compare.integer.equal(reroute_17, 5)).props(hide=True)
            boolean_math_17 = (boolean_math_15 & g.Compare.integer.equal(reroute_17, 3)).props(hide=True)
        g.Reroute(input=reroute_7.o.output).props(width=19.0) >> cyclic
        reroute_19 = g.Reroute(input=(~reroute_8.o.output).props(width=100.0, hide=True)).props(label="Is Nurbs", width=19.0)
        sp_detected_segment_types_to_type = SPDetectedSegmentTypesToType(**{"Is Ellipse": boolean_math_17, "Is Ellipse Arc": boolean_math_16, "Is Circle": reroute_15, "Is Arc": reroute_16, "Is NURBS": reroute_19}).props(width=301.42)
        with g.Frame("Bezier degree"):
            compare_5 = g.Compare.integer.equal(sp_detected_segment_types_to_type, 0)
            switch_1 = compare_5.o.result.switch.integer(g.Reroute(input=switch).props(width=19.0), (reroute.o.output - 1).props(hide=True))
        with g.Frame("Other degree"):
            boolean_math_18 = (compare_5.o.result | g.Compare.integer.equal(sp_detected_segment_types_to_type, 1)).props(hide=True)
            boolean_math_18.switch.integer(true=switch_1) >> degree

        sp_detected_segment_types_to_type >> segment_type

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (181.88, -92.79), "Frame.020", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Reroute.030", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (744.46, -262.98), "Frame.006", (("Boolean", "Sample Index", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (235.36, -110.75), "Frame.003", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (351.23, -106.98), "Frame.020", (("Boolean", "Boolean Math.022", "Boolean"), ("Boolean#1", "Boolean Math.026", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (217.73, -407.21), "Frame.005", (("Boolean", "Compare.014", "Result"), ("Boolean#1", "Compare.020", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (456.91, -34.03), "Frame.014", (("Boolean", "Reroute.039", "Output"), ("Boolean#1", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (30.24, -57.22), "Frame.014", (("Boolean", "Reroute.037", "Output"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (30.05, -60.29), "Frame.018", (("Boolean", "Reroute.039", "Output"), ("Boolean#1", "Reroute.040", "Output"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (153.31, -66.04), "Frame.014", (("Boolean", "Boolean Math.006", "Boolean"), ("Boolean#1", "Compare.012", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (453.14, -70.26), "Frame.014", (("Boolean", "Boolean Math.025", "Boolean"), ("Boolean#1", "Boolean Math.016", "Boolean"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (676.22, -360.3), "Frame.005", (("Boolean", "Sample Index.015", "Value"), ("Boolean#1", "Sample Index.013", "Value"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (672.91, -434.26), "Frame.005", (("Boolean", "Sample Index.012", "Value"), ("Boolean#1", "Sample Index.014", "Value"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (1218.64, -430.24), "Frame.005", (("Boolean", "Boolean Math.019", "Boolean"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.013": ("FunctionNodeBooleanMath", (1220.21, -394.02), "Frame.005", (("Boolean", "Boolean Math.019", "Boolean"), ("Boolean#1", "Compare.009", "Result"), )),
            "Boolean Math.014": ("FunctionNodeBooleanMath", (228.25, -163.56), "Frame.012", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.015", "Result"), )),
            "Boolean Math.015": ("FunctionNodeBooleanMath", (265.79, -44.1), "Frame.018", (("Boolean", "Boolean Math.021", "Boolean"), ("Boolean#1", "Compare.012", "Result"), )),
            "Boolean Math.016": ("FunctionNodeBooleanMath", (303.37, -126.77), "Frame.014", (("Boolean", "Reroute.040", "Output"), )),
            "Boolean Math.017": ("FunctionNodeBooleanMath", (351.23, -39.93), "Frame.020", (("Boolean", "Reroute.009", "Output"), ("Boolean#1", "Boolean Math.031", "Boolean"), )),
            "Boolean Math.018": ("FunctionNodeBooleanMath", (702.4, -572.02), None, (("Boolean", "Reroute.031", "Output"), )),
            "Boolean Math.019": ("FunctionNodeBooleanMath", (674.43, -398.66), "Frame.005", (("Boolean", "Boolean Math.010", "Boolean"), ("Boolean#1", "Boolean Math.011", "Boolean"), )),
            "Boolean Math.020": ("FunctionNodeBooleanMath", (351.23, -174.04), "Frame.020", (("Boolean", "Boolean Math.024", "Boolean"), ("Boolean#1", "Boolean Math.023", "Boolean"), )),
            "Boolean Math.021": ("FunctionNodeBooleanMath", (146.68, -34.02), "Frame.018", (("Boolean", "Reroute.037", "Output"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.022": ("FunctionNodeBooleanMath", (351.23, -73.46), "Frame.020", (("Boolean", "Boolean Math.017", "Boolean"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.023": ("FunctionNodeBooleanMath", (180.31, -180.22), "Frame.020", (("Boolean", "Compare.013", "Result"), ("Boolean#1", "Boolean Math.032", "Boolean"), )),
            "Boolean Math.024": ("FunctionNodeBooleanMath", (351.23, -140.51), "Frame.020", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.025": ("FunctionNodeBooleanMath", (303.16, -84.86), "Frame.014", (("Boolean", "Boolean Math.008", "Boolean"), ("Boolean#1", "Compare.011", "Result"), )),
            "Boolean Math.026": ("FunctionNodeBooleanMath", (181.88, -129.17), "Frame.020", (("Boolean", "Reroute.002", "Output"), )),
            "Boolean Math.027": ("FunctionNodeBooleanMath", (210.9, -74.54), "Frame.006", (("Boolean", "Reroute.006", "Output"), ("Boolean#1", "Boolean Math.029", "Boolean"), )),
            "Boolean Math.028": ("FunctionNodeBooleanMath", (323.78, -76.25), "Frame.006", (("Boolean", "Boolean Math.027", "Boolean"), )),
            "Boolean Math.029": ("FunctionNodeBooleanMath", (540.17, -66.64), "Frame.019", (("Boolean", "Compare.016", "Result"), ("Boolean#1", "Boolean Math.030", "Boolean"), )),
            "Boolean Math.030": ("FunctionNodeBooleanMath", (373.35, -87.46), "Frame.019", (("Boolean", "Group Input", "Closed Wire"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Boolean Math.031": ("FunctionNodeBooleanMath", (181.88, -56.4), "Frame.020", (("Boolean", "Boolean Math.029", "Boolean"), )),
            "Boolean Math.032": ("FunctionNodeBooleanMath", (56.52, -202.97), "Frame.020", (("Boolean", "Reroute.004", "Output"), )),
            "Compare": ("FunctionNodeCompare", (30.23, -98.81), "Frame.003", (("A", "Group", "Segment Type"), )),
            "Compare.001": ("FunctionNodeCompare", (29.95, -35.89), "Frame.015", (("A", "Sample Index.010", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (30.29, -39.8), "Frame.016", (("A", "Group Input", "Segment Count"), )),
            "Compare.003": ("FunctionNodeCompare", (30.2, -36.02), "Frame.002", (("A", "Group", "Segment Type"), )),
            "Compare.004": ("FunctionNodeCompare", (918.95, -655.21), "Frame.005", (("A", "Reroute.024", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (32.04, -35.92), "Frame.012", (("A", "Sample Index.010", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (59.99, -129.06), "Frame.001", (("A", "Reroute.001", "Output"), )),
            "Compare.008": ("FunctionNodeCompare", (405.12, -43.72), "Frame.001", (("A", "Integer Math.002", "Value"), ("B", "Switch.003", "Output"), )),
            "Compare.009": ("FunctionNodeCompare", (920.81, -498.48), "Frame.005", (("A", "Reroute.024", "Output"), )),
            "Compare.010": ("FunctionNodeCompare", (113.96, -387.14), None, (("A", "Reroute", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (54.75, -40.01), "Frame.013", (("A", "Reroute.041", "Output"), )),
            "Compare.012": ("FunctionNodeCompare", (54.78, -80.88), "Frame.013", (("A", "Reroute.041", "Output"), )),
            "Compare.013": ("FunctionNodeCompare", (55.82, -164.63), "Frame.020", (("A", "Reroute.001", "Output"), )),
            "Compare.014": ("FunctionNodeCompare", (31.87, -306.28), "Frame.005", (("A", "Named Attribute.007", "Attribute"), )),
            "Compare.015": ("FunctionNodeCompare", (30.43, -191.89), "Frame.012", (("A", "Sample Index.011", "Value"), )),
            "Compare.016": ("FunctionNodeCompare", (374.9, -40.26), "Frame.019", (("A", "Group Input", "Segment Count"), )),
            "Compare.020": ("FunctionNodeCompare", (29.93, -465.02), "Frame.005", (("A", "Named Attribute.007", "Attribute"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-693.24, -349.29), None, (("Geometry", "Group Input", "Segment CP"), )),
            "Frame": ("NodeFrame", (-855.82, 347.89), None, ()),
            "Frame.001": ("NodeFrame", (495.59, -49.22), "Frame.006", ()),
            "Frame.002": ("NodeFrame", (1530.53, -143.96), None, ()),
            "Frame.003": ("NodeFrame", (1533.18, -486.49), None, ()),
            "Frame.005": ("NodeFrame", (-872.47, 1280.68), None, ()),
            "Frame.006": ("NodeFrame", (-991.06, -386.13), None, ()),
            "Frame.012": ("NodeFrame", (236.94, -262.62), "Frame", ()),
            "Frame.013": ("NodeFrame", (680.59, -410.54), "Frame", ()),
            "Frame.014": ("NodeFrame", (1010.94, -396.81), "Frame", ()),
            "Frame.015": ("NodeFrame", (244.88, -36.04), "Frame", ()),
            "Frame.016": ("NodeFrame", (679.53, -557.19), "Frame", ()),
            "Frame.017": ("NodeFrame", (750.65, -161.21), "Frame", ()),
            "Frame.018": ("NodeFrame", (1088.76, -133.16), "Frame", ()),
            "Frame.019": ("NodeFrame", (-1914.35, -519.0), None, ()),
            "Frame.020": ("NodeFrame", (95.49, -524.29), None, ()),
            "Group": ("GeometryNodeGroup", (1087.46, 100.12), None, (("Is Arc", "Reroute.025", "Output"), ("Is Circle", "Reroute.019", "Output"), ("Is Ellipse", "Boolean Math.013", "Boolean"), ("Is Ellipse Arc", "Boolean Math.012", "Boolean"), ("Is NURBS", "Reroute.032", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2313.22, -301.33), None, ()),
            "Group Output": ("NodeGroupOutput", (2272.25, -275.36), None, (("Cyclic", "Reroute.005", "Output"), ("Degree", "Switch", "Output"), ("Segment Type", "Group", "Segment Type"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (32.26, -209.13), "Frame.002", (("Value", "Reroute", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (67.06, -39.83), "Frame.001", (("Value", "Reroute", "Output"), ("Value#1", "Boolean Math.028", "Boolean"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (68.63, -78.33), "Frame.001", (("Value", "Reroute.001", "Output"), ("Value#1", "Integer Math.002", "Value"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (30.21, -113.2), "Frame.019", ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (30.18, -79.07), "Frame.019", (("Mesh", "Group Input", "Segment CP"), )),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (30.06, -136.6), "Frame.006", ()),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (-1513.87, 533.14), None, ()),
            "Reroute": ("NodeReroute", (-509.43, -356.78), None, (("Input", "Domain Size.002", "Point Count"), )),
            "Reroute.001": ("NodeReroute", (35.21, -102.42), "Frame.001", (("Input", "Sample Index.003", "Value"), )),
            "Reroute.002": ("NodeReroute", (73.27, -745.87), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.003": ("NodeReroute", (-1929.06, -745.15), None, (("Input", "Group Input", "Is Rational"), )),
            "Reroute.004": ("NodeReroute", (35.21, -256.06), "Frame.020", (("Input", "Boolean Math.029", "Boolean"), )),
            "Reroute.005": ("NodeReroute", (634.54, -783.2), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (174.68, -41.06), "Frame.006", (("Input", "Group Input", "Clamped"), )),
            "Reroute.007": ("NodeReroute", (105.33, -253.73), "Frame.002", (("Input", "Switch.003", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -181.33), "Frame", (("Input", "Reroute.059", "Output"), )),
            "Reroute.009": ("NodeReroute", (323.36, -436.7), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.013": ("NodeReroute", (223.39, -144.32), "Frame.006", (("Input", "Group Input", "Segment CP"), )),
            "Reroute.019": ("NodeReroute", (596.3, -41.84), "Frame.014", (("Input", "Boolean Math.005", "Boolean"), )),
            "Reroute.024": ("NodeReroute", (870.75, -692.41), "Frame.005", (("Input", "Reroute", "Output"), )),
            "Reroute.025": ("NodeReroute", (410.58, -54.89), "Frame.018", (("Input", "Boolean Math.015", "Boolean"), )),
            "Reroute.027": ("NodeReroute", (321.24, -375.57), "Frame.005", (("Input", "Reroute.059", "Output"), )),
            "Reroute.030": ("NodeReroute", (886.52, -273.34), "Frame.006", (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.031": ("NodeReroute", (534.69, -60.26), "Frame.020", (("Input", "Boolean Math.020", "Boolean"), )),
            "Reroute.032": ("NodeReroute", (858.02, -583.11), None, (("Input", "Boolean Math.018", "Boolean"), )),
            "Reroute.037": ("NodeReroute", (40.5, -41.06), "Frame.017", (("Input", "Compare.001", "Result"), )),
            "Reroute.039": ("NodeReroute", (35.21, -170.27), "Frame.017", (("Input", "Boolean Math.014", "Boolean"), )),
            "Reroute.040": ("NodeReroute", (163.98, -48.86), "Frame.016", (("Input", "Compare.002", "Result"), )),
            "Reroute.041": ("NodeReroute", (35.21, -68.43), "Frame.013", (("Input", "Reroute", "Output"), )),
            "Reroute.059": ("NodeReroute", (-1183.19, 414.81), None, (("Input", "Group Input", "Segment CP"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (301.37, -204.2), "Frame.006", (("Geometry", "Reroute.013", "Output"), ("Value", "Named Attribute.005", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (207.99, -89.58), "Frame.019", (("Geometry", "Mesh to Curve", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (305.53, -144.13), "Frame.006", (("Geometry", "Reroute.013", "Output"), ("Value", "Named Attribute.005", "Attribute"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (68.28, -106.36), "Frame", (("Geometry", "Reroute.008", "Output"), ("Value", "Named Attribute.007", "Attribute"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (68.4, -317.46), "Frame", (("Geometry", "Reroute.008", "Output"), ("Value", "Named Attribute.007", "Attribute"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (438.45, -438.62), "Frame.005", (("Geometry", "Reroute.027", "Output"), ("Value", "Boolean Math.004", "Boolean"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (438.45, -237.34), "Frame.005", (("Geometry", "Reroute.027", "Output"), ("Value", "Boolean Math.004", "Boolean"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (438.45, -639.9), "Frame.005", (("Geometry", "Reroute.027", "Output"), ("Value", "Boolean Math.004", "Boolean"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (438.45, -36.05), "Frame.005", (("Geometry", "Reroute.027", "Output"), ("Value", "Boolean Math.004", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (399.81, -35.88), "Frame.003", (("Switch", "Boolean Math.002", "Boolean"), ("True", "Switch.014", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (251.77, -77.31), "Frame.001", (("False", "Integer Math.003", "Value"), ("Switch", "Compare.007", "Result"), ("True", "Integer Math.002", "Value"), )),
            "Switch.014": ("GeometryNodeSwitch", (208.61, -53.2), "Frame.002", (("False", "Reroute.007", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Integer Math.001", "Value"), )),
        }