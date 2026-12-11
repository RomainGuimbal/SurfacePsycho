from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateExtrusionSurface import SPEvaluateExtrusionSurface
from nodebpy_lib.SPExtrusionSurfaceInfo import SPExtrusionSurfaceInfo
from nodebpy_lib.SPLocalToGlobalDirection import SPLocalToGlobalDirection
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal


class SPSurfaceOfExtrusionMeshing(CustomGeometryGroup):
    _name = "SP - Surface of Extrusion Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_surface_of_extrusion_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        control_geometry = tree.inputs.boolean("Control Geometry", False)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
        with tree.inputs.panel("Advanced", default_closed=True):
            force_v_density = tree.inputs.boolean("Force V Density", False, description="Keep V resolution even if not trimmed")
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").props(width=114.89).o.attribute)
        sp_extrusion_surface_info = SPExtrusionSurfaceInfo(Input=separate_geometry.o.inverted, Clamped=clamped, Cyclic=cyclic).props(width=200.0)
        reroute = g.Reroute(input=separate_geometry.o.selection).props(width=9.5)
        with g.Frame("Is empty mesh"):
            domain_size = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = (domain_size.o.point_count > 0).props(label="Greater Than 0", hide=True)
        reroute_1 = g.Reroute(input=(trim_contour & compare).props(hide=True)).props(label="Is Trimmed", width=9.5)
        separate_bundle = g.SeparateBundle(sp_extrusion_surface_info.o.segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        switch = (force_v_density | reroute_1).switch.integer(1, g.Reroute(input=resolution_v).props(width=9.5)).props(width=100.0)
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": reroute_1, "Res U": g.Reroute(input=resolution_u).props(width=9.5), "Res V": switch, "Trim Contour": reroute, "Min U": min_parameter.output, "Max U": max_parameter.output}).props(width=226.77)
        with g.Frame("Viewers"):
            join_geometry = g.JoinGeometry((separate_geometry.o.inverted, sp_uv_space_mesh.o.uv_cp))
            join_geometry_1 = g.JoinGeometry((join_geometry, g.MeshToPoints(mesh=join_geometry, radius=0.0), sp_uv_space_mesh.o.uv_meshed_contour))
            store_named_attribute = g.StoreNamedAttribute.point.boolean(join_geometry_1, name="Control Poly", value=True).props(width=140.0)
            switch_1 = control_geometry.switch.geometry(true=store_named_attribute)
        sp_evaluate_extrusion_surface = SPEvaluateExtrusionSurface(**{"Segment CP": sp_extrusion_surface_info}, Offset=sp_extrusion_surface_info.o.extrusion, **{"UV Mesh": (sp_uv_space_mesh >> g.SetShadeSmooth.face()).props(hide=True), "Flip faces": g.Reroute(input=flip_normals).props(width=9.5), "Segment Info": sp_extrusion_surface_info.o.segment_info}).props(width=278.58)
        with g.Frame("Extrusion Attributes"):
            index = g.Index().props(hide=True)
            compare_1 = g.Compare.integer.equal(g.Index().props(hide=True), 0).props(hide=True)
            named_attribute = g.NamedAttribute.float("Weight").props(hide=True)
            boolean_math = ((~named_attribute.o.exists).props(hide=True) | g.Compare.float.equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True)).props(hide=True)
            reroute_2 = g.Reroute(input=sp_extrusion_surface_info.o.segment_cvs).props(width=9.5)
            domain_size_1 = g.DomainSize(reroute_2).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_2 = g.DomainSize(reroute_2).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_2 = (g.Index() < domain_size_2.o.point_count).props(width=124.93, hide=True)
            sp_local_to_global_direction = SPLocalToGlobalDirection(Vector=sp_extrusion_surface_info.o.extrusion).props(width=242.67)
            sample_index = g.SampleIndex.point.vector(reroute_2, g.Position().props(hide=True), index).props(hide=True)
            sample_index_1 = g.SampleIndex.point.float(reroute_2, boolean_math.switch.float(named_attribute.o.attribute, 1.0).props(hide=True), index).props(hide=True)
            reroute_3 = g.Reroute(input=sp_evaluate_extrusion_surface.o.periodic).props(width=9.5)
            reroute_4 = g.Reroute(input=sp_evaluate_extrusion_surface.o.clamped).props(width=9.5)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_extrusion_surface_info}, Clamped=reroute_4, **{"On Closed Wire": reroute_3}).props(width=180.0)
            separate_bundle_1 = g.SeparateBundle(sp_segment_info)
            separate_bundle_1.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
            degree = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_1.items.float("Knot", structure_type="FIELD")
            separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
            store_named_attribute_1 = (((((((((sp_evaluate_extrusion_surface >> g.StoreNamedAttribute.point.vector(selection=compare_2, name="CP_extrusion", value=SPLocalToGlobal(Vector=sample_index))).props(width=140.0) >> g.StoreNamedAttribute.point.float(selection=compare_2, name="weight_extrusion", value=sample_index_1)).props(width=140.0) >> g.StoreNamedAttribute.point.vector(name="dir_extrusion", value=sp_local_to_global_direction)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=(g.Index() < 2).props(width=166.34, hide=True), name="clamped_periodic_extrusion", value=g.IndexSwitch.boolean(g.Index(), (reroute_4, reroute_3)))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="p_count_extrusion", value=domain_size_1.o.point_count)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="type_extrusion", value=segment_type.output)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="degree_extrusion", value=degree.output)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="knot_extrusion")).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="mult_extrusion")).props(width=140.0)
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=store_named_attribute_1, Attributes=sp_uv_space_mesh.o.attributes).props(width=256.84)
        separate_geometry_1 = (
            g.Reroute(input=reroute_1.o.output).props(width=9.5).o.output.switch.geometry(store_named_attribute_1, sp_store_uv_space_trim_contour)
            >> g.SeparateGeometry.point(selection=g.NamedAttribute.boolean("Contour Samples").props(width=245.36).o.attribute)
        )
        material_pass_through = MaterialPassThrough(**{"Geom To paint": separate_geometry_1.o.inverted, "Painted Geom": geometry})
        join_geometry_2 = g.JoinGeometry((material_pass_through, switch_1))

        join_geometry_2 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (364.13, -823.41), None, (("Boolean", "Group Input", "Trim Contour"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (578.11, -706.26), None, (("Boolean", "Group Input", "Force V Density"), ("Boolean#1", "Reroute.001", "Output"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (181.76, -363.63), "Frame.001", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (32.03, -365.62), "Frame.001", (("Boolean", "Named Attribute.002", "Exists"), )),
            "Compare": ("FunctionNodeCompare", (195.06, -82.6), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (933.35, -452.84), "Frame.001", (("A", "Index.005", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (1185.36, -683.86), "Frame.001", (("A", "Index.003", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (180.17, -405.76), "Frame.001", (("A", "Named Attribute.002", "Attribute"), )),
            "Compare.005": ("FunctionNodeCompare", (293.09, -649.84), "Frame.001", (("A", "Index.004", "Index"), ("B", "Domain Size.002", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.17, -56.06), "Frame.002", (("Geometry", "Reroute.002", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1030.0, -576.17), "Frame.001", (("Geometry", "Reroute.005", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (133.48, -677.49), "Frame.001", (("Geometry", "Reroute.005", "Output"), )),
            "Frame.001": ("NodeFrame", (2219.82, 411.8), None, ()),
            "Frame.002": ("NodeFrame", (-41.82, -752.91), None, ()),
            "Frame.007": ("NodeFrame", (1924.41, 1044.98), None, ()),
            "Group": ("GeometryNodeGroup", (5185.43, 422.93), None, (("Geom To paint", "Separate Geometry.002", "Inverted"), ("Painted Geom", "Group Input.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-719.8, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (5558.82, 465.89), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (284.54, 156.43), None, (("Clamped", "Group Input", "Clamped"), ("Cyclic", "Group Input", "Cyclic"), ("Input", "Separate Geometry", "Inverted"), )),
            "Group.002": ("GeometryNodeGroup", (1205.19, -451.46), None, (("Grid or Trim", "Reroute.001", "Output"), ("Max U", "Separate Bundle", "Max Parameter"), ("Min U", "Separate Bundle", "Min Parameter"), ("Res U", "Reroute.006", "Output"), ("Res V", "Switch.004", "Output"), ("Trim Contour", "Reroute.002", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (1848.22, 413.23), None, (("Flip faces", "Reroute.010", "Output"), ("Offset", "Group.001", "Extrusion"), ("Segment CP", "Group.001", "Segment CVs"), ("Segment Info", "Group.001", "Segment Info"), ("UV Mesh", "Set Shade Smooth", "Mesh"), )),
            "Group.007": ("GeometryNodeGroup", (752.25, -709.06), "Frame.001", (("Clamped", "Reroute.004", "Output"), ("On Closed Wire", "Reroute.003", "Output"), ("Segment CP", "Group.001", "Segment CVs"), )),
            "Group.014": ("GeometryNodeGroup", (4423.02, -693.34), None, (("Attributes", "Group.002", "Attributes"), ("Geometry", "Store Named Attribute.006", "Geometry"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (763.43, -493.97), "Frame.001", (("0", "Reroute.004", "Output"), ("1", "Reroute.003", "Output"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (584.03, -577.63), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (177.54, -277.37), "Frame.001", ()),
            "Index.003": ("GeometryNodeInputIndex", (1182.25, -649.16), "Frame.001", ()),
            "Index.004": ("GeometryNodeInputIndex", (131.55, -604.28), "Frame.001", ()),
            "Index.005": ("GeometryNodeInputIndex", (759.69, -435.29), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5390.37, 492.31), None, (("Geometry", "Group", "Output"), ("Geometry", "Switch.001", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (352.58, -93.49), "Frame.007", (("Geometry", "Group.002", "UV Meshed Contour"), ("Geometry", "Join Geometry.003", "Geometry"), ("Geometry", "Mesh to Points", "Points"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (30.32, -69.91), "Frame.007", (("Geometry", "Group.002", "UV CP"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (178.72, -133.77), "Frame.007", (("Mesh", "Join Geometry.003", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-438.07, 227.87), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (4610.1, 544.99), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (29.66, -404.65), "Frame.001", ()),
            "Position.001": ("GeometryNodeInputPosition", (178.39, -240.39), "Frame.001", ()),
            "Reroute": ("NodeReroute", (3357.51, -913.64), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (549.45, -909.65), None, (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.002": ("NodeReroute", (-111.5, -625.16), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.003": ("NodeReroute", (516.85, -830.06), "Frame.001", (("Input", "Group.004", "Periodic"), )),
            "Reroute.004": ("NodeReroute", (520.46, -811.94), "Frame.001", (("Input", "Group.004", "Clamped"), )),
            "Reroute.005": ("NodeReroute", (120.13, -540.56), "Frame.001", (("Input", "Group.001", "Segment CVs"), )),
            "Reroute.006": ("NodeReroute", (543.32, -531.86), None, (("Input", "Group Input", "Resolution U"), )),
            "Reroute.008": ("NodeReroute", (534.43, -551.95), None, (("Input", "Group Input", "Resolution V"), )),
            "Reroute.010": ("NodeReroute", (884.66, 516.93), None, (("Input", "Group Input", "Flip Normals"), )),
            "SP - Local to Global.002": ("GeometryNodeGroup", (533.99, -211.78), "Frame.001", (("Vector", "Sample Index.002", "Value"), )),
            "SP - Local to Global.003": ("GeometryNodeGroup", (722.94, -312.4), "Frame.001", (("Vector", "Group.001", "Extrusion"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (364.63, -236.1), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (367.4, -323.97), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), ("Value", "Switch.003", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (956.74, -361.19), None, (("Bundle", "Group.001", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (1013.15, -748.63), "Frame.001", (("Bundle", "Group.007", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-288.5, 338.78), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (4949.22, 503.61), None, (("Geometry", "Switch.002", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (1611.16, 133.96), None, (("Mesh", "Group.002", "UV Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1031.45, -227.49), "Frame.001", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Value", "SP - Local to Global.003", "Vector"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (708.28, -55.81), "Frame.001", (("Geometry", "Group.004", "Geometry"), ("Selection", "Compare.005", "Result"), ("Value", "SP - Local to Global.002", "Vector"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1510.03, -572.39), "Frame.001", (("Geometry", "Store Named Attribute.010", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Separate Bundle.001", "Segment Type"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (1668.41, -666.51), "Frame.001", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Separate Bundle.001", "Degree"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1832.81, -748.91), "Frame.001", (("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (1991.13, -824.3), "Frame.001", (("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (523.62, -55.93), "Frame.007", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (871.14, -125.19), "Frame.001", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Selection", "Compare.005", "Result"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (1192.7, -351.21), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Index Switch.001", "Output"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (1351.95, -463.51), "Frame.001", (("Geometry", "Store Named Attribute.009", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Domain Size.001", "Point Count"), )),
            "Switch.001": ("GeometryNodeSwitch", (717.98, -179.0), "Frame.007", (("Switch", "Group Input", "Control Geometry"), ("True", "Store Named Attribute.007", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (4714.14, -508.91), None, (("False", "Store Named Attribute.006", "Geometry"), ("Switch", "Reroute", "Output"), ("True", "Group.014", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (177.07, -324.71), "Frame.001", (("False", "Named Attribute.002", "Attribute"), ("Switch", "Boolean Math.002", "Boolean"), )),
            "Switch.004": ("GeometryNodeSwitch", (777.66, -606.71), None, (("Switch", "Boolean Math.001", "Boolean"), ("True", "Reroute.008", "Output"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (4966.63, 294.93),
                "parent": None,
                "links": [
                    ("Geometry", "Group", "Painted Geom"),
                ],
            },
        ]