import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitPatchIntern import SPFitPatchIntern
from nodebpy_lib.SPPassTrough import SPPassTrough


class SPFitPatch(CustomGeometryGroup):
    _name = "SP - Fit Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_fit_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        mesh = tree.inputs.menu("Mesh", "Self", expanded=True, optional_label=True)
        object = tree.inputs.object("Object")
        surface = tree.inputs.menu("Surface", "Bezier", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        cp_count_u = tree.inputs.integer("CP Count U", 4, min_value=2, max_value=200, structure_type="SINGLE", force_non_field=True)
        cp_count_v = tree.inputs.integer("CP Count V", 4, min_value=2, max_value=200, structure_type="SINGLE", force_non_field=True)
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=100, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=100, structure_type="SINGLE", force_non_field=True)
        trim = tree.inputs.boolean("Trim", True, structure_type="SINGLE", force_non_field=True)
        use_uv_map = tree.inputs.boolean("Use UV Map", False, description="Parametrize the samples based on UVMap attribute", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Advanced", default_closed=True):
            uv_rotation = tree.inputs.float("UV Rotation", 0.0, description="Angle to rotate the input vector by", structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
            with tree.inputs.panel("Pre-Filter"):
                pre_filter = tree.inputs.boolean("Pre-Filter", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
                decimate_distance = tree.inputs.float("Decimate Distance", 0.03, min_value=0.0, subtype="DISTANCE")
                crease_detection_senistivity = tree.inputs.float("Crease Detection Senistivity", 0.1, min_value=-10_000.0, max_value=10_000.0)
            with tree.inputs.panel("Post-Filter"):
                contour_corner_angle = tree.inputs.float("Contour Corner Angle", math.tau / 3, min_value=0.0, max_value=math.pi, subtype="ANGLE")
                denoise = tree.inputs.boolean("Denoise", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=geometry).props(width=19.0)
        menu_switch = g.MenuSwitch.geometry(mesh, {"Self": reroute, "From Target": g.ObjectInfo(object=object, transform_space="RELATIVE").o.geometry})
        with g.Frame("Pre filter"):
            with g.Frame("Isolate zone from creases"):
                math_1 = 1.0 - g.EdgeAngle().o.unsigned_angle
                reroute_1 = g.Reroute(input=menu_switch.o.output).props(width=19.0)
                compare = g.Compare.integer.equal(g.Index(), g.SampleNearest.point(reroute_1, g.Vector((0.0, 0.0, 0.0))))
                shortest_edge_paths = g.ShortestEdgePaths(end_vertex=compare, edge_cost=1.0 - (math_1 * math_1).props(width=100.0, hide=True)).props(width=140.0)
                separate_geometry = g.SeparateGeometry.face(reroute_1, shortest_edge_paths.o.total_cost < crease_detection_senistivity)
            with g.Frame("Decimate"):
                merge_by_distance = (
                    separate_geometry
                    >> g.MergeByDistance(distance=decimate_distance)
                )
            with g.Frame("Remove free edges"):
                separate_geometry_1 = (
                    merge_by_distance
                    >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 0))
                )
            switch = pre_filter.switch.geometry(menu_switch, separate_geometry_1.o.inverted)
        sp_fit_patch_intern = SPFitPatchIntern(Geometry=switch, Menu=surface, **{"CP Count U": cp_count_u, "CP Count V": cp_count_v, "Degree U": degree_u, "Degree V": degree_v, "UV Rotation": uv_rotation, "Contour Corner Angle": contour_corner_angle}, Denoise=denoise, Trim=trim, **{"Use UV Map": use_uv_map}).props(width=428.47)
        (
            SPPassTrough(Geom=sp_fit_patch_intern, All=reroute).props(width=141.03)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (447.96, -228.24), "Frame.002", (("A", "Index", "Index"), ("B", "Sample Nearest", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (912.96, -159.88), "Frame.002", (("A", "Shortest Edge Paths", "Total Cost"), ("B", "Group Input", "Crease Detection Senistivity"), )),
            "Compare.003": ("FunctionNodeCompare", (201.48, -55.36), "Frame.003", (("A", "Edge Neighbors", "Face Count"), )),
            "Edge Angle": ("GeometryNodeInputMeshEdgeAngle", (30.2, -492.19), "Frame.002", ()),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (30.17, -115.05), "Frame.003", ()),
            "Frame": ("NodeFrame", (46.59, -368.44), None, ()),
            "Frame.001": ("NodeFrame", (1408.24, -104.29), "Frame", ()),
            "Frame.002": ("NodeFrame", (30.18, -195.88), "Frame", ()),
            "Frame.003": ("NodeFrame", (1346.82, -337.76), "Frame", ()),
            "Group": ("GeometryNodeGroup", (2460.75, 50.35), None, (("CP Count U", "Group Input", "CP Count U"), ("CP Count V", "Group Input", "CP Count V"), ("Contour Corner Angle", "Group Input", "Contour Corner Angle"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Denoise", "Group Input", "Denoise"), ("Geometry", "Switch", "Output"), ("Menu", "Group Input", "Surface"), ("Trim", "Group Input", "Trim"), ("UV Rotation", "Group Input", "UV Rotation"), ("Use UV Map", "Group Input", "Use UV Map"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (3192.62, 10.26), None, (("Geometry", "Group.001", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (2931.99, 101.0), None, (("All", "Reroute", "Output"), ("Geom", "Group", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (267.23, -195.27), "Frame.002", ()),
            "Math.001": ("ShaderNodeMath", (196.89, -454.34), "Frame.002", (("Value#1", "Edge Angle", "Unsigned Angle"), )),
            "Math.002": ("ShaderNodeMath", (363.58, -518.93), "Frame.002", (("Value", "Math.001", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (497.8, -454.34), "Frame.002", (("Value#1", "Math.002", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (267.13, 212.69), None, (("From Target", "Object Info", "Geometry"), ("Menu", "Group Input", "Mesh"), ("Self", "Reroute", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (30.25, -36.2), "Frame.001", (("Distance", "Group Input", "Decimate Distance"), ("Geometry", "Separate Geometry.001", "Selection"), )),
            "Object Info": ("GeometryNodeObjectInfo", (44.3, 213.92), None, (("Object", "Group Input", "Object"), )),
            "Reroute": ("NodeReroute", (178.45, -19.7), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (138.94, -115.42), "Frame.002", (("Input", "Menu Switch", "Output"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (250.67, -279.15), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Sample Position", "Vector", "Vector"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1100.29, -36.21), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Compare.002", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (382.39, -35.82), "Frame.003", (("Geometry", "Merge by Distance", "Geometry"), ("Selection", "Compare.003", "Result"), )),
            "Shortest Edge Paths": ("GeometryNodeInputShortestEdgePaths", (702.26, -280.24), "Frame.002", (("Edge Cost", "Math.003", "Value"), ("End Vertex", "Compare.001", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1916.89, -36.27), "Frame", (("False", "Menu Switch", "Output"), ("Switch", "Group Input", "Pre-Filter"), ("True", "Separate Geometry.002", "Inverted"), )),
            "Vector": ("FunctionNodeInputVector", (31.55, -319.53), "Frame.002", ()),
        }