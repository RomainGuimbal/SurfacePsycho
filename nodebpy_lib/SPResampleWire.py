from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDSampleSegment import OLDSampleSegment


class SPResampleWire(CustomGeometryGroup):
    _name = "SP - Resample Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_resample_wire", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 1, min_value=0)
        clamped = tree.inputs.boolean("Clamped", True)
        periodic = tree.inputs.boolean("Periodic", False)
        resolution = tree.inputs.integer("Resolution", 0)
        skip_straight = tree.inputs.boolean("Skip straight", True)
        meshed_wire = tree.outputs.geometry("Meshed Wire")

        for_each = g.ForEachGeometryElementZone(geometry=g.Points(segment_count).props(hide=True))
        mesh = for_each.generated_items.geometry(name="Mesh")
        separate_geometry = (
            control_geom
            >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(for_each.index, segment_index).props(hide=True))
        )
        with g.Frame():
            curve_to_mesh = ((separate_geometry >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        old_sample_segment = OLDSampleSegment(CP=curve_to_mesh, **{"Segment Count": segment_count}, Clamped=clamped, Periodic=periodic, Resolution=resolution, **{"Skip Straight": skip_straight}).props(width=218.31)
        old_sample_segment >> mesh.input

        mesh.output >> meshed_wire

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.007": ("FunctionNodeCompare", (1198.65, -145.46), None, (("A", "For Each Geometry Element Input.004", "Index"), ("B", "Group Input", "Segment Index"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (31.14, -74.27), "Frame", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "For Each Geometry Element Input.004": ("GeometryNodeForeachGeometryElementInput", (1005.73, 3.91), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output.004": ("GeometryNodeForeachGeometryElementOutput", (2272.93, -167.68), None, (("Mesh", "Group.006", "Output"), )),
            "Frame": ("NodeFrame", (1592.47, -44.68), None, ()),
            "Group Input": ("NodeGroupInput", (586.89, -239.41), None, ()),
            "Group Output": ("NodeGroupOutput", (2459.76, -177.39), None, (("Meshed Wire", "For Each Geometry Element Output.004", "Mesh"), )),
            "Group.006": ("GeometryNodeGroup", (1880.22, -236.27), None, (("CP", "Curve to Mesh.002", "Mesh"), ("Clamped", "Group Input", "Clamped"), ("Periodic", "Group Input", "Periodic"), ("Resolution", "Group Input", "Resolution"), ("Segment Count", "Group Input", "Segment Count"), ("Skip Straight", "Group Input", "Skip straight"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (30.33, -34.14), "Frame", (("Mesh", "Separate Geometry.003", "Selection"), )),
            "Points.003": ("GeometryNodePoints", (820.05, -89.62), None, (("Count", "Group Input", "Segment Count"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (1420.02, -110.86), None, (("Geometry", "Group Input", "Control Geom"), ("Selection", "Compare.007", "Result"), )),
        }