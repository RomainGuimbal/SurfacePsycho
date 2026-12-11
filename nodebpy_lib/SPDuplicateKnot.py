from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotInsertionOnExistingKnot import SPKnotInsertionOnExistingKnot
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPDuplicateKnot(CustomGeometryGroup):
    _name = "SP - Duplicate Knot"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_duplicate_knot", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        knot_index = tree.inputs.integer("Knot Index", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        iteration = tree.inputs.integer("Iteration", 2, min_value=1)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True)
        with g.Frame("Degree"):
            named_attribute = g.NamedAttribute.integer("Degree")
            reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index = g.SampleIndex.point.integer(reroute, named_attribute.o.attribute).props(hide=True)
            boolean_math = (~g.SampleIndex.point.boolean(reroute, named_attribute.o.exists).props(hide=True).o.value).props(hide=True)
            boolean_math_1 = boolean_math | g.Compare.integer.equal(sample_index, domain_size_1.o.point_count - 1).props(hide=True)
        with g.Frame():
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": geometry}).props(width=224.0)
            reroute_1 = g.Reroute(input=sp_is_wire_closed.o.is_closed).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.boolean(curve_to_mesh, g.NamedAttribute.boolean("Endpoints").o.attribute).props(hide=True)
            boolean_math_2 = (sample_index_1.o.value | (~sp_is_wire_closed.o.is_closed).props(hide=True)).props(width=100.0, hide=True)
        reroute_2 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        reroute_3 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        sp_prepare_knot = SPPrepareKnot(**{"Segment CP": reroute_2}, Count=domain_size.o.point_count, Degree=reroute_3, Clamped=boolean_math_2, Cyclic=reroute_1).props(width=275.85)
        sp_knot_insertion_on_existing_knot = SPKnotInsertionOnExistingKnot(**{"Control Geom": reroute_2}, Degree=reroute_3, **{"Unique Knot": sp_prepare_knot.o.unique_knot}, Multiplicity=sp_prepare_knot.o.multiplicity, **{"Compact Knot Length": sp_prepare_knot.o.compact_knot_length}, Clamped=g.Reroute(input=boolean_math_2).props(width=19.0), Cyclic=g.Reroute(input=reroute_1.o.output).props(width=19.0), **{"Added Unique Knot Index": knot_index}, Iteration=iteration).props(width=292.12)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": sp_knot_insertion_on_existing_knot.o.control_geom, "Knot support": sp_knot_insertion_on_existing_knot.o.knot_support, "Unique Knot": sp_knot_insertion_on_existing_knot.o.unique_knot}, Multiplicity=sp_knot_insertion_on_existing_knot.o.multiplicity).props(width=220.0)
        store_named_attribute = g.StoreNamedAttribute.point.float(reroute_2, name="Knot", value=sp_prepare_knot.o.unique_knot).props(width=140.0)
        _store_named_attribute_1 = g.StoreNamedAttribute.point.integer(store_named_attribute, name="Multiplicity", value=sp_prepare_knot.o.multiplicity).props(width=140.0)
        (
            g.Reroute(input=boolean_math_1).props(width=19.0).o.output.switch.geometry(sp_store_segment_knot, geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (485.57, -128.18), "Frame.001", (("Boolean", "Sample Index.001", "Value"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (599.25, -136.12), "Frame", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (311.25, -160.62), "Frame.001", (("Boolean", "SP - Is Wire Closed", "Is Closed"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (426.11, -190.8), "Frame", (("Boolean", "Sample Index.002", "Value"), )),
            "Compare": ("FunctionNodeCompare", (426.11, -226.16), "Frame", (("A", "Sample Index", "Value"), ("B", "Integer Math", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-256.39, -707.82), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (44.63, -209.8), "Frame", (("Geometry", "Reroute.004", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (92.4, -559.58), None, (("Geometry", "Group Input", "Geometry"), )),
            "Frame": ("NodeFrame", (47.73, -869.51), None, ()),
            "Frame.001": ("NodeFrame", (34.41, -81.53), None, ()),
            "Group": ("GeometryNodeGroup", (2158.41, -439.29), None, (("Knot support", "Group.010", "Knot Support"), ("Multiplicity", "Group.010", "Multiplicity"), ("Segment CP", "Group.010", "Control Geom"), ("Unique Knot", "Group.010", "Unique Knot"), )),
            "Group Input": ("NodeGroupInput", (-753.77, -553.69), None, ()),
            "Group Output": ("NodeGroupOutput", (2597.99, -533.37), None, (("Geometry", "Switch", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1049.46, -523.93), None, (("Clamped", "Boolean Math", "Boolean"), ("Count", "Domain Size.001", "Point Count"), ("Cyclic", "Reroute.001", "Output"), ("Degree", "Reroute", "Output"), ("Segment CP", "Reroute.005", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (1806.69, -510.04), None, (("Added Unique Knot Index", "Group Input", "Knot Index"), ("Clamped", "Reroute.003", "Output"), ("Compact Knot Length", "Group.005", "Compact Knot Length"), ("Control Geom", "Reroute.005", "Output"), ("Cyclic", "Reroute.006", "Output"), ("Degree", "Reroute", "Output"), ("Iteration", "Group Input", "Iteration"), ("Multiplicity", "Group.005", "Multiplicity"), ("Unique Knot", "Group.005", "Unique Knot"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (237.44, -201.97), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-418.32, -718.32), None, (("Mesh", "Group Input", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (47.86, -64.91), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (107.52, -29.94), "Frame.001", ()),
            "Reroute": ("NodeReroute", (971.58, -875.19), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.001": ("NodeReroute", (615.81, -211.34), "Frame.001", (("Input", "SP - Is Wire Closed", "Is Closed"), )),
            "Reroute.002": ("NodeReroute", (2094.02, -1036.43), None, (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (1140.62, -285.03), None, (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.004": ("NodeReroute", (35.21, -41.06), "Frame", (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.005": ("NodeReroute", (859.51, -446.35), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.006": ("NodeReroute", (1131.61, -298.55), None, (("Input", "Reroute.001", "Output"), )),
            "SP - Is Wire Closed": ("GeometryNodeGroup", (30.03, -177.08), "Frame.001", (("Wire Control Geom", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (241.33, -93.72), "Frame", (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (308.48, -113.35), "Frame.001", (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (241.49, -148.74), "Frame", (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1425.47, -275.43), None, (("Geometry", "Reroute.005", "Output"), ("Value", "Group.005", "Unique Knot"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (1589.12, -274.41), None, (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Group.005", "Multiplicity"), )),
            "Switch": ("GeometryNodeSwitch", (2438.61, -506.99), None, (("False", "Group", "Segment CP"), ("Switch", "Reroute.002", "Output"), ("True", "Group Input", "Geometry"), )),
        }