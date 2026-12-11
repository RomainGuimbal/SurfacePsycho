from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPInternalNURBSCurveToSegment(CustomGeometryGroup):
    _name = "SP - Internal NURBS Curve to Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        knot_mode = tree.inputs.integer("Knot mode", 0)
        degree = tree.inputs.integer("Degree", 10, description="Number of vertices on the line", min_value=1, max_value=10000, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame():
            domain_size = g.DomainSize(geometry=input, component="CURVE")
            sample_index = g.SampleIndex.spline.boolean(input, g.IsSplineCyclic()).props(hide=True)
            switch = sample_index.o.value.switch.geometry(g.MeshLine(domain_size.o.point_count).props(hide=True), g.MeshCircle(domain_size.o.point_count).props(hide=True))
        reroute = g.Reroute(input=g.Reroute(input=knot_mode).props(width=19.0).o.output).props(width=19.0)
        _index_switch = g.IndexSwitch.boolean(reroute, (False, True, False, True))
        reroute_1 = g.Reroute(input=g.Reroute(input=degree).props(width=19.0).o.output).props(width=19.0)
        store_named_attribute = (switch >> g.SetPosition(position=g.SampleIndex.point.vector(input, g.Position(), g.Index())) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_1)).props(width=140.0)
        reroute_2 = g.Reroute(input=store_named_attribute.o.geometry).props(width=19.0)
        with g.Frame("Degree"):
            named_attribute = g.NamedAttribute.integer("Degree")
            domain_size_1 = g.DomainSize(reroute_2).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index_1 = g.SampleIndex.point.integer(reroute_2, named_attribute.o.attribute).props(hide=True)
            compare = g.Compare.integer.equal(sample_index_1, domain_size_1.o.point_count - 1).props(hide=True)
            boolean_math = (~g.SampleIndex.point.boolean(reroute_2, named_attribute.o.exists).props(hide=True).o.value).props(hide=True)
            boolean_math_1 = boolean_math | compare
        sp_prepare_knot = SPPrepareKnot(**{"Segment CP": reroute_2}, Count=domain_size.o.point_count, Degree=sample_index_1, Clamped=reroute.o.output % 2, Cyclic=sample_index).props(width=275.85)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": g.Reroute(input=reroute_2.o.output).props(width=19.0), "Knot support": sp_prepare_knot, "Unique Knot": sp_prepare_knot.o.unique_knot}, Multiplicity=g.Switch.integer(reroute.o.output // 2, sp_prepare_knot.o.multiplicity, reroute_1)).props(width=221.1)
        (
            boolean_math_1.switch.geometry(sp_store_segment_knot, store_named_attribute)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (585.06, -107.36), "Frame.001", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (411.92, -162.05), "Frame.001", (("Boolean", "Sample Index.004", "Value"), )),
            "Compare": ("FunctionNodeCompare", (411.92, -197.4), "Frame.001", (("A", "Sample Index.002", "Value"), ("B", "Integer Math", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.27, -154.73), "Frame", (("Geometry", "Group Input", "Input"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (30.43, -181.05), "Frame.001", (("Geometry", "Reroute.004", "Output"), )),
            "Frame": ("NodeFrame", (-222.35, 301.76), None, ()),
            "Frame.001": ("NodeFrame", (1075.24, -315.49), None, ()),
            "Group Input": ("NodeGroupInput", (-897.8, 11.42), None, ()),
            "Group Output": ("NodeGroupOutput", (3214.29, -38.98), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (2393.18, 158.02), None, (("Knot support", "Group.005", "Support"), ("Multiplicity", "Switch.002", "Output"), ("Segment CP", "Reroute.002", "Output"), ("Unique Knot", "Group.005", "Unique Knot"), )),
            "Group.005": ("GeometryNodeGroup", (1870.3, 42.85), None, (("Clamped", "Integer Math.001", "Value"), ("Count", "Domain Size", "Point Count"), ("Cyclic", "Sample Index.001", "Value"), ("Degree", "Sample Index.002", "Value"), ("Segment CP", "Reroute.004", "Output"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (1314.41, 423.56), None, (("Index", "Reroute.003", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (-341.82, -289.7), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (223.25, -173.22), "Frame.001", (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (958.41, 210.95), None, (("Value", "Reroute.003", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1091.33, 529.58), None, (("Value", "Reroute.003", "Output"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (45.78, -30.01), "Frame", ()),
            "Mesh Circle": ("GeometryNodeMeshCircle", (293.86, -218.19), "Frame", (("Vertices", "Domain Size", "Point Count"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (293.1, -168.96), "Frame", (("Count", "Domain Size", "Point Count"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (33.67, -36.15), "Frame.001", ()),
            "Position": ("GeometryNodeInputPosition", (-345.5, -231.04), None, ()),
            "Reroute": ("NodeReroute", (-243.85, 334.2), None, (("Input", "Group Input", "Knot mode"), )),
            "Reroute.001": ("NodeReroute", (-380.81, -366.32), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.002": ("NodeReroute", (1842.41, 77.32), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.003": ("NodeReroute", (852.6, 337.83), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (906.82, -196.79), None, (("Input", "Store Named Attribute", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (531.48, -359.69), None, (("Input", "Reroute.001", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-150.44, -85.23), None, (("Geometry", "Group Input", "Input"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (261.1, -71.88), "Frame", (("Geometry", "Group Input", "Input"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (227.14, -64.96), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (227.29, -119.99), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Set Position": ("GeometryNodeSetPosition", (421.62, -112.03), None, (("Geometry", "Switch", "Output"), ("Position", "Sample Index", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (634.36, -209.16), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Reroute.005", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (476.28, -87.9), "Frame", (("False", "Mesh Line.001", "Mesh"), ("Switch", "Sample Index.001", "Value"), ("True", "Mesh Circle", "Mesh"), )),
            "Switch.001": ("GeometryNodeSwitch", (2916.09, -14.09), None, (("False", "Group.002", "Segment CP"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Store Named Attribute", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (2250.82, 308.05), None, (("False", "Group.005", "Multiplicity"), ("Switch", "Integer Math.002", "Value"), ("True", "Reroute.005", "Output"), )),
        }