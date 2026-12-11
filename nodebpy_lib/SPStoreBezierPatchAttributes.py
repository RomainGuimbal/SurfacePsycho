from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPStoreUVSpaceTrimContour import SPStoreUVSpaceTrimContour
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPStoreBezierPatchAttributes(CustomGeometryGroup):
    _name = "SP - Store Bezier Patch Attributes"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_store_bezier_patch_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshing = tree.inputs.geometry("Meshing")
        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        use_trim = tree.inputs.boolean("Use Trim", False)
        flipped_normal = tree.inputs.boolean("Flipped Normal", False, structure_type="SINGLE", force_non_field=True)
        contour_attributes = tree.inputs.bundle("Contour Attributes")
        evaluate = tree.inputs.boolean("Evaluate", False)
        output = tree.outputs.geometry("Output")

        combine_bundle = g.CombineBundle(define_signature=True)
        combine_bundle.items.geometry(control_grid, "Grid", structure_type="SINGLE")
        combine_bundle.items.integer(name="Degree U", structure_type="SINGLE")
        combine_bundle.items.integer(name="Degree V", structure_type="SINGLE")
        combine_bundle.items.integer(u_count, "U Count", structure_type="SINGLE")
        combine_bundle.items.integer(v_count, "V Count", structure_type="SINGLE")
        combine_bundle.items.boolean(True, "Clamped U", structure_type="SINGLE")
        combine_bundle.items.boolean(True, "Clamped V", structure_type="SINGLE")
        combine_bundle.items.boolean(name="Cyclic U", structure_type="SINGLE")
        combine_bundle.items.boolean(name="Cyclic V", structure_type="SINGLE")
        combine_bundle_1 = g.CombineBundle()
        combine_bundle_1.items.bundle(combine_bundle.o.bundle, "grid_info")
        separate_bundle = g.SeparateBundle(contour_attributes)
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="FIELD")
        separate_bundle.items.integer("Segment Point Count", structure_type="FIELD")
        separate_bundle.items.integer("Segment Degree", structure_type="FIELD")
        separate_bundle.items.boolean("Clamped", structure_type="FIELD")
        separate_bundle.items.boolean("Cyclic", structure_type="FIELD")
        cp = separate_bundle.items.geometry("CP", structure_type="SINGLE")
        separate_bundle.items.boolean("CP Exists", structure_type="FIELD")
        separate_bundle.items.float("CP Weight", structure_type="FIELD")
        separate_bundle.items.integer("CP Wire", structure_type="FIELD")
        separate_bundle.items.integer("Segment Count per Wire", structure_type="FIELD")
        separate_bundle.items.boolean("Closed Wire", structure_type="FIELD")
        with g.Frame("Add missing attribute support"):
            domain_size = g.DomainSize(control_grid).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 = g.DomainSize(cp.output).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_2 = (knot_support.output >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = domain_size.o.point_count.max(domain_size_1.o.point_count).props(hide=True).max(domain_size_2.o.point_count).props(hide=True)
            domain_size_3 = (evaluate.switch.geometry(true=uv_mesh).props(hide=True) >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            points = g.Points((integer_math - domain_size_3.o.point_count).props(hide=True).max(0).props(hide=True)).props(hide=True)
            join_geometry = g.JoinGeometry((evaluate.switch.geometry(true=meshing).props(hide=True), g.PointsToVertices(points).props(hide=True))).props(hide=True)
        with g.Frame("Store CP global position"):
            reroute = g.Reroute(input=control_grid).props(width=19.0)
            object_info = g.ObjectInfo(g.SelfObject().props(hide=True)).props(hide_inputs=["As Instance"], hide_outputs=["Location", "Rotation", "Scale", "Geometry"])
            sample_index = g.SampleIndex.point.vector(reroute, g.Position().o.position.transform(object_info.o.transform), g.Index())
            store_named_attribute = g.StoreNamedAttribute.point.vector(join_geometry, name="CP_any_order_surf", value=sample_index).props(width=154.52)
            with g.Frame("Weight"):
                sp_get_weight = SPGetWeight(Geometry=reroute)
                store_named_attribute_1 = g.StoreNamedAttribute.point.float(store_named_attribute, name="grid_weight", value=g.SampleIndex.point.float(reroute, sp_get_weight.o.weights, g.Index()).props(hide=True)).props(width=117.04)
                switch = sp_get_weight.o.exists.switch.geometry(store_named_attribute, store_named_attribute_1)
                _warning = g.Warning.warning(sp_get_weight.o.exists, "Grid weights export NOT supported for Bezier patch").props(width=224.6)
        with g.Frame():
            store_named_attribute_2 = (switch >> g.StoreNamedAttribute.point.integer(name="CP_count", value=g.IndexSwitch.integer(g.Index(), (u_count, v_count)))).props(width=214.06)
        with g.Frame():
            store_named_attribute_3 = (store_named_attribute_2 >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.Index(), 0), name="IsFlipped", value=flipped_normal)).props(width=140.0)
        set_geometry_bundle = store_named_attribute_3.o.geometry.set_bundle(g.Reroute(input=combine_bundle_1.o.bundle).props(width=19.0))
        sp_store_uv_space_trim_contour = SPStoreUVSpaceTrimContour(Geometry=set_geometry_bundle, Attributes=contour_attributes).props(width=262.74)
        (
            g.Reroute(input=use_trim).props(width=19.0).o.output.switch.geometry(set_geometry_bundle, sp_store_uv_space_trim_contour).props(hide=True)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (-1174.24, 438.82), None, (("grid_info", "Combine Bundle.004", "Bundle"), )),
            "Combine Bundle.004": ("NodeCombineBundle", (-1348.06, 555.04), None, (("Grid", "Group Input", "Control Grid"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (199.95, -105.81), "Frame.005", (("A", "Index.003", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (197.57, -115.55), "Frame.010", (("Geometry", "Separate Bundle", "CP"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (196.3, -79.48), "Frame.010", (("Geometry", "Group Input", "Control Grid"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (199.84, -194.63), "Frame.010", (("Geometry", "Switch.003", "Output"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (196.54, -155.61), "Frame.010", (("Geometry", "Separate Bundle", "Knot Support"), )),
            "Frame": ("NodeFrame", (607.24, 137.12), None, ()),
            "Frame.001": ("NodeFrame", (461.12, -254.65), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-717.88, 166.27), None, ()),
            "Frame.005": ("NodeFrame", (1263.18, 76.76), None, ()),
            "Frame.010": ("NodeFrame", (-1450.59, 97.5), None, ()),
            "Group Input": ("NodeGroupInput", (-1776.62, -160.65), None, ()),
            "Group Output": ("NodeGroupOutput", (3097.76, 208.33), None, (("Output", "Switch", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (2315.93, -180.3), None, (("Attributes", "Group Input", "Contour Attributes"), ("Geometry", "Set Geometry Bundle", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (30.31, -165.85), "Frame", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (216.37, -154.0), "Frame", (("0", "Group Input", "U Count"), ("1", "Group Input", "V Count"), ("Index", "Index", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (232.75, -182.23), "Frame.004", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.04, -94.13), "Frame.005", ()),
            "Index.004": ("GeometryNodeInputIndex", (211.74, -262.91), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (360.55, -80.24), "Frame.010", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (357.55, -152.71), "Frame.010", (("Value", "Integer Math.003", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (355.99, -189.38), "Frame.010", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (361.23, -112.32), "Frame.010", (("Value", "Integer Math", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (547.04, -44.91), "Frame.010", (("Geometry", "Points to Vertices", "Mesh"), ("Geometry", "Switch.002", "Output"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (30.6, -100.76), "Frame.004", (("Object", "Self Object.001", "Self Object"), )),
            "Points": ("GeometryNodePoints", (540.96, -119.86), "Frame.010", (("Count", "Integer Math.002", "Value"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (544.45, -82.11), "Frame.010", (("Points", "Points", "Points"), )),
            "Position.001": ("GeometryNodeInputPosition", (31.12, -39.25), "Frame.004", ()),
            "Reroute": ("NodeReroute", (1432.7, 322.05), None, (("Input", "Combine Bundle", "Bundle"), )),
            "Reroute.018": ("NodeReroute", (165.36, -287.22), "Frame.004", (("Input", "Group Input", "Control Grid"), )),
            "Reroute.030": ("NodeReroute", (-1403.07, 215.84), None, (("Input", "Group Input", "Use Trim"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (29.94, -191.8), "Frame.001", (("Geometry", "Reroute.018", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (422.46, -43.31), "Frame.004", (("Geometry", "Reroute.018", "Output"), ("Index", "Index.002", "Index"), ("Value", "Transform Point", "Vector"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (217.96, -224.46), "Frame.001", (("Geometry", "Reroute.018", "Output"), ("Index", "Index.004", "Index"), ("Value", "SP - Get Weight", "Weights"), )),
            "Self Object.001": ("GeometryNodeSelfObject", (30.36, -224.78), "Frame.004", ()),
            "Separate Bundle": ("NodeSeparateBundle", (-1518.21, -373.68), None, (("Bundle", "Group Input", "Contour Attributes"), )),
            "Set Geometry Bundle": ("GeometryNodeSetGeometryBundle", (2092.61, 77.3), None, (("Bundle", "Reroute", "Output"), ("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (598.7, -36.0), "Frame.004", (("Geometry", "Join Geometry.003", "Geometry"), ("Value", "Sample Index.004", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (428.86, -123.98), "Frame.001", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Sample Index.005", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (387.03, -30.01), "Frame", (("Geometry", "Switch.001", "Output"), ("Value", "Index Switch", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (413.0, -30.4), "Frame.005", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Selection", "Compare", "Result"), ("Value", "Group Input", "Flipped Normal"), )),
            "Switch": ("GeometryNodeSwitch", (2756.58, 179.62), None, (("False", "Set Geometry Bundle", "Geometry"), ("Switch", "Reroute.030", "Output"), ("True", "Group.005", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (585.75, -36.04), "Frame.001", (("False", "Store Named Attribute.002", "Geometry"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (29.98, -45.17), "Frame.010", (("Switch", "Group Input", "Evaluate"), ("True", "Group Input", "Meshing"), )),
            "Switch.003": ("GeometryNodeSwitch", (30.86, -91.29), "Frame.010", (("Switch", "Group Input", "Evaluate"), ("True", "Group Input", "UV Mesh"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (215.02, -37.94), "Frame.004", (("Transform", "Object Info.001", "Transform"), ("Vector", "Position.001", "Position"), )),
            "Warning": ("GeometryNodeWarning", (206.82, -332.51), "Frame.001", (("Show", "SP - Get Weight", "Exists"), )),
        }