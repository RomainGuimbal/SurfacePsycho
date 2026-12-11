from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertSegmentToNURBS import SPConvertSegmentToNURBS
from nodebpy_lib.SPExtrusionSurfaceInfo import SPExtrusionSurfaceInfo
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPSurfaceOfExtrusionToNURBS(CustomGeometryGroup):
    _name = "SP - Surface of Extrusion to NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        clamped = tree.inputs.boolean("Clamped", True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        named_attribute = g.NamedAttribute.float("Knot")
        named_attribute_1 = g.NamedAttribute.integer("Multiplicity")
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").props(width=114.89).o.attribute)
        sp_extrusion_surface_info = SPExtrusionSurfaceInfo(Input=separate_geometry.o.inverted, Clamped=clamped, Cyclic=cyclic).props(width=200.0)
        sp_convert_segment_to_nurbs = SPConvertSegmentToNURBS(CVs=sp_extrusion_surface_info, **{"Segment Info": sp_extrusion_surface_info.o.segment_info}).props(width=220.0)
        with g.Frame("Handle cyclic"):
            compare = g.Compare.integer.equal(g.Index(), g.DomainSize(sp_convert_segment_to_nurbs).o.edge_count - 1)
            sample_index = g.SampleIndex.spline.boolean(g.MeshToCurve(sp_convert_segment_to_nurbs).props(hide=True), g.IsSplineCyclic()).props(hide=True)
            delete_geometry = g.DeleteGeometry.edge(sp_convert_segment_to_nurbs, sample_index.o.value & compare)
        capture = g.CaptureAttribute.point(geometry=delete_geometry)
        attribute = capture.items.float(named_attribute.o.attribute, "Attribute")
        attribute_001 = capture.items.integer(named_attribute_1.o.attribute, "Attribute.001")
        extrude_mesh = (
            capture.o.geometry
            >> g.ExtrudeMesh.edges(offset=sp_extrusion_surface_info.o.extrusion)
        )
        sample_index_1 = g.SampleIndex.point.boolean(delete_geometry, named_attribute.o.exists).props(label="Sample 0", hide=True)
        sample_index_2 = g.SampleIndex.point.boolean(delete_geometry, named_attribute_1.o.exists).props(label="Sample 0", hide=True)
        boolean_math = (sample_index_1.o.value & sample_index_2).props(hide=True)
        separate_bundle = g.SeparateBundle(sp_extrusion_surface_info.o.segment_info)
        separate_bundle.items.integer("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="")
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
        separate_bundle_1 = g.SeparateBundle(SPSegmentInfo(**{"Segment CP": sp_convert_segment_to_nurbs}).props(width=160.11))
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_1.items.float("Knot", structure_type="FIELD")
        separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame("Store attributes"):
            index = g.Index()
            store_named_attribute = (((g.RemoveNamedAttribute(geometry=extrude_mesh, name="Knot").props(width=170.0) >> g.RemoveNamedAttribute(name="Multiplicity")).props(width=170.0) >> g.StoreNamedAttribute.point.float(name="Knot U", value=attribute.output)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity U", value=attribute_001.output)).props(width=140.0)
            set_shade_smooth = (
                ((boolean_math.switch.geometry(extrude_mesh, store_named_attribute) >> g.StoreNamedAttribute.point.integer(name="Degrees", value=g.IndexSwitch.integer(index, (degree.output, 1)).props(width=125.96))).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="IsPeriodic", value=g.IndexSwitch.boolean(index, (sample_index, False)).props(width=125.96))).props(width=140.0)
                >> g.SetShadeSmooth.face()
            )
        (
            SPPassTrough(Geom=g.JoinGeometry((set_shade_smooth, separate_geometry.o.selection)), All=geometry)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (558.66, -208.07), "Frame", (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1617.66, -618.58), None, (("Boolean", "Sample Index.001", "Value"), ("Boolean#1", "Sample Index.002", "Value"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1426.24, -385.53), None, (("Attribute", "Named Attribute.001", "Attribute"), ("Attribute.001", "Named Attribute.002", "Attribute"), ("Geometry", "Delete Geometry", "Geometry"), )),
            "Compare": ("FunctionNodeCompare", (366.83, -246.23), "Frame", (("A", "Index", "Index"), ("B", "Integer Math", "Value"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (740.28, -35.89), "Frame", (("Geometry", "SP - Convert Segment to NURBS", "CVs"), ("Selection", "Boolean Math", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.2, -293.61), "Frame", (("Geometry", "SP - Convert Segment to NURBS", "CVs"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1762.04, -127.26), None, (("Mesh", "Capture Attribute", "Geometry"), ("Offset", "Group.001", "Extrusion"), )),
            "Frame": ("NodeFrame", (138.18, -224.96), None, ()),
            "Frame.001": ("NodeFrame", (2061.0, -121.2), None, ()),
            "Group Input": ("NodeGroupInput", (-1014.53, -44.31), None, ()),
            "Group Output": ("NodeGroupOutput", (4241.64, 30.25), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (-437.96, -199.55), None, (("Clamped", "Group Input", "Clamped"), ("Cyclic", "Group Input", "Cyclic"), ("Input", "Separate Geometry", "Inverted"), )),
            "Index": ("GeometryNodeInputIndex", (189.34, -247.05), "Frame", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (985.92, -421.51), "Frame.001", (("0", "Separate Bundle.001", "Degree"), ("Index", "Index.001", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (989.74, -609.15), "Frame.001", (("0", "Sample Index", "Value"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (754.87, -504.2), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (190.87, -310.63), "Frame", (("Value", "Domain Size", "Edge Count"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (86.25, -153.16), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3748.37, -29.46), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Set Shade Smooth.001", "Mesh"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (85.16, -119.03), "Frame", (("Mesh", "SP - Convert Segment to NURBS", "CVs"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-769.98, 43.0), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1209.97, -498.5), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (1199.13, -632.98), None, ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (30.08, -218.82), "Frame.001", (("Geometry", "Extrude Mesh", "Mesh"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (222.34, -226.77), "Frame.001", (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "SP - Convert Segment to NURBS": ("GeometryNodeGroup", (-153.17, -331.74), None, (("CVs", "Group.001", "Segment CVs"), ("Segment Info", "Group.001", "Segment Info"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (3940.26, -1.55), None, (("All", "Group Input", "Geometry"), ("Geom", "Join Geometry", "Geometry"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (574.06, -836.75), None, (("Segment CP", "SP - Convert Segment to NURBS", "CVs"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (264.66, -149.5), "Frame", (("Geometry", "Mesh to Curve", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1442.16, -602.34), None, (("Geometry", "Delete Geometry", "Geometry"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1440.31, -648.74), None, (("Geometry", "Delete Geometry", "Geometry"), ("Value", "Named Attribute.002", "Exists"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-125.26, -498.82), None, (("Bundle", "Group.001", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (883.76, -976.85), None, (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-633.86, 176.33), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Shade Smooth.001": ("GeometryNodeSetShadeSmooth", (1444.35, -184.03), "Frame.001", (("Mesh", "Store Named Attribute.001", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1198.18, -191.57), "Frame.001", (("Geometry", "Switch.001", "Output"), ("Value", "Index Switch", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1213.32, -405.91), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Index Switch.001", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (440.05, -214.21), "Frame.001", (("Geometry", "Remove Named Attribute.001", "Geometry"), ("Value", "Capture Attribute", "Attribute"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (599.07, -223.61), "Frame.001", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Capture Attribute", "Attribute.001"), )),
            "Switch.001": ("GeometryNodeSwitch", (760.11, -36.04), "Frame.001", (("False", "Extrude Mesh", "Mesh"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Store Named Attribute.003", "Geometry"), )),
        }