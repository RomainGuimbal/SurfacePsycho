from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolateNURBSPatchUniform import SPInterpolateNURBSPatchUniform
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.SPSetNURBSAttributes import SPSetNURBSAttributes
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.SmoothByAngle import SmoothByAngle


class SPSubDToCompound(CustomGeometryGroup):
    _name = "SP - SubD to Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_subd_to_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        level = tree.inputs.integer("Level", 2, min_value=0, max_value=6)
        boundary_smooth = tree.inputs.menu("Boundary Smooth", "All", description="Controls how open boundaries are smoothed", optional_label=True)
        compute = tree.inputs.boolean("Compute", True, description="Bypass computation for viewing only")
        face_type = tree.inputs.menu("Face Type", "Bezier", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        capture = g.CaptureAttribute.face(geometry=geometry)
        index = capture.items.integer(g.Index(), "Index")
        result = capture.items.boolean((g.FaceNeighbors().o.vertex_count > 3).props(width=203.63), "Result")
        menu_switch = g.MenuSwitch.boolean(face_type, {"Bezier": False, "NURBS": True})
        boolean_math = menu_switch.o.bezier & (level > 3)
        reroute = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        integer_math = boolean_math.switch.integer(level.min(6), 3).max(0).props(hide=True)
        integer_math_1 = 2 ** integer_math
        integer_math_2 = integer_math_1 + 1
        reroute_1 = g.Reroute(input=integer_math_1.min(g.Integer(5)).props(hide=True)).props(width=19.0)
        subdivision_surface = (capture.o.geometry >> g.SubdivisionSurface(level=integer_math, edge_crease=g.NamedAttribute.float("crease_edge").o.attribute, boundary_smooth=boundary_smooth)).props(width=150.0)
        smooth_by_angle = SmoothByAngle(Mesh=g.Reroute(input=subdivision_surface.o.mesh).props(width=19.0)).props(width=204.59)
        split_to_instances = (
            g.SplitEdges(mesh=subdivision_surface, selection=g.FaceGroupBoundaries(index.output).props(width=150.0))
            >> g.SeparateGeometry.face(selection=result.output)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        geometry1 = for_each.generated_items.geometry(name="Geometry1")
        sp_reorder_grid_index = SPReorderGridIndex(Geometry=g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)).props(width=240.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(sp_reorder_grid_index.o.geometry, "Grid")
        combine_bundle.items.integer(reroute_1, "Degree U")
        combine_bundle.items.integer(reroute_1, "Degree V")
        combine_bundle.items.integer(integer_math_2, "U Count")
        combine_bundle.items.integer(integer_math_2, "V Count")
        combine_bundle.items.boolean(True, "Clamped U")
        combine_bundle.items.boolean(True, "Clamped V")
        combine_bundle.items.boolean(name="Cyclic U")
        combine_bundle.items.boolean(name="Cyclic V")
        sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=sp_reorder_grid_index, **{"U Count": integer_math_2, "V Count": integer_math_2}).props(width=240.0)
        reroute_2 = g.Reroute(input=combine_bundle.o.bundle).props(width=19.0)
        sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": reroute_2}).props(width=244.41)
        sp_interpolate_nurbs_patch_uniform = SPInterpolateNURBSPatchUniform(**{"Geom Info": reroute_2, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=329.96)
        sp_set_nurbs_attributes = SPSetNURBSAttributes(**{"CP Grid": sp_interpolate_nurbs_patch_uniform, "Degree U": reroute_1, "Degree V": reroute_1, "Clamped U": True, "Clamped V": True}).props(width=287.72)
        switch = reroute.o.output.switch.geometry(sp_interpolate_bezier_patch_uniform, sp_set_nurbs_attributes)
        with g.Frame():
            bounding_box = g.BoundingBox(sp_reorder_grid_index)
            reroute_3 = g.Reroute(input=switch).props(width=19.0)
            bounding_box_1 = g.BoundingBox(reroute_3)
            compare = bounding_box_1.o.max - bounding_box_1.o.min > (bounding_box.o.max - bounding_box.o.min) * (2.0, 2.0, 2.0)
            switch_1 = compare.switch.geometry(reroute_3)
            _warning = g.Warning(show=compare, message="Some patches did not converged and have been skipped").props(width=353.16)
        geometry_to_instance = g.GeometryToInstance(switch_1)
        sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=geometry_to_instance, Menu="Nurbs Surface").props(width=183.31)
        sp_set_patch_instance_type_1 = SPSetPatchInstanceType(Geometry=geometry_to_instance, Menu="Bezier Surface").props(width=183.31)
        switch_2 = reroute.o.output.switch.geometry(sp_set_patch_instance_type_1, sp_set_patch_instance_type)
        switch_2 >> geometry1.input
        compute.switch.geometry(smooth_by_angle, geometry1.output) >> geometry_1
        _warning_1 = g.Warning.warning(message="G0 continuity only").props(width=141.43)
        _warning_2 = g.Warning.warning(boolean_math, "Bezier mode cannot go above level 3").props(width=309.62)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-2050.01, 445.43), None, (("Boolean", "Menu Switch", "Bezier"), ("Boolean#1", "Compare", "Result"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (30.28, -223.0), "Frame", (("Geometry", "Group.001", "Geometry"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (228.98, -30.01), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-1501.35, -220.59), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Index", "Index"), ("Result", "Compare.002", "Result"), )),
            "Combine Bundle": ("NodeCombineBundle", (1493.85, -119.73), None, (("Degree U", "Reroute.003", "Output"), ("Degree V", "Reroute.003", "Output"), ("Grid", "Group.001", "Geometry"), ("U Count", "Integer Math.003", "Value"), ("V Count", "Integer Math.003", "Value"), )),
            "Compare": ("FunctionNodeCompare", (-2235.3, 365.39), None, (("A", "Group Input", "Level"), )),
            "Compare.001": ("FunctionNodeCompare", (583.73, -74.56), "Frame", (("A", "Vector Math.002", "Vector"), ("B", "Vector Math.001", "Vector"), )),
            "Compare.002": ("FunctionNodeCompare", (-1748.33, -386.84), None, (("A", "Face Neighbors", "Vertex Count"), )),
            "Face Group Boundaries": ("GeometryNodeMeshFaceSetBoundaries", (-1123.88, -214.96), None, (("Face Group ID", "Capture Attribute", "Index"), )),
            "Face Neighbors": ("GeometryNodeInputMeshFaceNeighbors", (-1938.96, -449.7), None, ()),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (587.91, -47.01), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (4980.49, 16.31), None, (("Geometry1", "Switch.003", "Output"), )),
            "Frame": ("NodeFrame", (3081.71, -150.88), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (4231.15, -68.57), None, (("Geometry", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2728.2, -122.22), None, ()),
            "Group Output": ("NodeGroupOutput", (5601.19, 37.19), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (961.94, -76.71), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (2091.37, -86.12), None, (("Geom Info", "Reroute.009", "Output"), ("Knot U", "Group.006", "Knot U"), ("Knot V", "Group.006", "Knot V"), ("Max U", "Group.006", "Max U"), ("Max V", "Group.006", "Max V"), )),
            "Group.005": ("GeometryNodeGroup", (4523.23, -28.8), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "Group.006": ("GeometryNodeGroup", (1756.98, -193.8), None, (("Geom Info", "Reroute.009", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (4519.28, 150.96), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "Group.009": ("GeometryNodeGroup", (2554.11, -33.95), None, (("CP Grid", "Group.002", "Geometry"), ("Degree U", "Reroute.003", "Output"), ("Degree V", "Reroute.003", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (1680.54, 140.14), None, (("Geometry", "Group.001", "Geometry"), ("U Count", "Integer Math.003", "Value"), ("V Count", "Integer Math.003", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (-1744.26, -283.18), None, ()),
            "Integer": ("FunctionNodeInputInt", (933.29, -394.51), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-2262.83, 173.94), None, (("Value", "Group Input", "Level"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-1756.33, 217.68), None, (("Value", "Switch.004", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (935.47, -251.19), None, (("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1097.75, -251.36), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1099.49, -395.13), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer", "Integer"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-2409.8, 523.2), None, (("Menu", "Group Input", "Face Type"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (218.19, -213.44), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1436.71, 75.04), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (767.9, -70.74), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (343.19, 238.79), None, (("Input", "Subdivision Surface", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (134.2, -40.15), "Frame", (("Input", "Switch.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (2654.71, 479.96), None, (("Input", "Menu Switch", "Output"), )),
            "Reroute.003": ("NodeReroute", (1435.09, -364.88), None, (("Input", "Integer Math.004", "Value"), )),
            "Reroute.009": ("NodeReroute", (1722.81, -153.4), None, (("Input", "Combine Bundle", "Bundle"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (208.29, -15.13), None, (("Geometry", "Split Edges", "Mesh"), ("Selection", "Capture Attribute", "Result"), )),
            "Smooth by Angle": ("GeometryNodeGroup", (4860.32, 369.36), None, (("Mesh", "Reroute", "Output"), )),
            "Split Edges": ("GeometryNodeSplitEdges", (9.82, -80.27), None, (("Mesh", "Subdivision Surface", "Mesh"), ("Selection", "Face Group Boundaries", "Boundary Edges"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (399.92, -74.64), None, (("Geometry", "Separate Geometry", "Selection"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Subdivision Surface": ("GeometryNodeSubdivisionSurface", (-974.76, 136.83), None, (("Boundary Smooth", "Group Input", "Boundary Smooth"), ("Edge Crease", "Named Attribute", "Attribute"), ("Level", "Integer Math.001", "Value"), ("Mesh", "Capture Attribute", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (5339.29, 65.45), None, (("False", "Smooth by Angle", "Mesh"), ("Switch", "Group Input", "Compute"), ("True", "For Each Geometry Element Output", "Geometry1"), )),
            "Switch.001": ("GeometryNodeSwitch", (811.09, -45.66), "Frame", (("False", "Reroute.001", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (2872.37, 61.91), None, (("False", "Group.027", "Geometry"), ("Switch", "Reroute.002", "Output"), ("True", "Group.009", "CP Grid"), )),
            "Switch.003": ("GeometryNodeSwitch", (4799.77, 131.31), None, (("False", "Group.007", "Geometry"), ("Switch", "Reroute.002", "Output"), ("True", "Group.005", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (-1931.97, 287.87), None, (("False", "Integer Math", "Value"), ("Switch", "Boolean Math.001", "Boolean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (195.7, -232.27), "Frame", (("Vector", "Bounding Box", "Max"), ("Vector#1", "Bounding Box", "Min"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (382.81, -231.43), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (394.39, -39.28), "Frame", (("Vector", "Bounding Box.001", "Max"), ("Vector#1", "Bounding Box.001", "Min"), )),
            "Warning": ("GeometryNodeWarning", (5289.3, 221.24), None, ()),
            "Warning.001": ("GeometryNodeWarning", (812.36, -288.6), "Frame", (("Show", "Compare.001", "Result"), )),
            "Warning.002": ("GeometryNodeWarning", (-1851.77, 471.13), None, (("Show", "Boolean Math.001", "Boolean"), )),
        }