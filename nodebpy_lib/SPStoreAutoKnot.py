from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPStoreAutoKnot(CustomGeometryGroup):
    _name = "SP - Store Auto Knot"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_store_auto_knot", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        unclamped_single_segment = tree.inputs.boolean("Unclamped single segment", False, structure_type="SINGLE", force_non_field=True)
        method = tree.inputs.menu("Method", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        menu_switch = g.MenuSwitch.integer(method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3}).props(hide=True)
        _reroute = g.Reroute().props(width=19.0)
        reroute_1 = g.Reroute(input=g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True).o.mesh).props(width=19.0)
        with g.Frame("Degree"):
            named_attribute = g.NamedAttribute.integer("Degree")
            domain_size_1 = g.DomainSize(reroute_1).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index = g.SampleIndex.point.integer(reroute_1, named_attribute.o.attribute).props(hide=True)
            boolean_math = (~g.SampleIndex.point.boolean(reroute_1, named_attribute.o.exists).props(hide=True).o.value).props(hide=True)
            boolean_math_1 = boolean_math | g.Compare.integer.equal(sample_index, domain_size_1.o.point_count - 1).props(hide=True)
        with g.Frame():
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": geometry}).props(width=224.0)
            boolean_math_2 = (~(sp_is_wire_closed.o.is_closed | unclamped_single_segment).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            sample_index_1 = g.SampleIndex.point.boolean(reroute_1, g.NamedAttribute.boolean("Endpoints").o.attribute).props(hide=True)
            boolean_math_3 = (sample_index_1.o.value | boolean_math_2).props(width=100.0, hide=True)
        sp_prepare_knot = SPPrepareKnot(**{"Segment CP": reroute_1}, Count=domain_size.o.point_count, Degree=sample_index, Clamped=boolean_math_3, Cyclic=sp_is_wire_closed, **{"Auto Knot Method": menu_switch.o.output}).props(width=275.85)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": g.Reroute(input=reroute_1.o.output).props(width=19.0), "Knot support": sp_prepare_knot, "Unique Knot": sp_prepare_knot.o.unique_knot}, Multiplicity=sp_prepare_knot.o.multiplicity).props(width=221.1)
        boolean_math_1.switch.geometry(sp_store_segment_knot, geometry) >> geometry_1
        _viewer = g.Viewer()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (587.34, -162.02), "Frame.001", (("Boolean", "Sample Index.001", "Value"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (584.95, -107.37), "Frame", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (411.82, -162.06), "Frame", (("Boolean", "Sample Index.002", "Value"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (328.31, -223.8), "Frame.001", (("Boolean", "SP - Is Wire Closed", "Is Closed"), ("Boolean#1", "Group Input", "Unclamped single segment"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (457.12, -216.28), "Frame.001", (("Boolean", "Boolean Math.004", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (411.81, -197.42), "Frame", (("A", "Sample Index", "Value"), ("B", "Integer Math", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-256.39, -707.82), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.33, -181.06), "Frame", (("Geometry", "Reroute.002", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (92.4, -559.58), None, (("Geometry", "Group Input", "Geometry"), )),
            "Frame": ("NodeFrame", (74.65, -845.44), None, ()),
            "Frame.001": ("NodeFrame", (-55.06, -104.29), None, ()),
            "Group": ("GeometryNodeGroup", (1654.11, -371.93), None, (("Knot support", "Group.005", "Support"), ("Multiplicity", "Group.005", "Multiplicity"), ("Segment CP", "Reroute", "Output"), ("Unique Knot", "Group.005", "Unique Knot"), )),
            "Group Input": ("NodeGroupInput", (-667.93, -548.32), None, ()),
            "Group Output": ("NodeGroupOutput", (2683.69, -540.93), None, (("Geometry", "Switch", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1046.63, -487.1), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("Clamped", "Boolean Math", "Boolean"), ("Count", "Domain Size.001", "Point Count"), ("Cyclic", "SP - Is Wire Closed", "Is Closed"), ("Degree", "Sample Index", "Value"), ("Segment CP", "Reroute.002", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (223.14, -173.23), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-420.18, -829.51), None, (("Menu", "Group Input", "Method"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-418.32, -718.32), None, (("Mesh", "Group Input", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (33.57, -36.17), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (80.17, -30.37), "Frame.001", ()),
            "Reroute": ("NodeReroute", (1018.74, -452.64), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (2357.17, -817.84), None, ()),
            "Reroute.002": ("NodeReroute", (-76.49, -721.65), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "SP - Is Wire Closed": ("GeometryNodeGroup", (29.99, -178.23), "Frame.001", (("Wire Control Geom", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (227.03, -64.98), "Frame", (("Geometry", "Reroute.002", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (281.13, -113.78), "Frame.001", (("Geometry", "Reroute.002", "Output"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (227.19, -120.0), "Frame", (("Geometry", "Reroute.002", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Switch": ("GeometryNodeSwitch", (2404.61, -512.03), None, (("False", "Group", "Segment CP"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Group Input", "Geometry"), )),
            "Viewer": ("GeometryNodeViewer", (1640.29, -622.31), None, ()),
        }