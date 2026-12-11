from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSampleWirePerDegree import SPSampleWirePerDegree


class SPSampleContour(CustomGeometryGroup):
    _name = "SP - Sample Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_sample_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wires = tree.inputs.geometry("Wires")
        fallback_resolution = tree.inputs.integer("Fallback Resolution", 32, min_value=3)
        parametrisation_method = tree.inputs.integer("Parametrisation Method", 0, min_value=0, max_value=1)
        sampled_contour = tree.outputs.geometry("Sampled Contour")

        for_each = g.ForEachGeometryElementZone.instance(geometry=wires)
        index_of_first_point = for_each.main_items.integer(name="Index of first point")
        point_count = for_each.main_items.integer(name="Point Count")
        prepared_wires = for_each.generated_items.geometry(name="Prepared Wires")
        mesh = for_each.generated_items.geometry(name="Mesh")
        realize_instances = g.RealizeInstances(for_each.input.o.element)
        domain_size = g.DomainSize(realize_instances).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_prepare_wire = SPPrepareWire(Wire=realize_instances).props(width=259.48)
        sp_sample_wire_per_degree = SPSampleWirePerDegree(Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Fallback Resolution": fallback_resolution}, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed, "Parametrisation Method": parametrisation_method}).props(width=259.48)
        sp_prepare_wire.o.index_of_first_point >> index_of_first_point.input
        domain_size >> point_count.input
        sp_prepare_wire >> prepared_wires.input
        sp_sample_wire_per_degree >> mesh.input

        mesh.output >> sampled_contour

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (5522.45, -570.85), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (4620.91, -580.3), None, (("Geometry", "Group Input", "Wires"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (5880.01, -599.78), None, (("Index of first point", "Group.003", "Index of first point"), ("Mesh", "Group.002", "Meshed Wire"), ("Point Count", "Domain Size", "Point Count"), ("Prepared Wires", "Group.003", "Wire"), )),
            "Group Input": ("NodeGroupInput", (4392.43, -727.7), None, ()),
            "Group Output": ("NodeGroupOutput", (6183.78, -739.05), None, (("Sampled Contour", "For Each Geometry Element Output", "Mesh"), )),
            "Group.002": ("GeometryNodeGroup", (5491.29, -768.28), None, (("Clamped", "Group.003", "Clamped"), ("Closed Wire", "Group.003", "Is Closed"), ("Fallback Resolution", "Group Input", "Fallback Resolution"), ("Parametrisation Method", "Group Input", "Parametrisation Method"), ("Segment Count", "Group.003", "Segment Count"), ("Segment Index", "Group.003", "Segment Index"), ("Wire", "Group.003", "Wire"), )),
            "Group.003": ("GeometryNodeGroup", (5083.68, -699.68), None, (("Wire", "Realize Instances", "Geometry"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (4842.26, -638.02), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
        }