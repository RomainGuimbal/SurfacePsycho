from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFilletWire import SPFilletWire
from nodebpy_lib.SPPrepareWire import SPPrepareWire


class SPFilletContourIntern(CustomGeometryGroup):
    _name = "SP - Fillet Contour [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_fillet_contour_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        input_1 = tree.inputs.menu("Input", "Distance (Fast)", optional_label=True)
        fillet = tree.inputs.float("Fillet", 0.0, subtype="FACTOR")
        continuity_level = tree.inputs.integer("Continuity level", 0)
        tension_offset = tree.inputs.float("Tension Offset", 0.0)
        influence = tree.inputs.float("Influence", 0.0, subtype="FACTOR")
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Influence skip"):
            attribute_statistic = g.AttributeStatistic.point.float(input, attribute=influence).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            compare = g.Compare.float.equal(attribute_statistic.o.sum, 0.0, 0.0000001)
        mesh_island = g.MeshIsland()
        points = g.Points(g.SampleIndex.point.integer(input, mesh_island.o.island_count).props(hide=True)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        separate_geometry = g.SeparateGeometry.point(input, g.Compare.integer.equal(mesh_island.o.island_index, for_each.index))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=259.48)
        with g.Frame():
            math_1 = (compare.o.result.switch.float(influence, 1.0) * g.Compare.integer.not_equal(g.VertexNeighbors().o.vertex_count, 1)).props(width=100.0, hide=True)
        sp_fillet_wire = SPFilletWire(Mesh=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Method=input_1, Fillet=fillet, **{"Continuity Level": continuity_level, "Tension Offset": tension_offset}, Influence=math_1).props(width=229.38)
        sp_fillet_wire >> geometry_1.input

        geometry_1.output >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (30.31, -44.83), "Frame.010", (("Attribute", "Group Input", "Influence"), ("Geometry", "Group Input", "Input"), )),
            "Compare": ("FunctionNodeCompare", (188.41, -182.38), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.002": ("FunctionNodeCompare", (-257.23, 417.16), None, (("A", "Mesh Island", "Island Index"), ("B", "For Each Geometry Element Input", "Index"), )),
            "Compare.007": ("FunctionNodeCompare", (192.29, -35.87), "Frame.010", (("A", "Attribute Statistic", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-433.03, 290.98), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (857.74, 291.61), None, (("Geometry", "Group.002", "Output"), )),
            "Frame": ("NodeFrame", (-76.76, -20.65), None, ()),
            "Frame.010": ("NodeFrame", (-509.29, -60.85), None, ()),
            "Group Input": ("NodeGroupInput", (-1129.39, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1131.73, 215.67), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Group.002": ("GeometryNodeGroup", (516.84, 266.12), None, (("Closed Wire", "Group.003", "Is Closed"), ("Continuity Level", "Group Input", "Continuity level"), ("Fillet", "Group Input", "Fillet"), ("Influence", "Math", "Value"), ("Mesh", "Group.003", "Wire"), ("Method", "Group Input", "Input#1"), ("Segment Count", "Group.003", "Segment Count"), ("Segment Index", "Group.003", "Segment Index"), ("Tension Offset", "Group Input", "Tension Offset"), )),
            "Group.003": ("GeometryNodeGroup", (166.06, 371.8), None, (("Wire", "Separate Geometry", "Selection"), )),
            "Math": ("ShaderNodeMath", (363.84, -92.48), "Frame", (("Value", "Switch", "Output"), ("Value#1", "Compare", "Result"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-746.65, 338.56), None, ()),
            "Points": ("GeometryNodePoints", (-596.8, 199.08), None, (("Count", "Sample Index", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-590.89, 252.71), None, (("Geometry", "Group Input", "Input"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-34.67, 261.26), None, (("Geometry", "Group Input", "Input"), ("Selection", "Compare.002", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (188.94, -29.97), "Frame", (("False", "Group Input", "Influence"), ("Switch", "Compare.007", "Result"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.39, -255.91), "Frame", ()),
        }