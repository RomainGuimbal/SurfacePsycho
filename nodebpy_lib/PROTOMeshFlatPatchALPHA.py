from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDDelaunayMeshing import OLDDelaunayMeshing
from nodebpy_lib.SPUVSpaceViewer import SPUVSpaceViewer
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPMeanPlane import SPMeanPlane


class PROTOMeshFlatPatchALPHA(CustomGeometryGroup):
    _name = "PROTO Mesh Flat patch ALPHA"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.proto_mesh_flat_patch_alpha", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution = tree.inputs.integer("Resolution", 32, min_value=1, structure_type="SINGLE", force_non_field=True)
        bezier_poly = tree.inputs.boolean("Bezier/Poly", True)
        control_polygon = tree.inputs.boolean("Control Polygon", True)
        flip_normal = tree.inputs.boolean("Flip Normal", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        material = tree.inputs.material("Material")
        with tree.inputs.panel("Advanced"):
            orient = tree.inputs.boolean("Orient", True)
            use_as_trim_contour = tree.inputs.boolean("Use as Trim Contour", False)
            distance_min = tree.inputs.float("Distance Min", 0.02, min_value=0.0)
            density_max = tree.inputs.float("Density Max", 20_000.0, min_value=0.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            math_1 = g.Index().o.index * 3.0
            delete_geometry = (
                geometry
                >> g.MeshToCurve()
                >> g.DeleteGeometry.spline(selection=g.Compare.integer.not_equal(g.Index(), 0))
            )
            position = g.Position()
            reroute = g.Reroute(input=delete_geometry.o.geometry).props(width=19.0)
            domain_size = g.DomainSize(geometry=reroute, component="CURVE")
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_1, position, (math_1 + 1.0).wrap(max=domain_size.o.point_count))
            sample_index_1 = g.SampleIndex.point.vector(reroute_1, position, (math_1 - 1.0).wrap(max=domain_size.o.point_count))
            set_handle_positions = (((g.DeleteGeometry.only_faces(reroute, g.Compare.integer.not_equal(g.Index().o.index % 3.0, 0)) >> g.SetSplineType.bezier() >> g.SetSplineResolution(resolution=resolution)).props(width=140.0) >> g.SetHandlePositions.right(position=sample_index)).props(width=140.0) >> g.SetHandlePositions(position=sample_index_1)).props(width=140.0)
            set_spline_type = g.SetSplineType(reroute)
            switch = bezier_poly.switch.geometry(set_handle_positions, set_spline_type)
        index = g.Index()
        sp_mean_plane = SPMeanPlane(Geometry=g.CurveToMesh(reroute)).props(width=335.46)
        reroute_3 = g.Reroute(input=sp_mean_plane.o.normal).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=sp_mean_plane.o.offset).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=bezier_poly).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=(orient & (~use_as_trim_contour).props(hide=True)).props(hide=True)).props(width=19.0)
        reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        with g.Frame("Control Polygon"):
            reroute_13 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=set_spline_type.o.curve).props(width=19.0)
            sp_flatten = SPFlatten(Geometry=reroute_15, Orient=True, Offset=reroute_13, Normal=reroute_14).props(width=171.69)
            switch_1 = reroute_12.o.output.switch.geometry(g.TransformGeometry(geometry=reroute_15, scale=(1.0, 1.0, 0.0)).props(width=140.0), SPOrientBack(Input=sp_flatten, Orient=True, Offset=reroute_13, Normal=reroute_14))
        sample_index_2 = (
            geometry
            >> g.MeshToCurve()
            >> g.CurveToMesh()
            >> g.SampleIndex.point.vector(value=g.Position(), index=index)
        )
        sp_flatten_1 = SPFlatten(Geometry=switch, Orient=reroute_11, Offset=reroute_6, Normal=reroute_3).props(width=171.69)
        with g.Frame():
            curve_handle_positions = g.CurveHandlePositions().props(width=150.0)
            index_1 = g.Index()
            math_2 = index_1.o.index / 3.0
            math_3 = g.Index().o.index % 3.0
            reroute_16 = g.Reroute(input=SPOrientBack(Input=sp_flatten_1, Orient=reroute_11, Offset=reroute_9, Normal=reroute_4).o.output).props(width=19.0)
            math_4 = (index_1.o.index - 1.0) % g.DomainSize(geometry=reroute_16, component="CURVE").o.point_count
            evaluate_at_index = g.SampleIndex.point.vector(reroute_16, curve_handle_positions.o.right, math_4).o.value.point.at(math_2 + 1.0)
            evaluate_at_index_1 = g.SampleIndex.point.vector(reroute_16, curve_handle_positions.o.left, math_4).o.value.point.at(math_2 + 2.0)
            switch_2 = g.Compare.integer.equal(math_3, 1).o.result.switch.vector(evaluate_at_index_1, evaluate_at_index)
            switch_3 = g.Compare.integer.equal(math_3, 0).o.result.switch.vector(switch_2, g.SampleIndex.point.vector(reroute_16, g.Position(), index_1).o.value.point.at(math_2))
        with g.Frame():
            reroute_17 = g.Reroute(input=sp_flatten_1.o.geometry).props(width=19.0)
            old_delaunay_meshing = OLDDelaunayMeshing(Geometry=reroute_17, **{"Distance Min": distance_min, "Density Max": density_max}).props(width=248.13)
            set_material = (
                use_as_trim_contour.switch.geometry(g.FillCurve(reroute_17), old_delaunay_meshing)
                >> g.FlipFaces(selection=flip_normal)
                >> g.SetMaterial(material=material)
            )
            sp_orient_back = SPOrientBack(Input=set_material, Offset=reroute_10, Normal=reroute_7)
        with g.Frame("Other attributes"):
            compare = g.Compare.integer.equal(g.Index(), 0)
            reroute_18 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            store_named_attribute = ((((sp_orient_back >> g.StoreNamedAttribute.point.integer(selection=compare, name="P_count", value=reroute_18)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=compare, name="subtype", value=reroute_8)).props(width=140.0) >> g.StoreNamedAttribute.point.vector(selection=compare, name="planar_orient", value=reroute_19.o.output.switch.vector((0.0, 0.0, 1.0), (0.0, 0.0, 0.0)).props(hide=True))).props(width=163.18) >> g.StoreNamedAttribute.point.vector(selection=(reroute_19.o.output & compare).props(hide=True), name="planar_offset", value=reroute_10)).props(width=168.53)
        with g.Frame("Store CP"):
            object_info = g.ObjectInfo(g.SelfObject())
            vector_math = (reroute_8.o.output.switch.vector(switch_3, g.Position()) * object_info.o.scale).props(hide=True)
            store_named_attribute_1 = (store_named_attribute >> g.StoreNamedAttribute.point.vector(selection=g.Index() < reroute_18, name="CP_planar", value=vector_math.rotate(object_info.o.rotation) + object_info.o.location)).props(width=140.0)
        _switch_4 = g.Switch.float(false=index, true=reroute_2.o.output - 1.0 - index)
        store_named_attribute_2 = g.StoreNamedAttribute.point.vector(store_named_attribute_1, name="Trim_contour", value=sample_index_2).props(width=199.47)
        switch_5 = use_as_trim_contour.switch.geometry(store_named_attribute_1, store_named_attribute_2)
        with g.Frame("View control poly"):
            reroute_20 = g.Reroute(input=switch_5).props(width=19.0)
            join_geometry = g.JoinGeometry((reroute_20, g.Reroute(input=(switch_1 >> g.CurveToMesh()).o.mesh).props(width=19.0)))
            switch_6 = (control_polygon & (~reroute_8.o.output).props(hide=True)).props(hide=True).switch.geometry(reroute_20, join_geometry)
        join_geometry_1 = g.JoinGeometry((switch_6, SPUVSpaceViewer(Enable=use_as_trim_contour).props(width=160.0)))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (218.36, -230.01), "Frame.016", (("Boolean", "Group Input.006", "Control Polygon"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (226.44, -269.53), "Frame.016", (("Boolean", "Reroute.036", "Output"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (858.86, -40.01), "Frame.017", (("Boolean", "Reroute.052", "Output"), ("Boolean#1", "Compare.011", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (-2762.28, 27.75), None, (("Boolean", "Group Input.008", "Use as Trim Contour"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (-2761.46, 67.68), None, (("Boolean", "Group Input.008", "Orient"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Compare.006": ("FunctionNodeCompare", (841.04, -62.87), "Frame.009", (("A", "Math.008", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (986.46, -744.67), "Frame.010", (("A", "Math.027", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (983.8, -892.43), "Frame.010", (("A", "Math.027", "Value"), )),
            "Compare.009": ("FunctionNodeCompare", (245.32, -597.15), "Frame.009", (("A", "Index.012", "Index"), )),
            "Compare.010": ("FunctionNodeCompare", (645.35, -117.86), "Frame.015", (("A", "Index.014", "Index"), ("B", "Reroute.051", "Output"), )),
            "Compare.011": ("FunctionNodeCompare", (207.44, -70.79), "Frame.017", (("A", "Index.016", "Index"), )),
            "Curve Handle Positions.001": ("GeometryNodeInputCurveHandlePositions", (370.9, -759.19), "Frame.010", ()),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-4240.28, -803.24), None, (("Curve", "Reroute.029", "Output"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (30.29, -56.07), "Frame.016", (("Curve", "Switch.016", "Output"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (1006.03, -976.95), None, (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (420.45, -413.46), "Frame.009", (("Geometry", "Mesh to Curve.001", "Curve"), ("Selection", "Compare.009", "Result"), )),
            "Delete Geometry.003": ("GeometryNodeDeleteGeometry", (1012.04, -50.21), "Frame.009", (("Geometry", "Reroute.029", "Output"), ("Selection", "Compare.006", "Result"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (191.58, -705.5), "Frame.010", (("Geometry", "Reroute.026", "Output"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (726.44, -914.21), "Frame.009", (("Geometry", "Reroute.029", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (994.38, -211.23), "Frame.010", (("Index", "Math.023", "Value"), ("Value", "Sample Index.007", "Value"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (992.21, -44.55), "Frame.010", (("Index", "Math.022", "Value"), ("Value", "Sample Index.008", "Value"), )),
            "Evaluate at Index.008": ("GeometryNodeFieldAtIndex", (1002.28, -384.99), "Frame.010", (("Index", "Math.024", "Value"), ("Value", "Sample Index.010", "Value"), )),
            "Fill Curve.001": ("GeometryNodeFillCurve", (216.8, -30.36), "Frame.011", (("Curve", "Reroute.048", "Output"), )),
            "Flip Faces.001": ("GeometryNodeFlipFaces", (595.6, -114.95), "Frame.011", (("Mesh", "Switch.018", "Output"), ("Selection", "Group Input.005", "Flip Normal"), )),
            "Frame.009": ("NodeFrame", (-5635.59, 395.88), None, ()),
            "Frame.010": ("NodeFrame", (-1511.47, -353.76), None, ()),
            "Frame.011": ("NodeFrame", (-1681.19, 244.59), None, ()),
            "Frame.013": ("NodeFrame", (-1603.62, 906.39), None, ()),
            "Frame.015": ("NodeFrame", (-16.94, -302.91), None, ()),
            "Frame.016": ("NodeFrame", (1614.18, 171.45), None, ()),
            "Frame.017": ("NodeFrame", (-358.94, 94.59), None, ()),
            "Group": ("GeometryNodeGroup", (-4020.19, -797.79), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Group Input.004": ("NodeGroupInput", (30.33, -443.87), "Frame.009", ()),
            "Group Output": ("NodeGroupOutput", (2491.21, -62.73), None, (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (100.69, -195.2), "Frame.011", (("Density Max", "Group Input.008", "Density Max"), ("Distance Min", "Group Input.008", "Distance Min"), ("Geometry", "Reroute.048", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1749.01, 284.79), None, (("Enable", "Group Input.006", "Use as Trim Contour"), )),
            "Group.003": ("GeometryNodeGroup", (-2420.61, -608.23), None, (("Geometry", "Switch.014", "Output"), ("Normal", "Reroute.031", "Output"), ("Offset", "Reroute.033", "Output"), ("Orient", "Reroute.047", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (314.34, -36.05), "Frame.013", (("Geometry", "Reroute.041", "Output"), ("Normal", "Reroute.043", "Output"), ("Offset", "Reroute.042", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (45.6, -145.01), "Frame.010", (("Input", "Group.003", "Geometry"), ("Normal", "Reroute.030", "Output"), ("Offset", "Reroute.040", "Output"), ("Orient", "Reroute.047", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (549.34, -59.19), "Frame.013", (("Input", "Group.004", "Geometry"), ("Normal", "Reroute.043", "Output"), ("Offset", "Reroute.042", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (971.54, -110.22), "Frame.011", (("Input", "Set Material.002", "Geometry"), ("Normal", "Reroute.034", "Output"), ("Offset", "Reroute.035", "Output"), )),
            "Index.008": ("GeometryNodeInputIndex", (468.24, -125.36), "Frame.009", ()),
            "Index.009": ("GeometryNodeInputIndex", (564.11, -624.99), "Frame.009", ()),
            "Index.010": ("GeometryNodeInputIndex", (646.3, -870.31), "Frame.010", ()),
            "Index.011": ("GeometryNodeInputIndex", (30.04, -451.84), "Frame.010", ()),
            "Index.012": ("GeometryNodeInputIndex", (238.57, -535.23), "Frame.009", ()),
            "Index.014": ("GeometryNodeInputIndex", (449.91, -157.69), "Frame.015", ()),
            "Index.015": ("GeometryNodeInputIndex", (994.71, -1188.87), None, ()),
            "Index.016": ("GeometryNodeInputIndex", (30.16, -134.16), "Frame.017", ()),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (230.35, -118.65), "Frame.016", (("Geometry", "Reroute.049", "Output"), ("Geometry", "Reroute.050", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (2326.63, -54.18), None, (("Geometry", "Group.002", "Output"), ("Geometry", "Switch.019", "Output"), )),
            "Math.008": ("ShaderNodeMath", (664.55, -69.07), "Frame.009", (("Value", "Index.008", "Index"), )),
            "Math.017": ("ShaderNodeMath", (743.04, -613.89), "Frame.009", (("Value", "Index.009", "Index"), )),
            "Math.018": ("ShaderNodeMath", (1086.08, -520.94), "Frame.009", (("Value", "Math.021", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.019": ("ShaderNodeMath", (1079.21, -691.43), "Frame.009", (("Value", "Math.020", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.020": ("ShaderNodeMath", (907.71, -698.24), "Frame.009", (("Value", "Math.017", "Value"), )),
            "Math.021": ("ShaderNodeMath", (914.5, -543.01), "Frame.009", (("Value", "Math.017", "Value"), )),
            "Math.022": ("ShaderNodeMath", (611.7, -259.36), "Frame.010", (("Value", "Index.011", "Index"), )),
            "Math.023": ("ShaderNodeMath", (819.69, -246.62), "Frame.010", (("Value", "Math.022", "Value"), )),
            "Math.024": ("ShaderNodeMath", (822.33, -420.75), "Frame.010", (("Value", "Math.022", "Value"), )),
            "Math.025": ("ShaderNodeMath", (386.14, -595.18), "Frame.010", (("Value", "Math.026", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Math.026": ("ShaderNodeMath", (197.23, -535.87), "Frame.010", (("Value", "Index.011", "Index"), )),
            "Math.027": ("ShaderNodeMath", (815.05, -827.21), "Frame.010", (("Value", "Index.010", "Index"), )),
            "Math.032": ("ShaderNodeMath", (1222.83, -1396.55), None, (("Value", "Math.033", "Value"), ("Value#1", "Index.015", "Index"), )),
            "Math.033": ("ShaderNodeMath", (1042.13, -1477.74), None, (("Value", "Reroute.025", "Output"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (241.16, -416.57), "Frame.009", (("Mesh", "Group Input.004", "Geometry"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (827.82, -970.97), None, (("Mesh", "Group Input.007", "Geometry"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (214.1, -393.72), "Frame.015", (("Object", "Self Object.001", "Self Object"), )),
            "Position.004": ("GeometryNodeInputPosition", (1134.82, -422.39), "Frame.009", ()),
            "Position.005": ("GeometryNodeInputPosition", (425.65, -162.44), "Frame.010", ()),
            "Position.007": ("GeometryNodeInputPosition", (30.17, -303.65), "Frame.015", ()),
            "Position.008": ("GeometryNodeInputPosition", (1002.17, -1117.02), None, ()),
            "Reroute.020": ("NodeReroute", (1267.39, -403.93), "Frame.009", (("Input", "Reroute.029", "Output"), )),
            "Reroute.025": ("NodeReroute", (2181.7, -964.98), "Frame.009", (("Input", "Domain Size.003", "Point Count"), )),
            "Reroute.026": ("NodeReroute", (226.9, -211.17), "Frame.010", (("Input", "Group.005", "Output"), )),
            "Reroute.029": ("NodeReroute", (647.68, -457.23), "Frame.009", (("Input", "Delete Geometry.001", "Geometry"), )),
            "Reroute.030": ("NodeReroute", (-2353.9, -240.05), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.031": ("NodeReroute", (-3228.73, -848.03), None, (("Input", "Group", "Normal"), )),
            "Reroute.032": ("NodeReroute", (-2745.7, -276.27), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.033": ("NodeReroute", (-3214.53, -813.76), None, (("Input", "Group", "Offset"), )),
            "Reroute.034": ("NodeReroute", (-1505.41, -262.91), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.035": ("NodeReroute", (-1517.28, -228.28), None, (("Input", "Reroute.040", "Output"), )),
            "Reroute.036": ("NodeReroute", (-13.4, 277.17), None, (("Input", "Group Input.006", "Bezier/Poly"), )),
            "Reroute.037": ("NodeReroute", (-1892.34, 350.54), None, (("Input", "Reroute.047", "Output"), )),
            "Reroute.040": ("NodeReroute", (-2349.94, -210.31), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.041": ("NodeReroute", (35.21, -311.84), "Frame.013", (("Input", "Set Spline Type.003", "Curve"), )),
            "Reroute.042": ("NodeReroute", (204.21, -340.67), "Frame.013", (("Input", "Reroute.040", "Output"), )),
            "Reroute.043": ("NodeReroute", (238.15, -352.26), "Frame.013", (("Input", "Reroute.030", "Output"), )),
            "Reroute.047": ("NodeReroute", (-2535.94, -95.81), None, (("Input", "Boolean Math.007", "Boolean"), )),
            "Reroute.048": ("NodeReroute", (35.21, -213.68), "Frame.011", (("Input", "Group.003", "Geometry"), )),
            "Reroute.049": ("NodeReroute", (191.23, -120.35), "Frame.016", (("Input", "Curve to Mesh.001", "Mesh"), )),
            "Reroute.050": ("NodeReroute", (202.33, -340.65), "Frame.016", (("Input", "Switch.020", "Output"), )),
            "Reroute.051": ("NodeReroute", (66.24, -339.45), "Frame.017", (("Input", "Reroute.032", "Output"), )),
            "Reroute.052": ("NodeReroute", (354.74, -57.11), "Frame.017", (("Input", "Reroute.047", "Output"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (471.14, -281.51), "Frame.015", (("Rotation", "Object Info.001", "Rotation"), ("Vector", "Vector Math.018", "Vector"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (1356.33, -204.27), "Frame.009", (("Geometry", "Reroute.020", "Output"), ("Index", "Math.018", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1514.87, -304.11), "Frame.009", (("Geometry", "Reroute.020", "Output"), ("Index", "Math.019", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (610.75, -427.04), "Frame.010", (("Geometry", "Reroute.026", "Output"), ("Index", "Math.025", "Value"), ("Value", "Curve Handle Positions.001", "Right"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (618.65, -50.19), "Frame.010", (("Geometry", "Reroute.026", "Output"), ("Index", "Index.011", "Index"), ("Value", "Position.005", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (605.23, -625.95), "Frame.010", (("Geometry", "Reroute.026", "Output"), ("Index", "Math.025", "Value"), ("Value", "Curve Handle Positions.001", "Left"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (1202.88, -938.55), None, (("Geometry", "Curve to Mesh.002", "Mesh"), ("Index", "Index.015", "Index"), ("Value", "Position.008", "Position"), )),
            "Self Object.001": ("GeometryNodeSelfObject", (56.28, -512.5), "Frame.015", ()),
            "Set Handle Positions.002": ("GeometryNodeSetCurveHandlePositions", (1515.79, -64.68), "Frame.009", (("Curve", "Set Spline Resolution.001", "Curve"), ("Position", "Sample Index.005", "Value"), )),
            "Set Handle Positions.003": ("GeometryNodeSetCurveHandlePositions", (1696.31, -160.08), "Frame.009", (("Curve", "Set Handle Positions.002", "Curve"), ("Position", "Sample Index.006", "Value"), )),
            "Set Material.002": ("GeometryNodeSetMaterial", (772.42, -117.55), "Frame.011", (("Geometry", "Flip Faces.001", "Mesh"), ("Material", "Group Input.005", "Material"), )),
            "Set Spline Resolution.001": ("GeometryNodeSetSplineResolution", (1354.33, -65.73), "Frame.009", (("Curve", "Set Spline Type.002", "Curve"), ("Resolution", "Group Input.004", "Resolution"), )),
            "Set Spline Type.002": ("GeometryNodeCurveSplineType", (1173.65, -68.49), "Frame.009", (("Curve", "Delete Geometry.003", "Geometry"), )),
            "Set Spline Type.003": ("GeometryNodeCurveSplineType", (1932.04, -438.94), "Frame.009", (("Curve", "Reroute.029", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (834.85, -55.96), "Frame.015", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Selection", "Compare.010", "Result"), ("Value", "Vector Math.017", "Vector"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (1226.45, -394.21), None, (("Geometry", "Store Named Attribute.005", "Geometry"), ("Value", "Sample Index.012", "Value"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (843.45, -113.07), "Frame.017", (("Geometry", "Store Named Attribute.009", "Geometry"), ("Selection", "Compare.011", "Result"), ("Value", "Switch.021", "Output"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (1041.72, -145.94), "Frame.017", (("Geometry", "Store Named Attribute.007", "Geometry"), ("Selection", "Boolean Math.005", "Boolean"), ("Value", "Reroute.035", "Output"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (660.83, -79.32), "Frame.017", (("Geometry", "Store Named Attribute.010", "Geometry"), ("Selection", "Compare.011", "Result"), ("Value", "Reroute.036", "Output"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (488.06, -77.62), "Frame.017", (("Geometry", "Group.007", "Output"), ("Selection", "Compare.011", "Result"), ("Value", "Reroute.051", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (1187.66, -248.26), "Frame.010", (("False", "Evaluate at Index.008", "Value"), ("Switch", "Compare.008", "Result"), ("True", "Evaluate at Index.006", "Value"), )),
            "Switch.011": ("GeometryNodeSwitch", (1194.37, -87.13), "Frame.010", (("False", "Switch.010", "Output"), ("Switch", "Compare.007", "Result"), ("True", "Evaluate at Index.007", "Value"), )),
            "Switch.014": ("GeometryNodeSwitch", (2150.15, -267.19), "Frame.009", (("False", "Set Handle Positions.003", "Curve"), ("Switch", "Group Input.004", "Bezier/Poly"), ("True", "Set Spline Type.003", "Curve"), )),
            "Switch.016": ("GeometryNodeSwitch", (767.01, -62.69), "Frame.013", (("False", "Transform Geometry.019", "Geometry"), ("Switch", "Reroute.037", "Output"), ("True", "Group.006", "Output"), )),
            "Switch.017": ("GeometryNodeSwitch", (198.58, -188.48), "Frame.015", (("False", "Switch.011", "Output"), ("Switch", "Reroute.036", "Output"), ("True", "Position.007", "Position"), )),
            "Switch.018": ("GeometryNodeSwitch", (385.76, -124.4), "Frame.011", (("False", "Fill Curve.001", "Mesh"), ("Switch", "Group Input.008", "Use as Trim Contour"), ("True", "Group.001", "Mesh"), )),
            "Switch.019": ("GeometryNodeSwitch", (422.52, -179.91), "Frame.016", (("False", "Reroute.050", "Output"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Join Geometry.002", "Geometry"), )),
            "Switch.020": ("GeometryNodeSwitch", (1464.67, -273.74), None, (("False", "Store Named Attribute.005", "Geometry"), ("Switch", "Group Input.006", "Use as Trim Contour"), ("True", "Store Named Attribute.006", "Geometry"), )),
            "Switch.021": ("GeometryNodeSwitch", (664.5, -275.82), "Frame.017", (("Switch", "Reroute.052", "Output"), )),
            "Switch.022": ("GeometryNodeSwitch", (1429.08, -1289.48), None, (("False", "Index.015", "Index"), ("True", "Math.032", "Value"), )),
            "Transform Geometry.019": ("GeometryNodeTransform", (570.92, -273.74), "Frame.013", (("Geometry", "Reroute.041", "Output"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (644.94, -278.14), "Frame.015", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Object Info.001", "Location"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (452.41, -244.76), "Frame.015", (("Vector", "Switch.017", "Output"), ("Vector#1", "Object Info.001", "Scale"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.005",
                "location": (447.96, -265.62),
                "parent": "Frame.011",
                "links": [
                    ("Flip Normal", "Flip Faces.001", "Selection"),
                    ("Material", "Set Material.002", "Material"),
                ],
            },
            {
                "name": "Group Input.006",
                "location": (-213.68, 416.36),
                "parent": None,
                "links": [
                    ("Bezier/Poly", "Reroute.036", "Input"),
                    ("Control Polygon", "Boolean Math.003", "Boolean"),
                    ("Use as Trim Contour", "Group.002", "Enable"),
                    ("Use as Trim Contour", "Switch.020", "Switch"),
                ],
            },
            {
                "name": "Group Input.007",
                "location": (639.85, -989.49),
                "parent": None,
                "links": [
                    ("Geometry", "Mesh to Curve.002", "Mesh"),
                ],
            },
            {
                "name": "Group Input.008",
                "location": (-3035.88, 118.57),
                "parent": None,
                "links": [
                    ("Density Max", "Group.001", "Density Max"),
                    ("Distance Min", "Group.001", "Distance Min"),
                    ("Orient", "Boolean Math.007", "Boolean"),
                    ("Use as Trim Contour", "Boolean Math.006", "Boolean"),
                    ("Use as Trim Contour", "Switch.018", "Switch"),
                ],
            },
        ]