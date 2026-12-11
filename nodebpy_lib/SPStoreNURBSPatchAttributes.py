from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPStoreNURBSPatchAttributes(CustomGeometryGroup):
    _name = "SP - Store NURBS Patch Attributes"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_store_nurbs_patch_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geom_info = tree.inputs.bundle("Geom Info")
        has_trim = tree.inputs.boolean("Has Trim", False)
        flipped_normals = tree.inputs.boolean("Flipped Normals", False, structure_type="SINGLE", force_non_field=True)
        trim_contour_count = tree.inputs.integer("Trim Contour Count", 0)
        knot_u = tree.inputs.float("Knot U", 0.0)
        multiplicity_u = tree.inputs.integer("Multiplicity U", 0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        multiplicity_v = tree.inputs.integer("Multiplicity V", 0)
        contour_attributes = tree.inputs.bundle("Contour Attributes")
        geometry_1 = tree.outputs.geometry("Geometry")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.bundle(geom_info, "grid_info")
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u = separate_bundle.items.integer("Degree U")
        degree_v = separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        v_count = separate_bundle.items.integer("V Count")
        clamped_u = separate_bundle.items.boolean("Clamped U")
        clamped_v = separate_bundle.items.boolean("Clamped V")
        cyclic_u = separate_bundle.items.boolean("Cyclic U")
        cyclic_v = separate_bundle.items.boolean("Cyclic V")
        reroute = g.Reroute(input=grid.output).props(width=19.0)
        separate_bundle_1 = g.SeparateBundle(contour_attributes)
        knot_support = separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_1.items.integer("Segment Type", structure_type="FIELD")
        separate_bundle_1.items.integer("Segment Point Count", structure_type="FIELD")
        separate_bundle_1.items.integer("Segment Degree", structure_type="FIELD")
        separate_bundle_1.items.boolean("Clamped", structure_type="FIELD")
        separate_bundle_1.items.boolean("Cyclic", structure_type="FIELD")
        separate_bundle_1.items.geometry("CP", structure_type="SINGLE")
        separate_bundle_1.items.boolean("CP Exists", structure_type="FIELD")
        separate_bundle_1.items.float("CP Weight", structure_type="FIELD")
        separate_bundle_1.items.integer("CP Wire", structure_type="FIELD")
        separate_bundle_1.items.integer("Segment Count per Wire", structure_type="FIELD")
        separate_bundle_1.items.boolean("Closed Wire", structure_type="FIELD")
        with g.Frame("Add missing support"):
            reroute_1 = g.Reroute(input=geometry).props(width=19.0)
            domain_size = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 = g.DomainSize(grid.output).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_2 = (knot_support.output >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = domain_size_1.o.point_count.max(trim_contour_count).props(hide=True).max(domain_size_2.o.point_count).props(hide=True)
            points = g.Points((integer_math - domain_size.o.point_count).props(hide=True).max(0).props(hide=True)).props(hide=True)
            join_geometry = g.JoinGeometry((reroute_1, g.PointsToVertices(points).props(hide=True)))
        with g.Frame():
            object_info = g.ObjectInfo(g.SelfObject()).props(hide_inputs=["As Instance"], hide_outputs=["Location", "Rotation", "Scale", "Geometry"])
            sample_index = g.SampleIndex.point.vector(grid.output, g.Position().o.position.transform(object_info.o.transform), g.Index()).props(hide=True)
            store_named_attribute = (join_geometry >> g.StoreNamedAttribute.point.vector(name="CP_NURBS_surf", value=sample_index)).props(width=225.32)
        with g.Frame():
            index = g.Index()
            store_named_attribute_1 = (store_named_attribute >> g.StoreNamedAttribute.point.integer(selection=index < 2, name="Degrees", value=g.IndexSwitch.integer(index, (degree_u.output, degree_v.output)))).props(width=225.32)
        with g.Frame():
            index_1 = g.Index()
            store_named_attribute_2 = (store_named_attribute_1 >> g.StoreNamedAttribute.point.integer(selection=index_1 < 2, name="CP_count", value=g.IndexSwitch.integer(index_1, (u_count.output, v_count.output)))).props(width=225.32)
        with g.Frame():
            index_2 = g.Index()
            store_named_attribute_3 = (store_named_attribute_2 >> g.StoreNamedAttribute.point.boolean(selection=index_2 < 2, name="IsClamped", value=g.IndexSwitch.boolean(index_2, (clamped_u.output, clamped_v.output)))).props(width=140.0)
        with g.Frame():
            index_3 = g.Index()
            store_named_attribute_4 = (store_named_attribute_3 >> g.StoreNamedAttribute.point.boolean(selection=index_3 < 2, name="IsPeriodic", value=g.IndexSwitch.boolean(index_3, (cyclic_u.output, cyclic_v.output)))).props(width=140.0)
        with g.Frame():
            reroute_2 = g.Reroute(input=multiplicity_u).props(width=19.0)
            compare = reroute_2 > 0
            reroute_3 = g.Reroute(input=multiplicity_v).props(width=19.0)
            compare_1 = reroute_3 > 0
            store_named_attribute_5 = ((((store_named_attribute_4 >> g.StoreNamedAttribute.point.float(selection=compare, name="Knot U", value=g.Reroute(input=knot_u).props(width=19.0))).props(width=140.0) >> g.StoreNamedAttribute.point.float(selection=compare_1, name="Knot V", value=g.Reroute(input=knot_v).props(width=19.0))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare, name="Multiplicity U", value=reroute_2)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="Multiplicity V", value=reroute_3)).props(width=140.0)
        with g.Frame():
            store_named_attribute_6 = (store_named_attribute_5 >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.Index(), 0), name="IsFlipped", value=flipped_normals)).props(width=140.0)
        with g.Frame("Weight"):
            sp_get_weight = SPGetWeight(Geometry=reroute)
            reroute_4 = g.Reroute(input=store_named_attribute_6.o.geometry).props(width=19.0)
            store_named_attribute_7 = g.StoreNamedAttribute.point.float(reroute_4, name="grid_weight", value=g.SampleIndex.point.float(reroute, sp_get_weight.o.weights, g.Index()))
            switch = sp_get_weight.o.exists.switch.geometry(reroute_4, store_named_attribute_7)
        reroute_5 = g.Reroute(input=switch.set_bundle(combine_bundle.o.bundle)).props(width=19.0)
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=reroute_5, Attributes=g.Reroute(input=contour_attributes).props(width=19.0)).props(width=256.84)
        has_trim.switch.geometry(reroute_5, sp_store_uv_space_trim_contour) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (681.28, -1878.75), None, (("grid_info", "Group Input", "Geom Info"), )),
            "Compare": ("FunctionNodeCompare", (199.94, -105.44), "Frame.004", (("A", "Index.002", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (220.77, -30.03), "Frame", (("A", "Index.001", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (78.42, -205.06), "Frame.011", (("A", "Reroute.043", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (83.43, -35.63), "Frame.011", (("A", "Reroute.041", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (221.04, -29.98), "Frame.003", (("A", "Index.003", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (217.59, -30.15), "Frame.005", (("A", "Index.005", "Index"), )),
            "Compare.006": ("FunctionNodeCompare", (223.85, -30.27), "Frame.002", (("A", "Index.006", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (78.36, -113.85), "Frame.010", (("Geometry", "Separate Bundle.002", "Knot Support"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (84.42, -76.92), "Frame.010", (("Geometry", "Separate Bundle", "Grid"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (81.57, -151.45), "Frame.010", (("Geometry", "Reroute.021", "Output"), )),
            "Frame": ("NodeFrame", (-270.53, 744.88), None, ()),
            "Frame.001": ("NodeFrame", (-617.82, 1228.24), None, ()),
            "Frame.002": ("NodeFrame", (-235.59, -47.12), None, ()),
            "Frame.003": ("NodeFrame", (-280.59, 343.06), None, ()),
            "Frame.004": ("NodeFrame", (-15.35, -1334.65), None, ()),
            "Frame.005": ("NodeFrame", (-231.35, -443.12), None, ()),
            "Frame.006": ("NodeFrame", (-164.65, -1630.02), None, ()),
            "Frame.010": ("NodeFrame", (-1217.92, 1215.89), None, ()),
            "Frame.011": ("NodeFrame", (-208.9, -864.0), None, ()),
            "Group Input": ("NodeGroupInput", (-1986.94, 942.09), None, ()),
            "Group Output": ("NodeGroupOutput", (1913.91, -1452.59), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (1347.64, -1910.63), None, (("Attributes", "Reroute", "Output"), ("Geometry", "Reroute.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (365.07, -341.52), "Frame.001", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (217.94, -184.5), "Frame", (("0", "Separate Bundle", "Degree U"), ("1", "Separate Bundle", "Degree V"), ("Index", "Index.001", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (218.21, -184.46), "Frame.003", (("0", "Separate Bundle", "U Count"), ("1", "Separate Bundle", "V Count"), ("Index", "Index.003", "Index"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (219.57, -187.46), "Frame.005", (("0", "Separate Bundle", "Cyclic U"), ("1", "Separate Bundle", "Cyclic V"), ("Index", "Index.005", "Index"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (225.83, -187.58), "Frame.002", (("0", "Separate Bundle", "Clamped U"), ("1", "Separate Bundle", "Clamped V"), ("Index", "Index.006", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.12, -180.6), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.02, -93.76), "Frame.004", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.39, -180.56), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (30.05, -288.51), "Frame.006", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.31, -167.76), "Frame.005", ()),
            "Index.006": ("GeometryNodeInputIndex", (30.33, -178.79), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (249.37, -75.01), "Frame.010", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Group Input", "Trim Contour Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (248.53, -146.86), "Frame.010", (("Value", "Integer Math.003", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (246.97, -183.53), "Frame.010", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (246.21, -116.12), "Frame.010", (("Value", "Integer Math", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (417.59, -37.55), "Frame.010", (("Geometry", "Points to Vertices", "Mesh"), ("Geometry", "Reroute.021", "Output"), )),
            "Object Info": ("GeometryNodeObjectInfo", (188.69, -302.0), "Frame.001", (("Object", "Self Object", "Self Object"), )),
            "Points": ("GeometryNodePoints", (406.13, -174.51), "Frame.010", (("Count", "Integer Math.002", "Value"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (409.97, -133.01), "Frame.010", (("Points", "Points", "Points"), )),
            "Position": ("GeometryNodeInputPosition", (188.72, -243.85), "Frame.001", ()),
            "Reroute": ("NodeReroute", (-85.79, -2023.47), None, (("Input", "Group Input", "Contour Attributes"), )),
            "Reroute.001": ("NodeReroute", (409.31, -65.51), "Frame.006", (("Input", "Store Named Attribute.005", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (1305.67, -1862.91), None, (("Input", "Set Geometry Bundle", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (-180.04, -1601.47), None, (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.021": ("NodeReroute", (35.21, -41.06), "Frame.010", (("Input", "Group Input", "Geometry"), )),
            "Reroute.041": ("NodeReroute", (35.21, -194.71), "Frame.011", (("Input", "Group Input", "Multiplicity U"), )),
            "Reroute.042": ("NodeReroute", (45.32, -183.25), "Frame.011", (("Input", "Group Input", "Knot U"), )),
            "Reroute.043": ("NodeReroute", (49.71, -400.32), "Frame.011", (("Input", "Group Input", "Multiplicity V"), )),
            "Reroute.052": ("NodeReroute", (48.69, -382.8), "Frame.011", (("Input", "Group Input", "Knot V"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (32.03, -164.56), "Frame.006", (("Geometry", "Reroute.003", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (218.93, -85.7), "Frame.006", (("Geometry", "Reroute.003", "Output"), ("Index", "Index.004", "Index"), ("Value", "SP - Get Weight", "Weights"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (561.36, -196.25), "Frame.001", (("Geometry", "Separate Bundle", "Grid"), ("Index", "Index", "Index"), ("Value", "Transform Point", "Vector"), )),
            "Self Object": ("GeometryNodeSelfObject", (30.42, -351.77), "Frame.001", ()),
            "Separate Bundle": ("NodeSeparateBundle", (-1516.27, 954.19), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (-1681.61, 1162.24), None, (("Bundle", "Group Input", "Contour Attributes"), )),
            "Set Geometry Bundle": ("GeometryNodeSetGeometryBundle", (1019.3, -1761.2), None, (("Bundle", "Combine Bundle", "Bundle"), ("Geometry", "Switch", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (732.57, -29.99), "Frame.001", (("Geometry", "Join Geometry.003", "Geometry"), ("Value", "Sample Index.001", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (400.44, -36.86), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.001", "Result"), ("Value", "Index Switch", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (410.29, -45.33), "Frame.003", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Compare.004", "Result"), ("Value", "Index Switch.001", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (388.27, -163.36), "Frame.006", (("Geometry", "Reroute.001", "Output"), ("Value", "Sample Index", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (440.31, -101.95), "Frame.005", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Selection", "Compare.005", "Result"), ("Value", "Index Switch.002", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (412.98, -30.03), "Frame.004", (("Geometry", "Store Named Attribute.017", "Geometry"), ("Selection", "Compare", "Result"), ("Value", "Group Input", "Flipped Normals"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (446.57, -102.07), "Frame.002", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Selection", "Compare.006", "Result"), ("Value", "Index Switch.003", "Output"), )),
            "Store Named Attribute.014": ("GeometryNodeStoreNamedAttribute", (253.0, -31.24), "Frame.011", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Reroute.042", "Output"), )),
            "Store Named Attribute.015": ("GeometryNodeStoreNamedAttribute", (255.45, -230.12), "Frame.011", (("Geometry", "Store Named Attribute.014", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Reroute.052", "Output"), )),
            "Store Named Attribute.016": ("GeometryNodeStoreNamedAttribute", (420.16, -30.0), "Frame.011", (("Geometry", "Store Named Attribute.015", "Geometry"), ("Selection", "Compare.003", "Result"), ("Value", "Reroute.041", "Output"), )),
            "Store Named Attribute.017": ("GeometryNodeStoreNamedAttribute", (422.61, -228.88), "Frame.011", (("Geometry", "Store Named Attribute.016", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Reroute.043", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (556.76, -36.03), "Frame.006", (("False", "Reroute.001", "Output"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1661.57, -1743.0), None, (("False", "Reroute.002", "Output"), ("Switch", "Group Input", "Has Trim"), ("True", "Group.014", "Geometry"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (364.77, -257.46), "Frame.001", (("Transform", "Object Info", "Transform"), ("Vector", "Position", "Position"), )),
        }