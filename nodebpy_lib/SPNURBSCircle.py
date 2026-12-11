from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPSetSegmentType import SPSetSegmentType
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPNURBSCircle(CustomGeometryGroup):
    _name = "SP - NURBS Circle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_nurbs_circle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        transform = tree.inputs.matrix("Transform")
        as_beziers = tree.inputs.boolean("As Beziers", False, structure_type="SINGLE", force_non_field=True)
        cvs = tree.outputs.geometry("CVs")

        index_switch = g.IndexSwitch.vector(g.Index(), ((1.0, 0.0, 0.0), (1.0, 2.0, 0.0), (-1.0, 2.0, 0.0), (-1.0, 0.0, 0.0), (-1.0, -2.0, 0.0), (1.0, -2.0, 0.0)))
        index = g.Index()
        boolean_math = g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, 3)
        transform_geometry = (g.MeshCircle(6) >> g.SetPosition(position=index_switch) >> g.TransformGeometry(transform=transform, mode="Matrix")).props(width=140.0)
        with g.Frame("Knot"):
            index_1 = g.Index()
            reroute = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
            sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": reroute, "Knot support": reroute, "Unique Knot": g.IndexSwitch.float(index_1, (0.0, 0.3333333, 0.6666667, 1.0))}, Multiplicity=g.IndexSwitch.integer(index_1, (4, 3, 3, 4))).props(width=175.0)
            with g.Frame("Strange. Necessary for sweep"):
                store_named_attribute = (sp_store_segment_knot >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.Compare.integer.equal(g.Index(), 0))).props(width=140.0)
        with g.Frame():
            store_named_attribute_1 = g.StoreNamedAttribute.point.boolean(transform_geometry, boolean_math, "Endpoints", True).props(width=140.0)
        (
            ((SPSetSegmentType(**{"Segment CP": as_beziers.switch.geometry(store_named_attribute, store_named_attribute_1), "Several segments": True}).props(width=180.0) >> g.StoreNamedAttribute.point.float(name="Weight", value=boolean_math.switch.float(1.0, 3.0))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=3)).props(width=140.0)
            >> cvs
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1272.21, -184.07), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (1091.99, -117.3), None, (("A", "Index.001", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (1084.49, -285.08), None, (("A", "Index.001", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (29.99, -213.15), "Frame", (("A", "Index.002", "Index"), )),
            "Frame": ("NodeFrame", (931.76, -36.04), "Frame.006", ()),
            "Frame.006": ("NodeFrame", (970.41, -489.64), None, ()),
            "Frame.008": ("NodeFrame", (1701.0, -2.12), None, ()),
            "Group Input": ("NodeGroupInput", (463.06, 48.9), None, ()),
            "Group Output": ("NodeGroupOutput", (2965.43, 54.61), None, (("CVs", "Store Named Attribute.003", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (569.5, 616.12), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (763.19, 684.33), None, (("Index", "Index", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (275.86, -112.13), "Frame.006", (("Index", "Index.003", "Index"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (269.37, -328.47), "Frame.006", (("Index", "Index.003", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (895.58, -273.73), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (29.95, -373.55), "Frame", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.11, -176.98), "Frame.006", ()),
            "Mesh Circle": ("GeometryNodeMeshCircle", (776.02, 831.53), None, ()),
            "Reroute": ("GeometryNodeGroup", (2425.01, 75.13), None, (("Segment CP", "Switch.004", "Output"), )),
            "Reroute.003": ("NodeReroute", (595.1, -173.16), "Frame.006", (("Input", "Transform Geometry", "Geometry"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (699.0, -113.54), "Frame.006", (("Knot support", "Reroute.003", "Output"), ("Multiplicity", "Index Switch.002", "Output"), ("Segment CP", "Reroute.003", "Output"), ("Unique Knot", "Index Switch.001", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (955.14, 786.42), None, (("Geometry", "Mesh Circle", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (2635.4, 93.33), None, (("Geometry", "Reroute", "Output"), ("Value", "Switch", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (2798.67, 92.21), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (30.19, -29.92), "Frame.008", (("Geometry", "Transform Geometry", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (38.72, -36.05), "Frame", (("Geometry", "SP - Store Segment Knot", "Segment CP"), ("Value", "Compare.002", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (2455.94, -127.01), None, (("Switch", "Boolean Math", "Boolean"), )),
            "Switch.004": ("GeometryNodeSwitch", (2255.69, 77.7), None, (("False", "Store Named Attribute.005", "Geometry"), ("Switch", "Group Input", "As Beziers"), ("True", "Store Named Attribute.004", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1279.79, 98.73), None, (("Geometry", "Set Position", "Geometry"), ("Transform", "Group Input", "Transform"), )),
        }