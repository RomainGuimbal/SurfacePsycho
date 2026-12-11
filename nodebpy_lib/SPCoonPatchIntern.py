from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPGordonTrick import SPGordonTrick
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPCoonPatchIntern(CustomGeometryGroup):
    _name = "SP - Coon Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        segment_3 = tree.inputs.geometry("Segment 3")
        segment_4 = tree.inputs.geometry("Segment 4")
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("Grid size"):
            domain_size = g.DomainSize(segment_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 = g.DomainSize(segment_3).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_2 = g.DomainSize(segment_2).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_3 = g.DomainSize(segment_4).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute = g.Reroute(input=domain_size.o.point_count.max(domain_size_1.o.point_count)).props(label="U Count", width=19.0)
            reroute_1 = g.Reroute(input=domain_size_2.o.point_count.max(domain_size_3.o.point_count)).props(label="V Count", width=19.0)
        sp_gordon_trick = SPGordonTrick(**{"U Count": reroute, "V Count": reroute_1, "Segment 1": segment_1, "Segment 2": segment_2, "Segment 3": segment_3, "Segment 4": segment_4})
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
        set_position = (
            SPGridMesh(**{"U Count": reroute_3, "V Count": reroute_2})
            >> g.SetPosition(position=sp_gordon_trick)
        )
        (
            SPInterpolateBezierPatchUniform(Geometry=set_position, **{"U Count": reroute_3, "V Count": reroute_2}).props(width=216.14)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.14, -85.2), "Frame.004", (("Geometry", "Group Input", "Segment 1"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (30.96, -124.54), "Frame.004", (("Geometry", "Group Input", "Segment 3"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (39.57, -234.59), "Frame.004", (("Geometry", "Group Input", "Segment 2"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (41.36, -271.03), "Frame.004", (("Geometry", "Group Input", "Segment 4"), )),
            "Frame.004": ("NodeFrame", (-1806.35, 839.68), None, ()),
            "Group": ("GeometryNodeGroup", (-1241.75, 535.5), None, (("Segment 1", "Group Input", "Segment 1"), ("Segment 2", "Group Input", "Segment 2"), ("Segment 3", "Group Input", "Segment 3"), ("Segment 4", "Group Input", "Segment 4"), ("U Count", "Reroute.008", "Output"), ("V Count", "Reroute.009", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2346.74, 454.88), None, ()),
            "Group Output": ("NodeGroupOutput", (-260.92, 683.99), None, (("Geometry", "Group.010", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (-565.55, 785.37), None, (("Geometry", "Set Position.001", "Geometry"), ("U Count", "Reroute.015", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (214.54, -36.24), "Frame.004", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (204.63, -200.14), "Frame.004", (("Value", "Domain Size.003", "Point Count"), ("Value#1", "Domain Size.004", "Point Count"), )),
            "Reroute.008": ("NodeReroute", (396.49, -145.94), "Frame.004", (("Input", "Integer Math.012", "Value"), )),
            "Reroute.009": ("NodeReroute", (400.0, -173.21), "Frame.004", (("Input", "Integer Math.015", "Value"), )),
            "Reroute.014": ("NodeReroute", (-1121.07, 656.16), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.015": ("NodeReroute", (-1119.35, 679.11), None, (("Input", "Reroute.008", "Output"), )),
            "SP - Raise or Lower Degree Bezier Patch.001": ("GeometryNodeGroup", (-1015.1, 642.73), None, (("U Count", "Reroute.015", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (-800.86, 569.37), None, (("Geometry", "SP - Raise or Lower Degree Bezier Patch.001", "Mesh"), ("Position", "Group", "Vector"), )),
        }