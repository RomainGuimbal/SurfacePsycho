import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitPatchIntern import SPFitPatchIntern
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.DistanceFromPlane import DistanceFromPlane
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class SPPolyToCompound(CustomGeometryGroup):
    _name = "SP - Poly to Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_poly_to_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        with tree.inputs.panel("Advanced", default_closed=True):
            non_flat_quads_as_bezier = tree.inputs.boolean("Non-flat Quads as Bezier", True, structure_type="SINGLE", force_non_field=True)
            non_flat_n_gons = tree.inputs.menu("Non-flat N-Gons", "Triangulate", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
            refine_fit = tree.inputs.boolean("Refine Fit", True, structure_type="SINGLE", force_non_field=True)
            flat_max_deviation = tree.inputs.float("Flat Max Deviation", 0.001, description="The maximum distance a vertex can have to its face mean plane for the face to be considered flat", min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        corners_of_face = g.CornersOfFace().props(hide=True)
        with g.Frame("Wires"):
            split_to_instances = (
                (g.SeparateGeometry.edge(geometry, g.Compare.integer.equal(g.EdgeNeighbors(), 0)) >> g.MeshToCurve() >> g.CurveToMesh() >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
                >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
            )
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=split_to_instances, Menu="Curve").props(width=185.0)
        menu_switch = g.MenuSwitch.boolean(non_flat_n_gons, {"Triangulate": False, "Fit": False}).props(hide_inputs=["Triangulate", "Fit", ""], hide_outputs=["Output"])
        switch = menu_switch.o.fit.switch.boolean(true=refine_fit)
        switch_1 = menu_switch.o.triangulate.switch.geometry(geometry, g.Triangulate(mesh=geometry, selection=corners_of_face.o.total > 4)).props(mute=True)
        for_each = g.ForEachGeometryElementZone.face(geometry=switch_1)
        vert_count = for_each.items.integer(corners_of_face.o.total, "Vert count")
        flat_max_deviation_1 = for_each.items.float(non_flat_quads_as_bezier.switch.float(true=flat_max_deviation), "Flat Max Deviation")
        instances = for_each.generated_items.geometry(name="Instances")
        compare = vert_count.output > 4
        with g.Frame("Triangulated Ngons"):
            split_to_instances_1 = (
                (g.Triangulate(mesh=for_each.input.o.element, selection=compare) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
                >> g.SplitToInstances.face(group_id=g.Index())
            )
        compare_1 = g.Compare.integer.equal(vert_count.output, 4)
        mesh_to_curve = g.MeshToCurve.faces(for_each.input.o.element)
        sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=mesh_to_curve).props(width=203.37)
        with g.Frame("non-flat Quad"):
            with g.Frame():
                reroute = g.Reroute(input=mesh_to_curve.o.curve).props(width=19.0)
                with g.Frame("To avoid butterflies cases"):
                    fill_curve = (
                        SPFlatten(Geometry=reroute, Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal).props(width=171.69)
                        >> g.FillCurve(mode="N-gons")
                    )
                    sp_orient_back = SPOrientBack(Input=fill_curve, Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal)
                set_position = (sp_orient_back >> g.SetPosition(position=g.SampleIndex.point.vector(reroute, g.Position(), g.Index()))).props(hide=True)
                sp_reorder_grid_index = SPReorderGridIndex(Geometry=set_position).props(width=185.0)
            sp_set_patch_instance_type_1 = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(sp_reorder_grid_index >> g.SetShadeSmooth.face()), Menu="Bezier Surface").props(width=185.0)
        with g.Frame("Is flat"):
            distance_from_plane = DistanceFromPlane(Point=g.Position(), **{"Plane Normal": sp_mean_plane_of_curve.o.normal, "Plane Point": sp_mean_plane_of_curve.o.offset}).props(width=203.37)
            attribute_statistic = g.AttributeStatistic.point.float(for_each.input.o.element, attribute=distance_from_plane.o.distance).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Range", "Standard Deviation", "Variance"])
            reroute_1 = g.Reroute(input=flat_max_deviation_1.output).props(width=19.0)
            boolean_math = g.BooleanMath.subtract((attribute_statistic.o.max < reroute_1).props(hide=True), (reroute_1 <= 0.0).props(label=">= 0", hide=True)).props(width=100.0, hide=True)
            boolean_math_1 = (boolean_math.o.boolean | g.Compare.integer.equal(vert_count.output, 3).props(label="triangle", hide=True)).props(width=100.0, hide=True)
        with g.Frame("Fit N-Gon"):
            with g.Frame():
                reroute_2 = g.Reroute(input=for_each.input.o.element).props(width=19.0)
                switch_2 = switch.switch.geometry(reroute_2, g.SubdivideMesh(mesh=reroute_2, level=3))
            reroute_3 = g.Reroute(input=switch_2).props(width=19.0)
            domain_size = g.DomainSize(reroute_3).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            float_to_integer = g.FloatToInteger(float=g.Math.square_root(domain_size.o.point_count), rounding_mode="FLOOR")
            integer_math = float_to_integer.o.integer.min(5)
            sp_fit_patch_intern = SPFitPatchIntern(Geometry=reroute_3, **{"CP Count U": integer_math, "CP Count V": integer_math, "Contour Corner Angle": math.pi}).props(width=240.0)
            sp_set_patch_instance_type_2 = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(sp_fit_patch_intern), Menu="Bezier Surface").props(width=185.0)
        with g.Frame("Neither flat nor quad"):
            boolean_math_2 = (~(compare_1.o.result | boolean_math_1).props(hide=True)).props(width=125.13, hide=True)
        with g.Frame("Non-flat Quad"):
            boolean_math_3 = g.BooleanMath.subtract(compare_1, boolean_math_1).props(hide=True)
        with g.Frame("Non flat quad as bezier"):
            boolean_math_4 = (non_flat_quads_as_bezier & boolean_math_3).props(hide=True)
        with g.Frame("Flat"):
            store_named_attribute = g.StoreNamedAttribute.point.boolean(for_each.input.o.element, name="Endpoints", value=True).props(width=140.0)
            sp_set_patch_instance_type_3 = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(store_named_attribute)).props(width=185.0)
        switch_3 = boolean_math_4.switch.geometry(sp_set_patch_instance_type_3, sp_set_patch_instance_type_1)
        switch_4 = g.Reroute(input=menu_switch.o.fit).props(width=19.0).o.output.switch.geometry(split_to_instances_1, sp_set_patch_instance_type_2)
        boolean_math_2.switch.geometry(switch_3, switch_4) >> instances.input
        join_geometry = g.JoinGeometry((instances.output, sp_set_patch_instance_type))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (486.24, -55.46), "Frame", (("Attribute", "Group.010", "Distance"), ("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (30.14, -40.18), "Frame.003", (("Boolean", "Compare.011", "Result"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (953.44, -119.87), "Frame", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Compare.012", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (30.15, -39.96), "Frame.005", (("Boolean", "Compare.011", "Result"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (824.51, -114.43), "Frame", (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.013", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (184.45, -44.57), "Frame.003", (("Boolean", "Boolean Math", "Boolean"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (30.4, -39.92), "Frame.010", (("Boolean", "Group Input", "Non-flat Quads as Bezier"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (243.73, -116.35), "Frame.006", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.001": ("FunctionNodeCompare", (-963.23, 22.33), None, (("A", "Corners of Face", "Total"), )),
            "Compare.002": ("FunctionNodeCompare", (1355.49, -925.41), None, (("A", "For Each Geometry Element Input.001", "Vert count"), )),
            "Compare.009": ("FunctionNodeCompare", (651.53, -88.49), "Frame", (("A", "Attribute Statistic.002", "Max"), ("B", "Reroute.008", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (693.99, 201.91), None, (("A", "For Each Geometry Element Input.001", "Vert count"), )),
            "Compare.012": ("FunctionNodeCompare", (699.14, -204.59), "Frame", (("A", "For Each Geometry Element Input.001", "Vert count"), )),
            "Compare.013": ("FunctionNodeCompare", (645.69, -129.22), "Frame", (("A", "Reroute.008", "Output"), )),
            "Corners of Face": ("GeometryNodeCornersOfFace", (-1214.06, -126.54), None, ()),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (815.29, -74.7), "Frame.006", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (576.43, -175.99), "Frame.004", (("Geometry", "Reroute.001", "Output"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (29.99, -165.0), "Frame.006", ()),
            "Fill Curve.002": ("GeometryNodeFillCurve", (245.58, -52.06), "Frame.008", (("Curve", "Group.011", "Geometry"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (885.19, -184.54), "Frame.004", (("Float", "Math", "Value"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-349.22, 40.27), None, (("Flat Max Deviation", "Switch", "Output"), ("Geometry", "Switch.003", "Output"), ("Vert count", "Corners of Face", "Total"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (4415.58, -290.91), None, (("Instances", "Switch.002", "Output"), )),
            "Frame": ("NodeFrame", (932.29, -60.3), None, ()),
            "Frame.001": ("NodeFrame", (924.33, -1191.11), None, ()),
            "Frame.002": ("NodeFrame", (1502.47, -484.91), None, ()),
            "Frame.003": ("NodeFrame", (2245.76, 46.41), None, ()),
            "Frame.004": ("NodeFrame", (783.68, -1821.14), None, ()),
            "Frame.005": ("NodeFrame", (2191.76, -170.12), None, ()),
            "Frame.006": ("NodeFrame", (918.53, -2590.91), None, ()),
            "Frame.007": ("NodeFrame", (30.18, -36.04), "Frame.001", ()),
            "Frame.008": ("NodeFrame", (65.14, -30.18), "Frame.007", ()),
            "Frame.009": ("NodeFrame", (30.18, -36.04), "Frame.004", ()),
            "Frame.010": ("NodeFrame", (2468.12, -99.18), None, ()),
            "Frame.011": ("NodeFrame", (1624.76, -827.44), None, ()),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (1333.93, -253.04), "Frame.001", (("Geometry", "Set Shade Smooth.002", "Mesh"), )),
            "Geometry to Instance.003": ("GeometryNodeGeometryToInstance", (210.14, -130.2), "Frame.002", (("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Geometry to Instance.004": ("GeometryNodeGeometryToInstance", (1488.06, -138.94), "Frame.004", (("Geometry", "Group", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (1217.04, -72.67), "Frame.004", (("CP Count U", "Integer Math", "Value"), ("CP Count V", "Integer Math", "Value"), ("Geometry", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1669.31, -110.3), None, ()),
            "Group Output": ("NodeGroupOutput", (4873.26, -437.7), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (607.79, -727.88), None, (("Geometry", "Mesh to Curve.004", "Curve"), )),
            "Group.010": ("GeometryNodeGroup", (236.38, -151.49), "Frame", (("Plane Normal", "Group.006", "Normal"), ("Plane Point", "Group.006", "Offset"), ("Point", "Position.004", "Position"), )),
            "Group.011": ("GeometryNodeGroup", (29.92, -36.25), "Frame.008", (("Geometry", "Reroute", "Output"), ("Normal", "Group.006", "Normal"), ("Offset", "Group.006", "Offset"), )),
            "Group.012": ("GeometryNodeGroup", (429.84, -41.46), "Frame.008", (("Input", "Fill Curve.002", "Mesh"), ("Normal", "Group.006", "Normal"), ("Offset", "Group.006", "Offset"), )),
            "Index": ("GeometryNodeInputIndex", (214.4, -222.9), "Frame.011", ()),
            "Index.004": ("GeometryNodeInputIndex", (141.56, -426.26), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1043.42, -168.79), "Frame.004", (("Value", "Float to Integer", "Integer"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4680.57, -411.9), None, (("Geometry", "For Each Geometry Element Output.001", "Instances"), ("Geometry", "SP - Set Patch Intance Type.006", "Geometry"), )),
            "Math": ("ShaderNodeMath", (731.32, -182.44), "Frame.004", (("Value", "Domain Size.001", "Point Count"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-1174.42, 419.93), None, (("Menu", "Group Input", "Non-flat N-Gons"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (983.29, -246.59), "Frame.006", ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (654.8, -55.48), "Frame.006", (("Mesh", "Separate Geometry", "Selection"), )),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (388.1, -788.08), None, (("Mesh", "For Each Geometry Element Input.001", "Element"), )),
            "Position.004": ("GeometryNodeInputPosition", (30.34, -178.04), "Frame", ()),
            "Position.005": ("GeometryNodeInputPosition", (144.57, -362.9), "Frame.007", ()),
            "Reroute": ("NodeReroute", (35.21, -274.75), "Frame.007", (("Input", "Mesh to Curve.004", "Curve"), )),
            "Reroute.001": ("NodeReroute", (501.38, -143.62), "Frame.004", (("Input", "Switch.004", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -135.5), "Frame.009", (("Input", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute.004": ("NodeReroute", (2685.28, 212.64), None, (("Input", "Menu Switch", "Fit"), )),
            "Reroute.008": ("NodeReroute", (627.57, -41.06), "Frame", (("Input", "For Each Geometry Element Input.001", "Flat Max Deviation"), )),
            "SP - Set Patch Intance Type.006": ("GeometryNodeGroup", (1402.27, -36.24), "Frame.006", (("Geometry", "Split to Instances", "Instances"), )),
            "SP - Set Patch Intance Type.012": ("GeometryNodeGroup", (408.88, -113.38), "Frame.002", (("Geometry", "Geometry to Instance.003", "Instances"), )),
            "SP - Set Patch Intance Type.013": ("GeometryNodeGroup", (1533.15, -183.43), "Frame.001", (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "SP - Set Patch Intance Type.014": ("GeometryNodeGroup", (872.62, -106.99), "Frame.007", (("Geometry", "Set Position.002", "Geometry"), )),
            "SP - Set Patch Intance Type.015": ("GeometryNodeGroup", (1666.17, -101.71), "Frame.004", (("Geometry", "Geometry to Instance.004", "Instances"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (487.72, -266.17), "Frame.007", (("Geometry", "Reroute", "Output"), ("Index", "Index.004", "Index"), ("Value", "Position.005", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (453.25, -45.65), "Frame.006", (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (688.16, -151.69), "Frame.007", (("Geometry", "Group.012", "Output"), ("Position", "Sample Index.002", "Value"), )),
            "Set Shade Smooth.002": ("GeometryNodeSetShadeSmooth", (1153.45, -233.99), "Frame.001", (("Mesh", "SP - Set Patch Intance Type.014", "Geometry"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (1203.74, -73.38), "Frame.006", (("Geometry", "Store Named Attribute", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Split to Instances.001": ("GeometryNodeSplitToInstances", (436.25, -52.44), "Frame.011", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Group ID", "Index", "Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1004.19, -57.65), "Frame.006", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (30.22, -35.8), "Frame.002", (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (218.39, -35.95), "Frame.011", (("Geometry", "Triangulate.001", "Mesh"), )),
            "Subdivide Mesh.001": ("GeometryNodeSubdivideMesh", (76.83, -158.68), "Frame.009", (("Mesh", "Reroute.002", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (-864.81, -250.36), None, (("Switch", "Group Input", "Non-flat Quads as Bezier"), ("True", "Group Input", "Flat Max Deviation"), )),
            "Switch.001": ("GeometryNodeSwitch", (2950.09, -679.36), None, (("False", "SP - Set Patch Intance Type.012", "Geometry"), ("Switch", "Boolean Math.010", "Boolean"), ("True", "SP - Set Patch Intance Type.013", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (3639.43, -119.87), None, (("False", "Switch.001", "Output"), ("Switch", "Boolean Math.009", "Boolean"), ("True", "Switch.007", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (-618.5, 188.77), None, (("False", "Group Input", "Geometry"), ("Switch", "Menu Switch", "Triangulate"), ("True", "Triangulate", "Mesh"), )),
            "Switch.004": ("GeometryNodeSwitch", (269.45, -30.16), "Frame.009", (("False", "Reroute.002", "Output"), ("Switch", "Switch.005", "Output"), ("True", "Subdivide Mesh.001", "Mesh"), )),
            "Switch.005": ("GeometryNodeSwitch", (-628.11, 616.84), None, (("Switch", "Menu Switch", "Fit"), ("True", "Group Input", "Refine Fit"), )),
            "Switch.007": ("GeometryNodeSwitch", (3441.84, -485.51), None, (("False", "Split to Instances.001", "Instances"), ("Switch", "Reroute.004", "Output"), ("True", "SP - Set Patch Intance Type.015", "Geometry"), )),
            "Triangulate": ("GeometryNodeTriangulate", (-792.19, 8.77), None, (("Mesh", "Group Input", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Triangulate.001": ("GeometryNodeTriangulate", (30.43, -85.19), "Frame.011", (("Mesh", "For Each Geometry Element Input.001", "Element"), ("Selection", "Compare.002", "Result"), )),
        }