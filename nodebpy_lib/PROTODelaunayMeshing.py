from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTODelaunayMeshing(CustomGeometryGroup):
    _name = "PROTO Delaunay meshing"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_delaunay_meshing_001", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance_min = tree.inputs.float("Distance Min", 0.13, min_value=0.0, subtype="DISTANCE")
        density_max = tree.inputs.float("Density Max", 2000.0, min_value=0.0)
        mesh = tree.outputs.geometry("Mesh")

        realize_instances = (
            (g.FillCurve(geometry) >> g.DistributePointsOnFaces(distance_min=distance_min, density_max=density_max, distribute_method="POISSON")).props(width=170.0)
            >> g.InstanceOnPoints(instance=g.ResampleCurve(curve=g.CurveLine().props(hide=True), count=1, keep_last_segment=False))
            >> g.RealizeInstances(realize_to_point_domain=True)
        )
        g.JoinGeometry((geometry, realize_instances)) >> g.FillCurve() >> mesh

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (-364.34, -297.08), None, ()),
            "Distribute Points on Faces": ("GeometryNodeDistributePointsOnFaces", (-209.51, -13.44), None, (("Density Max", "Group Input", "Density Max"), ("Distance Min", "Group Input", "Distance Min"), ("Mesh", "Fill Curve.001", "Mesh"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (685.93, 6.61), None, (("Curve", "Join Geometry", "Geometry"), )),
            "Fill Curve.001": ("GeometryNodeFillCurve", (-420.76, -91.54), None, (("Curve", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-669.93, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (847.59, -6.54), None, (("Mesh", "Fill Curve", "Mesh"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (118.78, -116.9), None, (("Instance", "Resample Curve", "Curve"), ("Points", "Distribute Points on Faces", "Points"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (509.28, -19.74), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (310.17, -98.11), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Resample Curve": ("GeometryNodeResampleCurve", (-199.31, -278.92), None, (("Curve", "Curve Line", "Curve"), )),
        }