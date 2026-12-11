from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCopySegment import SPCopySegment
from nodebpy_lib.SPPivotAndFlatten import SPPivotAndFlatten
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPConnectFlatPatch(CustomGeometryGroup):
    _name = "SP - Connect Flat Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        auto = tree.inputs.boolean("Auto", False, description="Selects nearest segment")
        target_segment = tree.inputs.integer("Target Segment", 0)
        self_segment = tree.inputs.integer("Self Segment", 0, structure_type="SINGLE", force_non_field=True)
        switch = tree.inputs.boolean("Switch", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _named_attribute = g.NamedAttribute.boolean("Endpoints")
        with g.Frame():
            sp_prepare_wire = SPPrepareWire(Wire=geometry, **{"Auto Close": True}).props(width=200.0, warning_propagation="NONE")
            compare = g.Compare.integer.equal(sp_prepare_wire.o.segment_index, self_segment % sp_prepare_wire.o.segment_count)
            capture = g.CaptureAttribute.point(geometry=sp_prepare_wire)
            result = capture.items.boolean(compare.o.result.edge.evaluate(), "Result")
            result_001 = capture.items.boolean(compare, "Result.001")
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.edge(selection=compare)
            )
        _attribute_statistic = g.AttributeStatistic.point.vector(separate_geometry.o.inverted, attribute=g.Position()).props(hide=True)
        vector = g.Vector((0.0, 0.0, 0.0))
        with g.Frame("Target info"):
            object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
            sp_copy_segment = SPCopySegment(**{"Meshed Geom": object_info.o.geometry}, Auto=auto, **{"Target Segment": target_segment, "Auto Sample Position": vector}).props(width=227.7)
            remove_named_attribute = ((switch.switch.geometry(sp_copy_segment.o.segment_cp, SPSwitchCurveDirection(Geometry=sp_copy_segment.o.segment_cp)) >> g.RemoveNamedAttribute(name="Weight")).props(width=170.0) >> g.RemoveNamedAttribute(name="Degree")).props(width=170.0)
        compare_1 = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
        with g.Frame("Glue ends to target"):
            position = g.Position()
            reroute = g.Reroute(input=remove_named_attribute.o.geometry).props(width=19.0)
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index = g.SampleIndex.point.vector(reroute, position)
            sample_index_1 = g.SampleIndex.point.vector(reroute, position, (domain_size.o.point_count - 1).props(hide=True))
            switch_1 = result_001.output.switch.vector(sample_index, sample_index_1)
        with g.Frame():
            reroute_1 = g.Reroute(input=sp_copy_segment.o.segment_cp).props(width=19.0)
            with g.Frame("Project on plane"):
                sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=g.MeshToCurve(reroute_1).props(hide=True)).props(width=227.7)
                sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": g.Position()}, Normal=sp_mean_plane_of_curve.o.normal, Origin=sp_mean_plane_of_curve.o.offset).props(width=227.7)
            sp_pivot_and_flatten = SPPivotAndFlatten(**{"Line Point 1": sample_index, "Line Point 2": sample_index_1}).props(width=298.75)
            switch_2 = g.Compare.integer.equal(g.DomainSize(reroute_1).o.point_count, 2).o.result.switch.vector(sp_project_point_on_plane, sp_pivot_and_flatten)
        set_position = g.SetPosition(geometry=separate_geometry.o.inverted, position=result.output.switch.vector(switch_2, switch_1)).props(hide=True)
        (
            compare_1.o.result.switch.geometry(g.MergeByDistance(geometry=g.JoinGeometry((set_position, reroute)), distance=0.000001), geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1647.84, 101.09), None, (("Attribute", "Position.002", "Position"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (892.09, -69.61), "Frame.002", (("Geometry", "SP - Prepare Wire", "Wire"), ("Result", "Evaluate on Domain", "Value"), ("Result.001", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (468.67, -207.96), "Frame.002", (("A", "SP - Prepare Wire", "Segment Index"), ("B", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (3816.92, 115.82), None, (("A", "Object Info", "Scale"), )),
            "Compare.002": ("FunctionNodeCompare", (296.72, -425.4), "Frame.004", (("A", "Domain Size.001", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (57.27, -374.46), "Frame", (("Geometry", "Reroute", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (129.74, -426.24), "Frame.004", (("Geometry", "Reroute.003", "Output"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (668.55, -251.43), "Frame.002", (("Value", "Compare", "Result"), )),
            "Frame": ("NodeFrame", (1553.74, -406.65), None, ()),
            "Frame.001": ("NodeFrame", (198.0, -223.91), None, ()),
            "Frame.002": ("NodeFrame", (8.47, 461.65), None, ()),
            "Frame.003": ("NodeFrame", (151.34, -30.18), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (1635.95, 930.21), None, ()),
            "Group": ("GeometryNodeGroup", (529.29, -154.33), "Frame.001", (("Geometry", "SP - Copy Curve or FlatPatch.003", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (-486.25, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (4694.83, -106.37), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (503.43, -418.9), "Frame.004", (("Line Point 1", "Sample Index", "Value"), ("Line Point 2", "Sample Index.001", "Value"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (282.43, -269.44), "Frame.002", (("Value", "Group Input", "Self Segment"), ("Value#1", "SP - Prepare Wire", "Segment Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (239.33, -417.68), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3287.17, 143.85), None, (("Geometry", "Reroute", "Output"), ("Geometry", "Set Position", "Geometry"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (3466.32, 158.7), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (30.26, -257.71), "Frame.003", (("Mesh", "Reroute.003", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (4443.11, 264.93), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.27, -56.44), "Frame.001", (("Object", "Group Input", "Target"), )),
            "Position": ("GeometryNodeInputPosition", (229.71, -231.01), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (120.91, -35.92), "Frame.003", ()),
            "Position.002": ("GeometryNodeInputPosition", (1476.15, 114.24), None, ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (880.52, -55.61), "Frame.001", (("Geometry", "Switch.002", "Output"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (1071.87, -56.39), "Frame.001", (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Reroute": ("NodeReroute", (35.21, -41.06), "Frame", (("Input", "Remove Named Attribute.001", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (35.21, -388.41), "Frame.004", (("Input", "SP - Copy Curve or FlatPatch.003", "Segment CP"), )),
            "SP - Copy Curve or FlatPatch.003": ("GeometryNodeGroup", (281.95, -108.19), "Frame.001", (("Auto", "Group Input", "Auto"), ("Auto Sample Position", "Vector", "Vector"), ("Meshed Geom", "Object Info", "Geometry"), ("Target Segment", "Group Input", "Target Segment"), )),
            "SP - Copy Curve or FlatPatch.004": ("GeometryNodeGroup", (34.69, -104.71), "Frame.003", (("Geometry", "Mesh to Curve", "Curve"), )),
            "SP - Copy Curve or FlatPatch.005": ("GeometryNodeGroup", (346.65, -60.44), "Frame.003", (("Normal", "SP - Copy Curve or FlatPatch.004", "Normal"), ("Origin", "SP - Copy Curve or FlatPatch.004", "Offset"), ("Point postion", "Position.001", "Position"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (30.03, -30.14), "Frame.002", (("Wire", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (418.65, -73.74), "Frame", (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (418.65, -276.55), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1212.69, -92.66), "Frame.002", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (3090.73, 164.43), None, (("Geometry", "Separate Geometry", "Inverted"), ("Position", "Switch.003", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (670.51, -68.19), "Frame", (("False", "Sample Index", "Value"), ("Switch", "Capture Attribute", "Result.001"), ("True", "Sample Index.001", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (3818.44, 66.86), None, (("False", "Merge by Distance.001", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Group Input", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (715.71, -36.22), "Frame.001", (("False", "SP - Copy Curve or FlatPatch.003", "Segment CP"), ("Switch", "Group Input", "Switch"), ("True", "Group", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (2829.49, 153.5), None, (("False", "Switch.004", "Output"), ("Switch", "Capture Attribute", "Result"), ("True", "Switch", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (869.49, -185.31), "Frame.004", (("False", "SP - Copy Curve or FlatPatch.005", "Projected Position"), ("Switch", "Compare.002", "Result"), ("True", "Group.001", "Vector"), )),
            "Vector": ("FunctionNodeInputVector", (207.73, -567.39), None, ()),
        }