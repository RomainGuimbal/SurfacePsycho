from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder, muted
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPContinuitiesBetweenSegments import SPContinuitiesBetweenSegments
from nodebpy_lib.SPFlipNormalPatchInstance import SPFlipNormalPatchInstance
from nodebpy_lib.SPNURBSCircle import SPNURBSCircle
from nodebpy_lib.SPPointInfoForTubeCompound import SPPointInfoForTubeCompound
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.SPSegmentLengthSimpsonRichardson import SPSegmentLengthSimpsonRichardson
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.SPSweepIntern import SPSweepIntern
from nodebpy_lib.SPTubeCaps import SPTubeCaps


class SPCableCompound(CustomGeometryGroup):
    _name = "SP - Cable Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_tubes_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        diameter = tree.inputs.float("Diameter", 0.005, min_value=0.0, hide_value=True, subtype="DISTANCE")
        samples_per_meter = tree.inputs.integer("Samples per Meter", 16, min_value=2)
        geometry_1 = tree.outputs.geometry("Geometry")

        get_geometry_component = g.GetGeometryComponent(geometry)
        with g.Frame("Point info"):
            reroute = g.Reroute(input=get_geometry_component.o.component).props(width=19.0)
            sp_point_info_for_tube_compound = SPPointInfoForTubeCompound(Component=reroute).props(width=220.0)
            sample_index = g.SampleIndex.point.integer(reroute, g.EdgesOfVertex().o.total, g.Index())
            compare = g.Compare.integer.equal(sample_index, 1)
            _boolean_math = g.BooleanMath.subtract(g.Compare.integer.equal(sample_index, 2), g.NamedAttribute.float("bevel_weight_vert").o.attribute > 0.0)
        sp_continuities_between_segments = SPContinuitiesBetweenSegments(Geometry=get_geometry_component.o.component, Method="Closest").props(width=195.34)
        reroute_1 = g.Reroute(input=sp_continuities_between_segments.o.geometry).props(width=19.0)
        reroute_2 = g.Reroute(input=diameter / 2.0).props(width=19.0)
        with g.Frame("Gizmos"):
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            separate_geometry = g.SeparateGeometry.edge(get_geometry_component.o.component, g.Compare.integer.equal(g.Index(), 0))
            with g.Frame():
                position = g.Position()
                reroute_4 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
                sample_index_1 = g.SampleIndex.point.vector(reroute_4, position)
                sample_index_2 = g.SampleIndex.point.vector(reroute_4, position, 1)
                mix = g.Mix.vector(0.5, sample_index_1, sample_index_2).props(hide=True)
                align_rotation_to_vector = g.AlignRotationToVector(vector=(sample_index_2.o.value - sample_index_1).props(hide=True)).props(hide=True)
            combine_xyz = g.CombineXYZ(g.Compare.float.equal(reroute_3, 0.0, 0.0).o.result.switch.float(reroute_3, 1.0)).props(hide=True)
            rotate_vector = combine_xyz.o.vector.rotate(g.Reroute(input=align_rotation_to_vector.o.rotation).props(width=19.0))
            vector_math = (g.Reroute(input=mix.o.result_vector).props(width=19.0).o.output + rotate_vector).props(hide=True)
            _linear_gizmo = g.LinearGizmo(value=(reroute_3,), position=vector_math, direction=rotate_vector, draw_style="BOX").props(pin_gizmo=True)
        reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        with g.Frame():
            closure_zone = g.ClosureZone()
            closure_zone.inputs.integer("Index")
            segment = closure_zone.inputs.geometry("Segment")
            segment_info = closure_zone.inputs.bundle("Segment Info")
            closure_zone.inputs.integer("Segment Count")
            geometry_2 = closure_zone.outputs.geometry("Geometry")
            sp_segment_length_simpson_richardson = SPSegmentLengthSimpsonRichardson(**{"Interval Count": 3}, Segment=segment.output, **{"Segment Info": segment_info.output}).props(width=200.0)
            sp_nurbs_circle = SPNURBSCircle(Transform=g.CombineTransform(scale=reroute_5).props(hide_inputs=["Translation", "Rotation"]))
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_nurbs_circle, "Fallback Resolution": 0, "On Closed Wire": True}).props(width=200.0)
            sp_sweep_intern = SPSweepIntern(Accurate=True, Samples=g.FloatToInteger(sp_segment_length_simpson_richardson.o.length * samples_per_meter), _named_links=[("Segment", g.Reroute(input=sp_nurbs_circle.o.cvs).props(width=19.0)), ("Segment Info", sp_segment_info), ("Segment", segment.output), ("Segment Info", segment_info.output)]).props(width=200.0)
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(sp_sweep_intern), Menu="Nurbs Surface").props(width=192.55)
            separate_bundle = g.SeparateBundle(segment_info.output)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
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
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            boolean_math_1 = (g.Compare.integer.equal(segment_type.output, 1).props(hide=True).o.result | g.Compare.integer.equal(segment_type.output, 0).props(hide=True)).props(hide=True)
            boolean_math_2 = (boolean_math_1 & (g.Reroute(input=point_count.output).props(width=19.0) > 2).props(hide=True)).props(hide=True)
            switch = boolean_math_2.switch.geometry(true=SPFlipNormalPatchInstance(Geometry=sp_set_patch_instance_type).props(width=229.9))
            switch >> geometry_2.input
        with g.Frame():
            for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(reroute_1, group_id=g.MeshIsland().o.island_index).o.instances)
            geometry_3 = for_each.generated_items.geometry(name="Geometry")
            sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": SPPrepareWire(Wire=g.RealizeInstances(for_each.input.o.element)).props(width=160.0)}, Closure=closure_zone.closure).props(width=160.0)
            sp_segment_iterator >> geometry_3.input
        sp_tube_caps = SPTubeCaps(Radius=reroute_5, Geometry=reroute_1, IsEndCap=compare, Normal=sp_point_info_for_tube_compound.o.vector).props(width=195.34)
        join_geometry = g.JoinGeometry((geometry_3.output, muted(sp_tube_caps)))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector.002": ("FunctionNodeAlignRotationToVector", (658.57, -116.54), "Frame.002", (("Vector", "Vector Math.001", "Vector"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1413.17, -116.61), "Frame.019", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (800.39, -214.93), "Frame.013", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1599.31, -147.47), "Frame.019", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare.005", "Result"), )),
            "Closure Input": ("NodeClosureInput", (37.06, -766.85), "Frame.019", ()),
            "Closure Output": ("NodeClosureOutput", (2271.62, -241.93), "Frame.019", (("Geometry", "Switch.003", "Output"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (30.21, -227.19), "Frame.019", (("Scale", "Reroute.025", "Output"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (121.33, -130.94), "Frame", (("X", "Switch", "Output"), )),
            "Compare": ("FunctionNodeCompare", (216.4, -176.18), "Frame.005", (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (439.95, -369.52), "Frame.013", (("A", "Named Attribute.004", "Attribute"), )),
            "Compare.002": ("FunctionNodeCompare", (1213.17, -97.58), "Frame.019", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.003": ("FunctionNodeCompare", (1213.17, -135.64), "Frame.019", (("A", "Separate Bundle", "Segment Type"), )),
            "Compare.004": ("FunctionNodeCompare", (1587.37, -529.48), "Frame.005", (("A", "Reroute.017", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (1413.17, -176.82), "Frame.019", (("A", "Reroute.064", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (442.02, -35.79), "Frame.013", (("A", "Sample Index.002", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (439.97, -197.5), "Frame.013", (("A", "Sample Index.002", "Value"), )),
            "Edges of Vertex": ("GeometryNodeEdgesOfVertex", (30.26, -91.34), "Frame.013", ()),
            "Float to Integer": ("FunctionNodeFloatToInt", (833.23, -900.35), "Frame.019", (("Float", "Math", "Value"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (410.37, -228.11), "Frame.017", (("Geometry", "Split to Instances.001", "Instances"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1210.37, -50.39), "Frame.017", (("Geometry", "SP - Segment Iterator", "Geometry"), )),
            "Frame": ("NodeFrame", (1530.41, -145.09), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (581.82, -36.04), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (-278.47, 978.39), None, ()),
            "Frame.013": ("NodeFrame", (-146.65, -537.85), None, ()),
            "Frame.017": ("NodeFrame", (2738.65, -206.47), None, ()),
            "Frame.019": ("NodeFrame", (1174.76, -696.18), None, ()),
            "Geometry to Instance.005": ("GeometryNodeGeometryToInstance", (1330.47, -453.62), "Frame.019", (("Geometry", "Group.001", "CP Grid"), )),
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (-723.56, -302.93), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-905.18, -182.64), None, ()),
            "Group Output": ("NodeGroupOutput", (4646.32, -108.7), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1079.34, -517.12), "Frame.019", (("Samples", "Float to Integer", "Integer"), ("Segment", "Reroute.001", "Output"), ("Segment Info", "Group.010", "Segment Info"), ("Segment Info#1", "Closure Input", "Segment Info"), ("Segment#1", "Closure Input", "Segment"), )),
            "Group.002": ("GeometryNodeGroup", (1682.73, -4.54), None, (("Geometry", "Reroute.002", "Output"), ("IsEndCap", "Compare.007", "Result"), ("Normal", "Group.007", "Vector"), ("Radius", "Reroute.025", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (447.7, -872.56), "Frame.019", (("Segment", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Group.005": ("GeometryNodeGroup", (-353.21, -319.53), None, (("Geometry", "Get Geometry Component", "Component"), )),
            "Group.007": ("GeometryNodeGroup", (613.54, -531.84), "Frame.013", (("Component", "Reroute.071", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (201.25, -208.7), "Frame.019", (("Transform", "Combine Transform", "Transform"), )),
            "Group.010": ("GeometryNodeGroup", (373.64, -422.49), "Frame.019", (("Segment CP", "Group.009", "CVs"), )),
            "Index": ("GeometryNodeInputIndex", (30.12, -197.4), "Frame.005", ()),
            "Index.002": ("GeometryNodeInputIndex", (37.6, -280.07), "Frame.013", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4443.04, -121.93), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Geometry", "Group.002", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (705.38, -30.13), "Frame", (("Direction", "Rotate Vector.001", "Vector"), ("Position", "Vector Math.003", "Vector"), ("Value", "Reroute.017", "Output"), )),
            "Math": ("ShaderNodeMath", (670.75, -873.21), "Frame.019", (("Value", "Group.003", "Length"), ("Value#1", "Group Input", "Samples per Meter"), )),
            "Math.001": ("ShaderNodeMath", (-218.24, -40.11), None, (("Value", "Group Input", "Diameter"), )),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (30.37, -342.34), "Frame.017", ()),
            "Mix": ("ShaderNodeMix", (457.7, -240.08), "Frame.002", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), )),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (263.64, -375.02), "Frame.013", ()),
            "Position": ("GeometryNodeInputPosition", (30.15, -261.88), "Frame.002", ()),
            "Realize Instances.003": ("GeometryNodeRealizeInstances", (600.37, -228.11), "Frame.017", (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (114.64, -250.37), "Frame", (("Input", "Align Rotation to Vector.002", "Rotation"), )),
            "Reroute.001": ("NodeReroute", (609.57, -411.76), "Frame.019", (("Input", "Group.009", "CVs"), )),
            "Reroute.002": ("NodeReroute", (1519.92, -405.18), None, (("Input", "Group.005", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (115.61, -54.64), None, (("Input", "Math.001", "Value"), )),
            "Reroute.005": ("NodeReroute", (178.49, -156.83), "Frame.002", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.007": ("NodeReroute", (128.38, -218.49), "Frame", (("Input", "Mix", "Result#1"), )),
            "Reroute.017": ("NodeReroute", (35.21, -103.1), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.025": ("NodeReroute", (1108.8, -169.55), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.064": ("NodeReroute", (1213.17, -179.39), "Frame.019", (("Input", "Separate Bundle", "Point Count"), )),
            "Reroute.071": ("NodeReroute", (114.19, -480.5), "Frame.013", (("Input", "Get Geometry Component", "Component"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (288.97, -154.32), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.003", "Vector"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (1000.37, -50.39), "Frame.017", (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "SP - Segment Iterator.003", "Wire"), )),
            "SP - Segment Iterator.002": ("GeometryNodeGroup", (1540.47, -453.62), "Frame.019", (("Geometry", "Geometry to Instance.005", "Instances"), )),
            "SP - Segment Iterator.003": ("GeometryNodeGroup", (790.37, -50.39), "Frame.017", (("Wire", "Realize Instances.003", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (266.0, -30.17), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (260.2, -243.63), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (213.1, -131.8), "Frame.013", (("Geometry", "Reroute.071", "Output"), ("Index", "Index.002", "Index"), ("Value", "Edges of Vertex", "Total"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1008.41, -30.33), "Frame.019", (("Bundle", "Closure Input", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (402.35, -155.6), "Frame.005", (("Geometry", "Get Geometry Component", "Component"), ("Selection", "Compare", "Result"), )),
            "Split to Instances.001": ("GeometryNodeSplitToInstances", (220.37, -228.11), "Frame.017", (("Geometry", "Reroute.002", "Output"), ("Group ID", "Mesh Island.001", "Island Index"), )),
            "Store Named Attribute.003": ("GeometryNodeGroup", (1755.99, -458.71), "Frame.019", (("Geometry", "SP - Segment Iterator.002", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (1799.75, -517.93), "Frame.005", (("False", "Reroute.017", "Output"), ("Switch", "Compare.004", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (2081.62, -241.93), "Frame.019", (("Switch", "Boolean Math.003", "Boolean"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (459.18, -192.54), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (490.66, -155.37), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.001", "Vector"), )),
        }