from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInsetIsh import SPInsetIsh
from nodebpy_lib.SPPassTrough import SPPassTrough


class SPFlatRibbon(CustomGeometryGroup):
    _name = "SP - Flat Ribbon"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_flat_ribbon", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        width = tree.inputs.float("Width", 0.05, subtype="DISTANCE")
        symmetric = tree.inputs.boolean("Symmetric", True)
        even = tree.inputs.boolean("Even", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = (domain_size.o.point_count - 1).props(hide=True)
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True)
        position = g.Position()
        switch = symmetric.switch.float(width, (width / 2.0).props(label="/2", hide=True)).props(hide=True)
        sp_inset_ish = SPInsetIsh(Even=even, _named_links=[("Input", curve_to_mesh), ("Input", switch)]).props(width=262.87)
        sp_inset_ish_1 = SPInsetIsh(Even=even, _named_links=[("Input", curve_to_mesh), ("Input", (0.0 - switch).props(hide=True))]).props(width=262.87)
        reroute = g.Reroute(input=symmetric.switch.geometry(curve_to_mesh, sp_inset_ish_1)).props(width=19.0)
        mesh_line = g.MeshLine.end_points(2, g.SampleIndex.point.vector(reroute, position), g.SampleIndex.point.vector(sp_inset_ish, position))
        mesh_line_1 = g.MeshLine.end_points(2, g.SampleIndex.point.vector(reroute, position, integer_math), g.SampleIndex.point.vector(sp_inset_ish, position, integer_math))
        boolean_math = (g.NamedAttribute.float("Endpoints").o.attribute > 0.6) | g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)
        curve_to_mesh_1 = (
            (g.JoinGeometry((reroute, sp_inset_ish, mesh_line_1, mesh_line)) >> g.StoreNamedAttribute.point.float(name="Endpoints", value=boolean_math)).props(width=140.0)
            >> g.MergeByDistance(distance=0.000001)
            >> g.MeshToCurve()
            >> g.CurveToMesh()
        )
        SPPassTrough(Geom=curve_to_mesh_1, All=geometry).props(width=236.83) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1797.81, -42.36), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (1590.86, 7.67), None, (("A", "Named Attribute", "Attribute"), )),
            "Compare.001": ("FunctionNodeCompare", (1593.43, -158.18), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-409.76, 90.61), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (2640.92, 157.2), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-243.83, -433.43), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1055.22, -3.3), None, ()),
            "Group Output": ("NodeGroupOutput", (3097.83, 135.4), None, (("Geometry", "Group.027", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (-137.19, -183.42), None, (("Even", "Group Input", "Even"), ("Input", "Curve to Mesh", "Mesh"), ("Input#1", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-134.98, -4.88), None, (("Even", "Group Input", "Even"), ("Input", "Curve to Mesh", "Mesh"), ("Input#1", "Math", "Value"), )),
            "Group.027": ("GeometryNodeGroup", (2832.12, 99.37), None, (("All", "Group Input", "Geometry"), ("Geom", "Curve to Mesh.001", "Mesh"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (12.13, -438.67), None, (("Value", "Domain Size", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1422.76, 203.33), None, (("Geometry", "Group.001", "Mesh"), ("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Reroute.001", "Output"), )),
            "Math": ("ShaderNodeMath", (-356.69, -177.74), None, (("Value#1", "Switch.001", "Output"), )),
            "Math.001": ("ShaderNodeMath", (-748.91, -210.72), None, (("Value", "Group Input", "Width"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2304.68, 152.59), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1123.54, 50.9), None, (("Offset", "Sample Index.001", "Value"), ("Start Location", "Sample Index.003", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (1125.93, 550.63), None, (("Offset", "Sample Index", "Value"), ("Start Location", "Sample Index.002", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-405.21, 152.44), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (2473.39, 152.32), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1423.25, -29.98), None, ()),
            "Position": ("GeometryNodeInputPosition", (608.31, 510.7), None, ()),
            "Reroute.001": ("NodeReroute", (466.02, 54.98), None, (("Input", "Switch", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (916.3, 354.36), None, (("Geometry", "Group.001", "Mesh"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (901.34, -223.99), None, (("Geometry", "Group.001", "Mesh"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (914.74, 570.76), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (902.63, -10.44), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2007.36, 142.45), None, (("Geometry", "Join Geometry", "Geometry"), ("Value", "Boolean Math", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (200.42, 136.26), None, (("False", "Curve to Mesh", "Mesh"), ("Switch", "Group Input", "Symmetric"), ("True", "Group.002", "Mesh"), )),
            "Switch.001": ("GeometryNodeSwitch", (-570.47, -205.51), None, (("False", "Group Input", "Width"), ("Switch", "Group Input", "Symmetric"), ("True", "Math.001", "Value"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (1418.13, -218.28), None, ()),
        }