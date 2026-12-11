from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPLowerOrderAccurate import SPLowerOrderAccurate
from nodebpy_lib.SPLowerOrderFast import SPLowerOrderFast


class SPLowerDegreeBezierSegmentMinimalIntern(CustomGeometryGroup):
    _name = "SP - Lower Degree Bezier Segment Minimal [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 300, "node_tool_idname": "geometry.sp_lower_degree_bezier_segment_minimal_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        iterations = tree.inputs.integer("Iterations", 0, structure_type="SINGLE", force_non_field=True)
        _wire_segment_count = tree.inputs.integer("Wire Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        fast_accurate = tree.inputs.boolean("Fast / Accurate", False)
        output = tree.outputs.geometry("Output")

        domain_size = g.DomainSize(cp).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute = g.Reroute(input=cp).props(width=19.0)
        sp_lower_order_fast = SPLowerOrderFast(Geometry=reroute, Iterations=iterations, **{"Point Count": domain_size.o.point_count}).props(width=287.36)
        sp_lower_order_accurate = SPLowerOrderAccurate(Geometry=reroute, Iterations=iterations, **{"Point Count": domain_size.o.point_count}).props(width=281.87)
        (
            fast_accurate.switch.geometry(sp_lower_order_fast, sp_lower_order_accurate)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-268.52, -1156.27), None, (("Geometry", "Group Input", "CP"), )),
            "Group Input": ("NodeGroupInput", (-569.2, -824.18), None, ()),
            "Group Output": ("NodeGroupOutput", (875.08, -902.7), None, (("Output", "Switch.003", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (146.37, -966.93), None, (("Geometry", "Reroute.007", "Output"), ("Iterations", "Group Input", "Iterations"), ("Point Count", "Domain Size", "Point Count"), )),
            "Group.005": ("GeometryNodeGroup", (148.21, -1135.28), None, (("Geometry", "Reroute.007", "Output"), ("Iterations", "Group Input", "Iterations"), ("Point Count", "Domain Size", "Point Count"), )),
            "Reroute.007": ("NodeReroute", (13.59, -1081.36), None, (("Input", "Group Input", "CP"), )),
            "Switch.003": ("GeometryNodeSwitch", (552.33, -849.44), None, (("False", "Group.001", "Geometry"), ("Switch", "Group Input", "Fast / Accurate"), ("True", "Group.005", "Geometry"), )),
        }