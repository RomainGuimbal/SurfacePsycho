from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDisplaceChainHandles(CustomGeometryGroup):
    _name = "SP - Displace Chain Handles"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_displace_chain_handles", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment = tree.inputs.integer("Segment", 0, min_value=-1000, max_value=1000)
        all_segments = tree.inputs.boolean("All Segments", True)
        offset = tree.inputs.vector("Offset", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        influence = tree.inputs.float("Influence", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry)
        reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        switch = all_segments.switch.integer((segment % ((domain_size.o.point_count - 1.0) / 3.0)).props(hide=True), (g.Index().o.index / 3.0).props(hide=True).floor().props(hide=True))
        reroute_1 = g.Reroute(input=switch * 3.0).props(width=19.0)
        with g.Frame():
            index = g.Index()
            position = g.Position()
            reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            compare = g.Compare.integer.equal(index, ((reroute_3.o.output + 1.0) % reroute_2).props(hide=True))
            compare_1 = g.Compare.integer.equal(index, ((reroute_3.o.output + 2.0) % reroute_2).props(hide=True))
            mix = g.Mix.vector(influence, position, (compare_1.o.result | compare).switch.vector(position, position.o.position + offset), clamp_factor=False)
        (
            g.MeshToCurve(geometry)
            >> g.CurveToMesh()
            >> g.SetPosition(position=mix.o.result_vector)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (868.94, -153.31), "Frame", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (502.2, -30.23), "Frame", (("A", "Index", "Index"), ("B", "Math.006", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (667.72, -38.16), "Frame", (("A", "Index", "Index"), ("B", "Math.007", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-1489.2, 94.53), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-1616.17, -278.19), None, (("Geometry", "Group Input", "Geometry"), )),
            "Frame": ("NodeFrame", (56.27, 398.65), None, ()),
            "Group Input": ("NodeGroupInput", (-1976.21, 11.22), None, ()),
            "Group Output": ("NodeGroupOutput", (1791.03, 99.64), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (304.66, -34.06), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (-1066.6, -178.86), None, ()),
            "Math.001": ("ShaderNodeMath", (121.05, -39.48), "Frame", (("Value", "Reroute.005", "Output"), )),
            "Math.002": ("ShaderNodeMath", (315.5, -181.97), "Frame", (("Value", "Reroute.005", "Output"), )),
            "Math.003": ("ShaderNodeMath", (-505.88, 34.56), None, (("Value", "Switch.002", "Output"), )),
            "Math.006": ("ShaderNodeMath", (318.36, -148.29), "Frame", (("Value", "Math.001", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.007": ("ShaderNodeMath", (500.25, -210.33), "Frame", (("Value", "Math.002", "Value"), ("Value#1", "Reroute.004", "Output"), )),
            "Math.008": ("ShaderNodeMath", (-1273.09, -148.3), None, (("Value", "Math.010", "Value"), )),
            "Math.009": ("ShaderNodeMath", (-1092.2, -46.36), None, (("Value", "Group Input", "Segment"), ("Value#1", "Math.008", "Value"), )),
            "Math.010": ("ShaderNodeMath", (-1430.6, -146.25), None, (("Value", "Domain Size", "Point Count"), )),
            "Math.011": ("ShaderNodeMath", (-901.8, -202.17), None, (("Value", "Index.001", "Index"), )),
            "Math.012": ("ShaderNodeMath", (-740.81, -199.73), None, (("Value", "Math.011", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-1661.73, 77.58), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (1252.87, -408.8), "Frame", (("A#1", "Position.001", "Position"), ("B#1", "Switch", "Output"), ("Factor", "Group Input", "Influence"), )),
            "Position.001": ("GeometryNodeInputPosition", (231.76, -603.52), "Frame", ()),
            "Reroute.001": ("NodeReroute", (-442.32, -310.29), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.004": ("NodeReroute", (98.69, -243.69), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -201.52), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (-294.12, -67.12), None, (("Input", "Math.003", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (1602.87, 95.46), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Position", "Mix", "Result#1"), )),
            "Switch": ("GeometryNodeSwitch", (1073.07, -376.26), "Frame", (("False", "Position.001", "Position"), ("Switch", "Boolean Math", "Boolean"), ("True", "Vector Math.002", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (-726.9, -4.79), None, (("False", "Math.009", "Value"), ("Switch", "Group Input", "All Segments"), ("True", "Math.012", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (838.46, -379.86), "Frame", (("Vector", "Position.001", "Position"), ("Vector#1", "Group Input", "Offset"), )),
        }