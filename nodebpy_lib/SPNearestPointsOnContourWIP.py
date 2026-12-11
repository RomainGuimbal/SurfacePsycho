from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNearestPointsOnWire import SPNearestPointsOnWire


class SPNearestPointsOnContourWIP(CustomGeometryGroup):
    _name = "SP - Nearest Points on Contour WIP"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        prepared_wires = tree.inputs.geometry("Prepared Wires", description="Geometry whose elements are iterated over")
        points = tree.inputs.geometry("Points")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", 0, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        for_each = g.ForEachGeometryElementZone.instance(geometry=prepared_wires)
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        sp_nearest_points_on_wire = SPNearestPointsOnWire(Geometry=g.RealizeInstances(for_each.input.o.element), Points=points, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent}).props(width=200.0)
        reroute = g.Reroute(input=sp_nearest_points_on_wire.o.geometry).props(label="TODO FILTER", width=19.0)
        reroute >> geometry_1.input
        viewer = g.Viewer()
        viewer.items.geometry(sp_nearest_points_on_wire, "Geometry")
        _warning = g.Warning(show=g.DomainSize(geometry=prepared_wires, component="INSTANCES").o.instance_count > 1, message="Multi wires not supported yet")

        geometry_1.output >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (460.67, -1500.33), None, (("A", "Domain Size", "Instance Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (254.45, -1504.99), None, (("Geometry", "Group Input", "Prepared Wires"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (175.81, -1224.84), None, (("Geometry", "Group Input", "Prepared Wires"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (956.76, -1230.19), None, (("Geometry", "Reroute", "Output"), )),
            "Group": ("GeometryNodeGroup", (542.87, -1299.64), None, (("Geometry", "Realize Instances", "Geometry"), ("Iterations", "Group Input", "Iterations"), ("Points", "Group Input", "Points"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group Input": ("NodeGroupInput", (-123.66, -1365.57), None, ()),
            "Group Output": ("NodeGroupOutput", (1241.95, -1329.39), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (360.97, -1235.21), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (873.42, -1332.57), None, (("Input", "Group", "Geometry"), )),
            "Viewer": ("GeometryNodeViewer", (763.82, -1194.41), None, (("Geometry", "Group", "Geometry"), )),
            "Warning": ("GeometryNodeWarning", (650.93, -1534.95), None, (("Show", "Compare", "Result"), )),
        }