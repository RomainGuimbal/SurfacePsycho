from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.SPCropWireIntern import SPCropWireIntern
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern
from nodebpy_lib.SPPrepareWire import SPPrepareWire


class SPExtendNURBSSegment(CustomGeometryGroup):
    _name = "SP - Extend NURBS Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        nurbs_segment = tree.inputs.geometry("NURBS Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        end_1 = tree.inputs.float("End 1", 0.0, min_value=0.0, max_value=10.0, subtype="FACTOR")
        end_2 = tree.inputs.float("End 2", 0.0, min_value=0.0, max_value=10.0, subtype="FACTOR")
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Skip"):
            with g.Frame():
                boolean_math = g.Compare.float.equal(end_1, 0.0, 0.0).o.result & g.Compare.float.equal(end_2, 0.0, 0.0)
            separate_bundle = g.SeparateBundle(segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            boolean_math_1 = (cyclic.output | boolean_math).props(hide=True)
        _reroute = g.Reroute().props(label="Knot removal to add here", width=19.0)
        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": nurbs_segment, "Segment Info": segment_info}).props(width=368.36)
        compare = g.Compare.integer.equal(sp_nurbs_segment_to_bezier_segments_intern.o.segment_index, 0)
        domain_size = g.DomainSize(sp_nurbs_segment_to_bezier_segments_intern.o.nurbs_form).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        evaluate_on_domain = compare.o.result.edge.evaluate()
        compare_1 = g.Compare.integer.equal(sp_nurbs_segment_to_bezier_segments_intern.o.segment_index, sp_nurbs_segment_to_bezier_segments_intern.o.segment_count - 1)
        separate_geometry = g.SeparateGeometry.edge(sp_nurbs_segment_to_bezier_segments_intern.o.nurbs_form, compare)
        sample_index = (
            SPCropOrExtendCurve(Geometry=separate_geometry.o.selection, **{"End 1": g.Reroute(input=end_1 + 1.0).props(width=19.0)})
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
        )
        separate_geometry_1 = g.SeparateGeometry.edge(sp_nurbs_segment_to_bezier_segments_intern.o.nurbs_form, compare_1)
        domain_size_1 = g.DomainSize(separate_geometry_1.o.selection).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = (domain_size.o.point_count - 1).props(hide=True) - (domain_size_1.o.point_count - 1).props(hide=True)
        separate_components = g.SeparateComponents(separate_geometry_1.o.selection).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume", "Instances"])
        sp_prepare_wire = SPPrepareWire(Wire=separate_components.o.mesh).props(width=200.0)
        sample_index_1 = (
            SPCropWireIntern(Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Is Closed": sp_prepare_wire.o.is_closed, "End 2": g.Reroute(input=end_2 + 1.0).props(width=19.0)}).props(width=200.19)
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index().o.index - integer_math)
        )
        set_position = g.SetPosition(geometry=sp_nurbs_segment_to_bezier_segments_intern.o.nurbs_form, selection=(evaluate_on_domain | compare_1.o.result.edge.evaluate()).props(hide=True), position=evaluate_on_domain.switch.vector(sample_index_1, sample_index))
        boolean_math_1.switch.geometry(set_position, nurbs_segment) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-222.38, -341.93), None, (("Boolean", "Evaluate on Domain.001", "Value"), ("Boolean#1", "Evaluate on Domain", "Value"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (257.57, -112.54), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (706.35, -171.15), "Frame", (("Boolean", "Separate Bundle.001", "Cyclic"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (-840.59, -75.74), None, (("A", "SP - Segment Info.001", "Segment Index"), )),
            "Compare.001": ("FunctionNodeCompare", (-856.79, -520.37), None, (("A", "SP - Segment Info.001", "Segment Index"), ("B", "Integer Math", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (35.73, -30.07), "Frame.001", (("A", "Group Input", "End 1"), )),
            "Compare.003": ("FunctionNodeCompare", (30.37, -211.26), "Frame.001", (("A", "Group Input", "End 2"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-386.05, -965.99), None, (("Geometry", "SP - Segment Info.001", "NURBS Form"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-392.1, -1038.38), None, (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (-397.93, -324.26), None, (("Value", "Compare.001", "Result"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (-394.81, -213.4), None, (("Value", "Compare", "Result"), )),
            "Frame": ("NodeFrame", (-1537.94, 888.39), None, ()),
            "Frame.001": ("NodeFrame", (30.18, -144.04), "Frame", ()),
            "Group": ("GeometryNodeGroup", (5.41, 12.85), None, (("End 1", "Reroute.001", "Output"), ("Geometry", "Separate Geometry", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-1865.41, -114.09), None, ()),
            "Group Output": ("NodeGroupOutput", (1894.8, 18.37), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (172.93, -526.2), None, (("End 2", "Reroute.002", "Output"), ("Is Closed", "SP - Prepare Wire", "Is Closed"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment Index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "Index": ("GeometryNodeInputIndex", (1.75, -217.14), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (0.9, -897.31), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1040.16, -551.71), None, (("Value", "SP - Segment Info.001", "Segment Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (178.7, -881.98), None, (("Value", "Index.001", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-30.91, -977.36), None, (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-201.06, -984.46), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-209.93, -1049.74), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Math.001": ("ShaderNodeMath", (-1536.53, -347.89), None, (("Value", "Group Input", "End 2"), )),
            "Math.002": ("ShaderNodeMath", (-1532.91, -166.31), None, (("Value", "Group Input", "End 1"), )),
            "Position": ("GeometryNodeInputPosition", (7.3, -143.9), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (187.37, -801.74), None, ()),
            "Reroute": ("NodeReroute", (1700.1, -138.25), None, ()),
            "Reroute.001": ("NodeReroute", (-147.74, -271.25), None, (("Input", "Math.002", "Value"), )),
            "Reroute.002": ("NodeReroute", (-221.04, -464.16), None, (("Input", "Math.001", "Value"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-87.22, -499.69), None, (("Wire", "Separate Components", "Mesh"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (-1569.87, 110.19), None, (("NURBS Segment", "Group Input", "NURBS Segment"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (274.2, 27.66), None, (("Geometry", "Group", "Geometry"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (477.67, -606.61), None, (("Geometry", "Group.011", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position.001", "Position"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (46.22, -36.21), "Frame", (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-411.88, -525.83), None, (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-238.03, 4.14), None, (("Geometry", "SP - Segment Info.001", "NURBS Form"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-634.45, -483.63), None, (("Geometry", "SP - Segment Info.001", "NURBS Form"), ("Selection", "Compare.001", "Result"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1380.48, 75.98), None, (("Geometry", "SP - Segment Info.001", "NURBS Form"), ("Position", "Switch", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (871.79, -89.32), None, (("False", "Sample Index.001", "Value"), ("Switch", "Evaluate on Domain.001", "Value"), ("True", "Sample Index", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (1617.04, 143.02), None, (("False", "Set Position.001", "Geometry"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Group Input", "NURBS Segment"), )),
        }