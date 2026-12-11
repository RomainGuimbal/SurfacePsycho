from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTO7 import PROTO7
from nodebpy_lib.PROTORebuildUnifiedCurveControlGeomWITHOUTENPOINTS import PROTORebuildUnifiedCurveControlGeomWITHOUTENPOINTS
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing


class PROTO6(CustomGeometryGroup):
    _name = "PROTO 6"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.proto_006", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object")
        tolerance = tree.inputs.integer("Tolerance", 0)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_curve_meshing = SPCurveMeshing(Geometry=geometry, Resolution=212, **{"Auto Knot Method": ""}).props(width=203.58)
        with g.Frame():
            proto_rebuild_unified_curve_control_geom_without_enpoints = PROTORebuildUnifiedCurveControlGeomWITHOUTENPOINTS(**{"Target meshed AOP": g.ObjectInfo(object).o.geometry})
            domain_size = g.DomainSize(proto_rebuild_unified_curve_control_geom_without_enpoints).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            curve_to_mesh = ((g.TransformGeometry(geometry=proto_rebuild_unified_curve_control_geom_without_enpoints, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        with g.Frame():
            reroute = g.Reroute(input=geometry).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            curve_to_mesh_1 = ((g.TransformGeometry(geometry=reroute, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        proto_7 = PROTO7(**{"Self Curve": curve_to_mesh_1, "Target Curve": curve_to_mesh, "Tolerance Exponent": tolerance}, _named_links=[("Input", domain_size_1.o.edge_count), ("Input", domain_size.o.edge_count)])
        switch = proto_7.o.achieved_tolerance.switch.float(0.05, 0.01)
        join_geometry = g.JoinGeometry((g.Points(position=proto_7.o.self_curve, radius=switch), g.Points(position=proto_7.o.target_curve, radius=switch)))
        join_geometry_1 = g.JoinGeometry((proto_7.o.no_intersection.switch.geometry(join_geometry), sp_curve_meshing))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (114.1, -177.06), "Frame.010", (("Curve", "Mesh to Curve", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (390.03, -169.25), "Frame.003", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (108.83, -227.26), "Frame.010", (("Geometry", "Reroute.018", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (386.52, -227.94), "Frame.003", (("Geometry", "Group.005", "Geometry"), )),
            "Frame.003": ("NodeFrame", (17.47, -42.95), None, ()),
            "Frame.010": ("NodeFrame", (298.69, 299.05), None, ()),
            "Group": ("GeometryNodeGroup", (735.39, -287.61), None, (("Input", "Domain Size", "Edge Count"), ("Input#1", "Domain Size.001", "Edge Count"), ("Self Curve", "Curve to Mesh", "Mesh"), ("Target Curve", "Curve to Mesh.001", "Mesh"), ("Tolerance Exponent", "Group Input", "Tolerance"), )),
            "Group Input": ("NodeGroupInput", (-413.09, -268.82), None, ()),
            "Group Output": ("NodeGroupOutput", (2553.82, -153.64), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (200.54, -88.09), "Frame.003", (("Target meshed AOP", "Object Info", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (2015.92, -326.68), None, (("Geometry", "Group Input.001", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1543.83, -0.86), None, (("Geometry", "Points.002", "Points"), ("Geometry", "Points.003", "Points"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2352.82, -156.02), None, (("Geometry", "Group.007", "Geometry"), ("Geometry", "Switch.001", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (114.1, -122.86), "Frame.010", (("Mesh", "Transform Geometry.004", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (390.03, -118.61), "Frame.003", (("Mesh", "Transform Geometry.005", "Geometry"), )),
            "Object Info": ("GeometryNodeObjectInfo", (30.11, -87.76), "Frame.003", (("Object", "Group Input", "Object"), )),
            "Points.002": ("GeometryNodePoints", (1335.65, 108.51), None, (("Position", "Group", "Self Curve"), ("Radius", "Switch.002", "Output"), )),
            "Points.003": ("GeometryNodePoints", (1327.35, -49.82), None, (("Position", "Group", "Target Curve"), ("Radius", "Switch.002", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -203.72), "Frame.010", (("Input", "Group Input", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1767.59, -90.98), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Group", "No intersection"), )),
            "Switch.002": ("GeometryNodeSwitch", (1070.89, 66.86), None, (("Switch", "Group", "Achieved Tolerance"), )),
            "Transform Geometry.004": ("GeometryNodeTransform", (114.1, -69.27), "Frame.010", (("Geometry", "Reroute.018", "Output"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (390.03, -69.42), "Frame.003", (("Geometry", "Group.005", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (1833.41, -355.35),
                "parent": None,
                "links": [
                    ("Geometry", "Group.007", "Geometry"),
                ],
            },
        ]