from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPInterpolateIntersectionSamples(CustomGeometryGroup):
    _name = "SP - Interpolate Intersection Samples"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curves = tree.inputs.geometry("Curves", description="Geometry to store a new attribute with the given name on")
        degree = tree.inputs.integer("Degree", 3)
        method = tree.inputs.integer("Method", 1)
        geometry = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        store_named_attribute = g.StoreNamedAttribute.point.integer(curves, name="Degree", value=degree).props(width=140.0)
        for_each = g.ForEachGeometryElementZone.curve(geometry=store_named_attribute)
        cyclic = for_each.items.boolean(g.IsSplineCyclic(), "Cyclic")
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        curve_to_mesh = g.CurveToMesh(for_each.input.o.element)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh}, Clamped=(~cyclic.output).props(hide=True), **{"On Closed Wire": cyclic.output, "Auto Knot Method": 1}).props(width=180.0)
        sp_interpolate_segment = SPInterpolateSegment(CP=curve_to_mesh, **{"Segment Info": sp_segment_info, "Parametrization Method": method}).props(width=305.84)
        g.GeometryToInstance(sp_interpolate_segment) >> geometry_1.input

        geometry_1.output >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.005": ("FunctionNodeBooleanMath", (-85.68, -267.58), None, (("Boolean", "For Each Geometry Element Input.002", "Cyclic"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (-162.22, 104.43), None, (("Curve", "For Each Geometry Element Input.002", "Element"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (-347.22, 99.95), None, (("Cyclic", "Is Spline Cyclic.001", "Cyclic"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (1068.55, 46.24), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (816.29, 51.48), None, (("Geometry", "Group.018", "Output"), )),
            "Group Input": ("NodeGroupInput", (-830.86, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1288.78, 0.0), None, (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), )),
            "Group.018": ("GeometryNodeGroup", (448.86, 117.92), None, (("CP", "Curve to Mesh.002", "Mesh"), ("Parametrization Method", "Group Input", "Method"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Is Spline Cyclic.001": ("GeometryNodeInputSplineCyclic", (-619.02, 39.99), None, ()),
            "SP - Segment Info": ("GeometryNodeGroup", (151.63, -53.41), None, (("Clamped", "Boolean Math.005", "Boolean"), ("On Closed Wire", "For Each Geometry Element Input.002", "Cyclic"), ("Segment CP", "Curve to Mesh.002", "Mesh"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (-630.86, -82.38), None, (("Geometry", "Group Input", "Curves"), ("Value", "Group Input", "Degree"), )),
        }