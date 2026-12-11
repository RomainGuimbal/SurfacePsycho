import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateRevolutionSurface import SPEvaluateRevolutionSurface
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.SPUVSpaceMesh import SPUVSpaceMesh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal


class SPSurfaceOfRevolutionMeshing(CustomGeometryGroup):
    _name = "SP - Surface of Revolution Meshing"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_surface_of_revolution_meshing", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=2, max_value=1000)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2, max_value=1000)
        control_geometry = tree.inputs.boolean("Control Geometry", False)
        flip_normals = tree.inputs.boolean("Flip Normals", False, hide_value=True, structure_type="SINGLE", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True)
        with tree.inputs.panel("Trim Contour", default_closed=True):
            trim_contour = tree.inputs.boolean("Trim Contour", True, is_panel_toggle=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").props(width=197.55).o.attribute)
        with g.Frame():
            edge_vertices = g.EdgeVertices()
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(separate_geometry.o.inverted).props(hide=True)).props(hide=True)
            separate_geometry_1 = g.SeparateGeometry.edge(curve_to_mesh, g.Compare.integer.equal(g.Index(), 0))
            sample_index = g.SampleIndex.edge.vector(separate_geometry_1.o.selection, g.Position()).props(hide=True)
            sample_index_1 = g.SampleIndex.edge.vector(separate_geometry_1.o.selection, (edge_vertices.o.position_1 - edge_vertices.o.position_2).props(hide=True)).props(hide=True)
        reroute = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_1 = g.Reroute(input=(domain_size.o.point_count > 0) & trim_contour).props(label="Is Trimmed", width=19.0)
        sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": separate_geometry_1.o.inverted}).props(width=210.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": separate_geometry_1.o.inverted}, Clamped=clamped, **{"On Closed Wire": sp_is_wire_closed}).props(width=210.0)
        reroute_2 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        separate_bundle = g.SeparateBundle(sp_segment_info)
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
        sp_uv_space_mesh = SPUVSpaceMesh(**{"Grid or Trim": reroute_1, "Res U": resolution_u, "Res V": resolution_v, "Trim Contour": reroute, "Min U": -math.pi, "Max U": math.pi, "Min V": min_parameter.output, "Max V": max_parameter.output}).props(width=226.77)
        with g.Frame("Viewers"):
            join_geometry = g.JoinGeometry((sp_uv_space_mesh.o.uv_cp, sp_uv_space_mesh.o.uv_meshed_contour, curve_to_mesh))
            store_named_attribute = g.StoreNamedAttribute.point.boolean(join_geometry, name="Control Poly", value=True).props(width=140.0)
            switch = control_geometry.switch.geometry(true=store_named_attribute)
        set_shade_smooth = sp_uv_space_mesh >> g.SetShadeSmooth.face()
        reroute_3 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=separate_geometry_1.o.inverted).props(width=19.0)
            sp_evaluate_revolution_surface = SPEvaluateRevolutionSurface(**{"Segment CP": reroute_4, "UV Mesh": set_shade_smooth, "Flip Normals": flip_normals, "Segment Info": sp_segment_info}, Origin=reroute_2, Direction=reroute_3).props(width=215.27)
        with g.Frame("Revolution attributes"):
            index = g.Index()
            compare = (index < 2).props(hide=True)
            index_1 = g.Index().props(hide=True)
            compare_1 = g.Compare.integer.equal(g.Index().props(hide=True), 0).props(hide=True)
            named_attribute = g.NamedAttribute.float("Weight").props(hide=True)
            boolean_math = ((~named_attribute.o.exists).props(hide=True) | g.Compare.float.equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True)).props(hide=True)
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_5).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_2 = g.DomainSize(reroute_5).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_2 = g.Index() < domain_size_2.o.point_count
            sample_index_2 = g.SampleIndex.point.vector(reroute_5, g.Position().props(hide=True), index_1).props(hide=True)
            separate_bundle_1 = g.SeparateBundle(sp_segment_info)
            separate_bundle_1.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
            degree = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_1.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
            multiplicity = separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
            clamped_1 = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
            cyclic = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
            sample_index_3 = g.SampleIndex.point.float(reroute_5, boolean_math.switch.float(named_attribute.o.attribute, 1.0).props(hide=True), index_1).props(hide=True)
            rotate_vector = g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output.rotate(g.ObjectInfo(g.SelfObject().props(hide=True)).props(hide=True).o.rotation)
            index_switch = g.IndexSwitch.vector(index, (SPLocalToGlobal(Vector=g.Reroute(input=reroute_2.o.output).props(width=19.0)), rotate_vector))
            store_named_attribute_1 = (((((((((sp_evaluate_revolution_surface >> g.StoreNamedAttribute.point.vector(selection=compare_2, name="CP_revolution", value=SPLocalToGlobal(Vector=sample_index_2))).props(width=140.0) >> g.StoreNamedAttribute.point.float(selection=compare_2, name="weight_revolution", value=sample_index_3)).props(width=140.0) >> g.StoreNamedAttribute.point.vector(selection=compare, name="axis1_revolution", value=index_switch)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=compare, name="clamped_periodic_revolution", value=g.IndexSwitch.boolean(index, (clamped_1.output, cyclic.output)))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="p_count_revolution", value=domain_size_1.o.point_count)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="type_revolution", value=segment_type.output)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="degree_revolution", value=degree.output)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="knot_revolution", value=unique_knot.output)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="mult_revolution", value=multiplicity.output)).props(width=140.0)
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=store_named_attribute_1, Attributes=sp_uv_space_mesh.o.attributes).props(width=256.84)
        separate_geometry_2 = (
            reroute_1.o.output.switch.geometry(store_named_attribute_1, sp_store_uv_space_trim_contour)
            >> g.SeparateGeometry.point(selection=g.NamedAttribute.boolean("Contour Samples").props(width=126.8).o.attribute)
        )
        material_pass_through = MaterialPassThrough(**{"Geom To paint": separate_geometry_2.o.inverted, "Painted Geom": geometry})
        join_geometry_1 = g.JoinGeometry((material_pass_through, switch))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (132.54, 183.12), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Trim Contour"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (182.24, -278.51), "Frame.001", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (32.51, -280.5), "Frame.001", (("Boolean", "Named Attribute.002", "Exists"), )),
            "Compare": ("FunctionNodeCompare", (-43.44, 201.21), None, (("A", "Domain Size", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (190.02, -165.68), "Frame", (("A", "Index", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (666.59, -312.84), "Frame.001", (("A", "Index.001", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (1183.88, -684.31), "Frame.001", (("A", "Index.003", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (180.65, -320.64), "Frame.001", (("A", "Named Attribute.002", "Attribute"), )),
            "Compare.005": ("FunctionNodeCompare", (279.07, -588.26), "Frame.001", (("A", "Index.004", "Index"), ("B", "Domain Size.002", "Point Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (167.62, -104.06), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-215.05, 192.45), None, (("Geometry", "Reroute.002", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1031.21, -548.36), "Frame.001", (("Geometry", "Reroute.005", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (99.52, -650.9), "Frame.001", (("Geometry", "Reroute.005", "Output"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (351.41, -277.41), "Frame", ()),
            "Frame": ("NodeFrame", (-220.76, 841.44), None, ()),
            "Frame.001": ("NodeFrame", (1948.76, 394.33), None, ()),
            "Frame.002": ("NodeFrame", (1500.73, 582.76), None, ()),
            "Frame.007": ("NodeFrame", (2292.88, 1038.74), None, ()),
            "Group": ("GeometryNodeGroup", (5554.27, 257.37), None, (("Geom To paint", "Separate Geometry.002", "Inverted"), ("Painted Geom", "Group Input.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1135.55, 241.25), None, ()),
            "Group Output": ("NodeGroupOutput", (5967.32, 264.56), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1095.4, -587.61), None, (("Grid or Trim", "Reroute.001", "Output"), ("Max V", "Separate Bundle.001", "Max Parameter"), ("Min V", "Separate Bundle.001", "Min Parameter"), ("Res U", "Group Input", "Resolution U"), ("Res V", "Group Input", "Resolution V"), ("Trim Contour", "Reroute.002", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (163.08, -50.07), "Frame.002", (("Direction", "Reroute.006", "Output"), ("Flip Normals", "Group Input", "Flip Normals"), ("Origin", "Reroute.003", "Output"), ("Segment CP", "Reroute.004", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), ("UV Mesh", "Set Shade Smooth", "Mesh"), )),
            "Group.014": ("GeometryNodeGroup", (4220.0, -600.0), None, (("Attributes", "Group.002", "Attributes"), ("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (30.22, -225.54), "Frame", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (673.78, -345.47), "Frame.001", (("0", "SP - Local to Global.001", "Vector"), ("1", "Rotate Vector", "Vector"), ("Index", "Index.001", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (673.85, -519.49), "Frame.001", (("0", "Separate Bundle", "Clamped"), ("1", "Separate Bundle", "Cyclic"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (467.99, -491.35), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (178.02, -192.25), "Frame.001", ()),
            "Index.003": ("GeometryNodeInputIndex", (1181.44, -639.52), "Frame.001", ()),
            "Index.004": ("GeometryNodeInputIndex", (97.59, -577.69), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5769.27, 349.2), None, (("Geometry", "Group", "Output"), ("Geometry", "Switch", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (30.05, -36.16), "Frame.007", (("Geometry", "Curve to Mesh", "Mesh"), ("Geometry", "Group.002", "UV CP"), ("Geometry", "Group.002", "UV Meshed Contour"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (157.7, -54.39), "Frame", (("Mesh", "Separate Geometry", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-910.19, 413.94), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (4703.14, 438.55), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (30.14, -319.53), "Frame.001", ()),
            "Object Info": ("GeometryNodeObjectInfo", (290.58, -493.94), "Frame.001", (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (527.8, -293.9), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (178.87, -155.27), "Frame.001", ()),
            "Reroute.001": ("NodeReroute", (337.83, 146.67), None, (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.002": ("NodeReroute", (-380.92, 121.92), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.003": ("NodeReroute", (1223.06, 321.37), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.004": ("NodeReroute", (35.21, -133.64), "Frame.002", (("Input", "Separate Geometry.001", "Inverted"), )),
            "Reroute.005": ("NodeReroute", (314.76, -126.45), "Frame.001", (("Input", "Reroute.004", "Output"), )),
            "Reroute.006": ("NodeReroute", (1209.14, 281.21), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.007": ("NodeReroute", (133.69, -438.71), "Frame.001", (("Input", "Reroute.006", "Output"), )),
            "Reroute.008": ("NodeReroute", (138.95, -398.19), "Frame.001", (("Input", "Reroute.003", "Output"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (468.02, -405.93), "Frame.001", (("Rotation", "Object Info", "Rotation"), ("Vector", "Reroute.007", "Output"), )),
            "SP - Local to Global.001": ("GeometryNodeGroup", (466.88, -296.06), "Frame.001", (("Vector", "Reroute.008", "Output"), )),
            "SP - Local to Global.002": ("GeometryNodeGroup", (534.47, -126.66), "Frame.001", (("Vector", "Sample Index.002", "Value"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (600.86, 69.92), None, (("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "SP - Segment Info.001", "Is Closed"), ("Segment CP", "Separate Geometry.001", "Inverted"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (315.11, -137.35), None, (("Wire Control Geom", "Separate Geometry.001", "Inverted"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (726.55, -315.76), "Frame", (("Geometry", "Separate Geometry.001", "Selection"), ("Value", "Vector Math.001", "Vector"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (727.56, -267.99), "Frame", (("Geometry", "Separate Geometry.001", "Selection"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (365.11, -150.98), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (367.88, -238.85), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), ("Value", "Switch.002", "Output"), )),
            "Self Object": ("GeometryNodeSelfObject", (289.14, -539.15), "Frame.001", ()),
            "Separate Bundle": ("NodeSeparateBundle", (456.85, -658.0), "Frame.001", (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (851.23, -847.33), None, (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-645.53, 367.77), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (390.05, -86.79), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (4931.8, 348.19), None, (("Geometry", "Switch.001", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (1446.19, -2.59), None, (("Mesh", "Group.002", "UV Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1024.57, -229.74), "Frame.001", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Index Switch", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (706.81, -56.26), "Frame.001", (("Geometry", "Group.004", "Geometry"), ("Selection", "Compare.005", "Result"), ("Value", "SP - Local to Global.002", "Vector"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1508.56, -572.84), "Frame.001", (("Geometry", "Store Named Attribute.009", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Separate Bundle", "Segment Type"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1666.93, -666.96), "Frame.001", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Separate Bundle", "Degree"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (1831.33, -749.36), "Frame.001", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Separate Bundle", "Unique Knot"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1989.65, -824.75), "Frame.001", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Separate Bundle", "Multiplicity"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (869.66, -125.64), "Frame.001", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Compare.005", "Result"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (203.6, -58.58), "Frame.007", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (1191.22, -351.67), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Index Switch.001", "Output"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (1350.47, -463.96), "Frame.001", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Domain Size.001", "Point Count"), )),
            "Switch": ("GeometryNodeSwitch", (397.96, -181.66), "Frame.007", (("Switch", "Group Input", "Control Geometry"), ("True", "Store Named Attribute.007", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (4723.35, 272.18), None, (("False", "Store Named Attribute.005", "Geometry"), ("Switch", "Reroute.001", "Output"), ("True", "Group.014", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (177.55, -239.59), "Frame.001", (("False", "Named Attribute.002", "Attribute"), ("Switch", "Boolean Math.002", "Boolean"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (534.27, -353.13), "Frame", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (4946.34, 185.91),
                "parent": None,
                "links": [
                    ("Geometry", "Group", "Painted Geom"),
                ],
            },
        ]