from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSelectGridSide import SPSelectGridSide
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPFlattenPatchSide(CustomGeometryGroup):
    _name = "SP - Flatten Patch Side"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_flatten_patch_side", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        index = tree.inputs.integer("Index", 0, min_value=0, max_value=4)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": geometry}).props(width=161.02)
        sp_select_grid_side = SPSelectGridSide(Side=index, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=220.32)
        reroute = g.Reroute(input=geometry).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, sp_select_grid_side)
        sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=g.MeshToCurve(separate_geometry.o.selection))
        with g.Frame():
            position = g.Position()
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(separate_geometry.o.selection).props(mute=True)).props(mute=True)
            domain_size = g.DomainSize(curve_to_mesh).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            reroute_1 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_1, position)
            vector_math = g.SampleIndex.point.vector(reroute_1, position, domain_size.o.edge_count).o.value - sample_index
            vector_math_1 = vector_math.normalize()
            vector_math_2 = sp_mean_plane_of_curve.o.normal.cross(vector_math_1).cross(vector_math_1).props(label="Normal")
            sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": g.Position()}, Normal=vector_math_2 * -1.0, Origin=sample_index)
        set_position = g.SetPosition(geometry=reroute, selection=sp_select_grid_side, position=g.SampleIndex.point.vector(reroute, sp_project_point_on_plane, g.Index()))

        set_position >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (196.07, -96.93), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (215.14, -362.55), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Frame": ("NodeFrame", (647.47, -176.29), None, ()),
            "Group Input": ("NodeGroupInput", (-461.42, -35.87), None, ()),
            "Group Output": ("NodeGroupOutput", (3223.36, -194.89), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (602.07, -67.18), None, (("Geometry", "Mesh to Curve.001", "Curve"), )),
            "Group.003": ("GeometryNodeGroup", (1594.46, -62.09), "Frame", (("Normal", "Vector Math.009", "Vector"), ("Origin", "Sample Index.001", "Value"), ("Point postion", "Position.002", "Position"), )),
            "Group.004": ("GeometryNodeGroup", (-55.29, -330.75), None, (("Side", "Group Input", "Index"), ("U Count", "Group.005", "U Count"), ("V Count", "Group.005", "V Count"), )),
            "Group.005": ("GeometryNodeGroup", (-263.55, -384.49), None, (("Mesh Grid", "Group Input", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (2460.48, -287.35), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (29.98, -91.11), "Frame", (("Mesh", "Separate Geometry", "Selection"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (429.83, -75.19), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Position.001": ("GeometryNodeInputPosition", (222.42, -274.98), "Frame", ()),
            "Position.002": ("GeometryNodeInputPosition", (1387.09, -30.1), "Frame", ()),
            "Reroute": ("NodeReroute", (376.05, -210.0), "Frame", (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (2497.83, -40.03), None, (("Input", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2644.96, -85.8), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Index", "Index"), ("Value", "Group.003", "Projected Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (439.92, -109.39), "Frame", (("Geometry", "Reroute", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (437.87, -315.04), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Domain Size", "Edge Count"), ("Value", "Position.001", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (203.65, -186.63), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Group.004", "Selection"), )),
            "Set Position": ("GeometryNodeSetPosition", (2910.57, -13.73), None, (("Geometry", "Reroute.001", "Output"), ("Position", "Sample Index", "Value"), ("Selection", "Group.004", "Selection"), )),
            "Vector Math": ("ShaderNodeVectorMath", (636.62, -230.18), "Frame", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (996.39, -156.23), "Frame", (("Vector", "Group.002", "Normal"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (801.79, -244.87), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1163.41, -204.12), "Frame", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (1357.14, -210.46), "Frame", (("Vector", "Vector Math.003", "Vector"), )),
        }