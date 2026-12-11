from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPStoreKnot import SPStoreKnot
from nodebpy_lib.SPTransferNURBSAttributes import SPTransferNURBSAttributes
from nodebpy_lib.SPTrimRangeNURBSSegment import SPTrimRangeNURBSSegment
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPCropNURBSPatch(CustomGeometryGroup):
    _name = "SP - Crop NURBS Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_crop_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        u_start = tree.inputs.float("U Start", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        u_end = tree.inputs.float("U End", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        v_start = tree.inputs.float("V Start", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        v_end = tree.inputs.float("V End", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")

        with g.Frame("Skips"):
            boolean_math = (g.Compare.float.equal(u_start, 1.0, 0.0).props(hide=True).o.result & g.Compare.float.equal(u_end, 1.0, 0.0).props(hide=True)).props(hide=True)
            boolean_math_1 = (~boolean_math).props(hide=True)
            boolean_math_2 = (g.Compare.float.equal(v_start, 1.0, 0.0).props(hide=True).o.result & g.Compare.float.equal(v_end, 1.0, 0.0).props(hide=True)).props(hide=True)
            boolean_math_3 = (~boolean_math_2).props(hide=True)
            boolean_math_4 = (boolean_math & boolean_math_2).props(width=100.0, hide=True)
        menu_switch = g.MenuSwitch.integer(auto_knot_method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2})
        with g.Frame():
            separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.67)
            combine_bundle = g.CombineBundle(define_signature=True)
            combine_bundle.items.geometry(name="Grid", structure_type="SINGLE")
            combine_bundle.items.integer(degree_u, "Degree U", structure_type="SINGLE")
            combine_bundle.items.integer(degree_v, "Degree V", structure_type="SINGLE")
            combine_bundle.items.integer(sp_retrieve_grid_size.o.u_count, "U Count", structure_type="SINGLE")
            combine_bundle.items.integer(sp_retrieve_grid_size.o.v_count, "V Count", structure_type="SINGLE")
            combine_bundle.items.boolean(True, "Clamped U", structure_type="SINGLE")
            combine_bundle.items.boolean(True, "Clamped V", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Cyclic U", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Cyclic V", structure_type="SINGLE")
            remove_named_attribute = ((((g.RemoveNamedAttribute(geometry=separate_geometry.o.inverted, name="Trim Contour").props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Endpoints")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Degree")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Knot")).props(width=170.0, warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Multiplicity")).props(width=170.0, warning_propagation="NONE")
            separate_bundle = g.SeparateBundle(SPLimitDegree(**{"Geom Info": combine_bundle.o.bundle}).props(width=152.95))
            separate_bundle.items.geometry("Grid")
            degree_u_1 = separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            degree_v_1 = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle.items.integer("U Count", structure_type="SINGLE")
            separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U")
            separate_bundle.items.boolean("Clamped V")
            separate_bundle.items.boolean("Cyclic U")
            separate_bundle.items.boolean("Cyclic V")
        reroute = g.Reroute(input=g.Reroute(input=v_start).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=v_end).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=menu_switch.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=geometry).props(width=19.0, hide=True)
        reroute_6 = g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=remove_named_attribute.o.geometry).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame():
            reroute_12 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)}, Index=g.Index()).props(hide=True)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(count=reroute_11, radius=0.0).props(hide=True))
            segment_count = for_each.main_items.integer(name="Segment Count")
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            separate_geometry_1 = g.SeparateGeometry.point(reroute_12, g.Compare.integer.equal(for_each.index, sp_grid_coordinates.o.index_v).props(hide=True))
            reroute_13 = g.Reroute(input=g.String("Knot U").o.string).props(width=19.0)
            reroute_14 = g.Reroute(input=g.String("Multiplicity U").o.string).props(width=19.0)
            store_named_attribute = (SPTransferNURBSAttributes(From=reroute_12, To=separate_geometry_1.o.selection, Knot=reroute_13, Multiplicity=reroute_14).props(width=280.08) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree_u_1.output)).props(width=140.0)
            sp_trim_range_nurbs_segment = SPTrimRangeNURBSSegment(Geometry=store_named_attribute, **{"End 1": u_start, "End 2": u_end, "Knot Name": reroute_13, "Multiplicity Name": reroute_14, "Auto Knot Method": reroute_3}).props(width=282.86)
            domain_size = g.DomainSize(sp_trim_range_nurbs_segment).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size >> segment_count.input
            sp_trim_range_nurbs_segment >> geometry_2.input
            sample_index = (
                for_each.output
                >> g.SampleIndex.point.integer(value=segment_count.output)
            )
        reroute_15 = g.Reroute(input=g.Reroute(input=reroute_13.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_16 = g.Reroute(input=g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_17 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        with g.Frame():
            index = g.Index()
            named_attribute = g.NamedAttribute.float("Weight")
            reroute_18 = g.Reroute(input=geometry_2.output).props(width=19.0)
            set_position = g.SetPosition(geometry=g.Grid(vertices_x=reroute_7, vertices_y=reroute_17).props(hide=True), position=g.SampleIndex.point.vector(reroute_18, g.Position(), index))
            store_named_attribute_1 = g.StoreNamedAttribute.point.float(set_position, name="Weight", value=g.SampleIndex.point.float(reroute_18, named_attribute.o.attribute, index)).props(width=140.0)
            switch = g.SampleIndex.point.boolean(reroute_18, named_attribute.o.exists).o.value.switch.geometry(set_position, store_named_attribute_1).props(hide=True)
        reroute_19 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
        with g.Frame():
            named_attribute_1 = g.NamedAttribute.float("Weight")
            reroute_20 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(count=reroute_20, radius=0.0).props(hide=True))
            segment_index = for_each_1.main_items.integer(name="Segment Index")
            geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
            compare = g.Compare.integer.equal(for_each_1.index, SPGridCoordinates(**{"U Count": reroute_20}, Index=g.Index()).props(hide=True).o.index_u)
            reroute_21 = g.Reroute(input=g.String("Knot V").o.string).props(width=19.0)
            reroute_22 = g.Reroute(input=reroute_21.o.output).props(width=19.0)
            reroute_23 = g.Reroute(input=g.String("Multiplicity V").o.string).props(width=19.0)
            reroute_24 = g.Reroute(input=reroute_23.o.output).props(width=19.0)
            store_named_attribute_2 = (SPTransferNURBSAttributes(From=reroute_9, To=(switch >> g.SeparateGeometry.point(selection=compare)).o.selection, Knot=reroute_21, Multiplicity=reroute_23).props(width=280.19) >> g.StoreNamedAttribute.point.integer(name="Degree", value=degree_v_1.output)).props(width=140.0)
            sp_trim_range_nurbs_segment_1 = SPTrimRangeNURBSSegment(Geometry=store_named_attribute_2, **{"End 1": reroute, "End 2": reroute_1, "Knot Name": reroute_21, "Multiplicity Name": reroute_23, "Auto Knot Method": reroute_4}).props(width=152.95)
            domain_size_1 = g.DomainSize(sp_trim_range_nurbs_segment_1).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            domain_size_1 >> segment_index.input
            sp_trim_range_nurbs_segment_1 >> geometry_3.input
            sample_index_1 = (for_each_1.output >> g.SampleIndex.point.integer(value=segment_index.output)).props(hide=True)
            sp_switch_u_and_v = SPSwitchUAndV(**{"U Count": reroute_19, "V Count": sample_index_1}, Index=g.Index()).props(width=217.86, hide=True)
            sample_index_2 = g.SampleIndex.point.vector(geometry_3.output, g.Position(), sp_switch_u_and_v.o.index)
            sample_index_3 = g.SampleIndex.point.float(geometry_3.output, named_attribute_1.o.attribute, sp_switch_u_and_v.o.index)
            sample_index_4 = g.SampleIndex.point.boolean(geometry_3.output, named_attribute_1.o.exists)
        with g.Frame():
            set_position_1 = (
                g.Grid(vertices_x=sample_index_1, vertices_y=reroute_19)
                >> g.SetShadeSmooth.face(shade_smooth=reroute_2 >> g.SampleIndex.point.boolean(value=g.IsFaceSmooth().props(hide=True)))
                >> g.SetPosition(position=sample_index_2)
            )
            store_named_attribute_3 = g.StoreNamedAttribute.point.float(set_position_1, name="Weight", value=sample_index_3).props(width=140.0)
            switch_1 = sample_index_4.o.value.switch.geometry(set_position_1, store_named_attribute_3).props(hide=True)
        reroute_25 = g.Reroute(input=g.Reroute(input=sample_index.o.value).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        sp_store_knot = SPStoreKnot(**{"U or V Count": reroute_25, "To store on": switch_1, "Knot Name": reroute_15, "Multiplicity Name": reroute_16, "Has changed": boolean_math_1}, Original=reroute_10, Modified=g.Reroute(input=reroute_18.o.output).props(width=19.0)).props(width=259.52)
        sp_store_knot_1 = SPStoreKnot(**{"U or V Count": reroute_26, "To store on": sp_store_knot, "Knot Name": reroute_22, "Multiplicity Name": reroute_24, "Has changed": boolean_math_3}, Original=reroute_10, Modified=geometry_3.output).props(width=259.52)
        material_pass_through = MaterialPassThrough(**{"Geom To paint": g.JoinGeometry((sp_store_knot_1, separate_geometry.o.selection)), "Painted Geom": reroute_5})
        boolean_math_4.switch.geometry(material_pass_through, reroute_5) >> geometry_1

        reroute_25 >> u_count
        reroute_26 >> v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (599.66, -147.46), "Frame.002", (("Boolean", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (599.66, -105.55), "Frame.002", (("Boolean", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (435.6, -108.14), "Frame.002", (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (439.75, -147.07), "Frame.002", (("Boolean", "Compare.011", "Result"), ("Boolean#1", "Compare.012", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (450.1, -191.63), "Frame.002", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Combine Bundle": ("NodeCombineBundle", (805.82, -104.17), "Frame.003", (("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (504.84, -475.52), "Frame.005", (("A", "For Each Geometry Element Input.002", "Index"), ("B", "Group.001", "Index V"), )),
            "Compare.001": ("FunctionNodeCompare", (598.5, -118.9), "Frame.006", (("A", "For Each Geometry Element Input.003", "Index"), ("B", "Group.005", "Index U"), )),
            "Compare.009": ("FunctionNodeCompare", (244.7, -96.33), "Frame.002", (("A", "Group Input.001", "U Start"), )),
            "Compare.010": ("FunctionNodeCompare", (243.25, -141.86), "Frame.002", (("A", "Group Input.001", "U End"), )),
            "Compare.011": ("FunctionNodeCompare", (242.39, -189.54), "Frame.002", (("A", "Group Input.001", "V Start"), )),
            "Compare.012": ("FunctionNodeCompare", (241.77, -235.07), "Frame.002", (("A", "Group Input.001", "V End"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1752.57, -305.19), "Frame.005", (("Geometry", "Group.008", "Geometry"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (1793.75, -142.81), "Frame.006", (("Geometry", "Group.009", "Geometry"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (305.74, -355.98), "Frame.005", (("Geometry", "Points.002", "Points"), )),
            "For Each Geometry Element Input.003": ("GeometryNodeForeachGeometryElementInput", (377.68, -138.91), "Frame.006", (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (1928.51, -296.02), "Frame.005", (("Geometry", "Group.008", "Geometry"), ("Segment Count", "Domain Size.001", "Point Count"), )),
            "For Each Geometry Element Output.003": ("GeometryNodeForeachGeometryElementOutput", (1984.61, -153.26), "Frame.006", (("Geometry", "Group.009", "Geometry"), ("Segment Index", "Domain Size.002", "Point Count"), )),
            "Frame.002": ("NodeFrame", (4597.94, -2013.85), None, ()),
            "Frame.003": ("NodeFrame", (-1929.18, -1548.53), None, ()),
            "Frame.004": ("NodeFrame", (1663.41, -710.68), None, ()),
            "Frame.005": ("NodeFrame", (-880.38, -740.12), None, ()),
            "Frame.006": ("NodeFrame", (1442.12, -1549.59), None, ()),
            "Frame.007": ("NodeFrame", (3859.41, -1039.76), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (226.06, -248.39), "Frame.007", (("Vertices X", "Sample Index.006", "Value"), ("Vertices Y", "Reroute", "Output"), )),
            "Grid.001": ("GeometryNodeMeshGrid", (292.32, -44.19), "Frame.004", (("Vertices X", "Reroute.004", "Output"), ("Vertices Y", "Reroute.012", "Output"), )),
            "Group": ("GeometryNodeGroup", (6183.17, -1605.08), None, (("Geom To paint", "Join Geometry", "Geometry"), ("Painted Geom", "Reroute.035", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2170.56, -1072.09), None, ()),
            "Group Output.001": ("NodeGroupOutput", (6803.35, -1461.65), None, (("Geometry", "Switch", "Output"), ("U Count", "Reroute.005", "Output"), ("V Count", "Reroute.013", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (297.57, -566.25), "Frame.005", (("Index", "Index", "Index"), ("U Count", "Reroute.033", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (5582.23, -1176.93), None, (("Has changed", "Boolean Math.002", "Boolean"), ("Knot Name", "Reroute.010", "Output"), ("Modified", "Reroute.009", "Output"), ("Multiplicity Name", "Reroute.011", "Output"), ("Original", "Reroute.018", "Output"), ("To store on", "Switch.003", "Output"), ("U or V Count", "Reroute.005", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (464.94, -162.52), "Frame.003", (("Mesh Grid", "Separate Geometry.003", "Inverted"), )),
            "Group.004": ("GeometryNodeGroup", (5586.93, -1642.25), None, (("Has changed", "Boolean Math.001", "Boolean"), ("Knot Name", "Reroute.003", "Output"), ("Modified", "For Each Geometry Element Output.003", "Geometry#1"), ("Multiplicity Name", "Reroute.001", "Output"), ("Original", "Reroute.018", "Output"), ("To store on", "Group.002", "Geometry"), ("U or V Count", "Reroute.013", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (198.83, -470.11), "Frame.006", (("Index", "Index.005", "Index"), ("U Count", "Reroute.014", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (898.27, -258.26), "Frame.005", (("From", "Reroute.016", "Output"), ("Knot", "Reroute.006", "Output"), ("Multiplicity", "Reroute.007", "Output"), ("To", "Separate Geometry.001", "Selection"), )),
            "Group.007": ("GeometryNodeGroup", (968.69, -145.87), "Frame.003", (("Geom Info", "Combine Bundle", "Bundle"), )),
            "Group.008": ("GeometryNodeGroup", (1407.09, -289.56), "Frame.005", (("Auto Knot Method", "Reroute.002", "Output"), ("End 1", "Group Input", "U Start"), ("End 2", "Group Input", "U End"), ("Geometry", "Store Named Attribute.002", "Geometry"), ("Knot Name", "Reroute.006", "Output"), ("Multiplicity Name", "Reroute.007", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1574.07, -224.56), "Frame.006", (("Auto Knot Method", "Reroute.032", "Output"), ("End 1", "Reroute.027", "Output"), ("End 2", "Reroute.028", "Output"), ("Geometry", "Store Named Attribute.003", "Geometry"), ("Knot Name", "Reroute.021", "Output"), ("Multiplicity Name", "Reroute.022", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (1054.03, -164.8), "Frame.006", (("From", "Reroute.023", "Output"), ("Knot", "Reroute.021", "Output"), ("Multiplicity", "Reroute.022", "Output"), ("To", "Separate Geometry.002", "Selection"), )),
            "Group.012": ("GeometryNodeGroup", (2403.8, -119.53), "Frame.006", (("Index", "Index.003", "Index"), ("U Count", "Reroute", "Output"), ("V Count", "Sample Index.006", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (82.91, -567.16), "Frame.005", ()),
            "Index.003": ("GeometryNodeInputIndex", (2219.11, -103.15), "Frame.006", ()),
            "Index.004": ("GeometryNodeInputIndex", (36.41, -173.29), "Frame.004", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.12, -461.28), "Frame.006", ()),
            "Is Shade Smooth": ("GeometryNodeInputShadeSmooth", (30.05, -172.47), "Frame.007", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5988.02, -1475.29), None, (("Geometry", "Group.004", "Geometry"), ("Geometry", "Separate Geometry.003", "Selection"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-1463.73, -1256.73), None, (("Menu", "Group Input", "Auto Knot Method"), )),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (30.01, -79.15), "Frame.003", ()),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (30.07, -453.8), "Frame.004", ()),
            "Named Attribute.010": ("GeometryNodeInputNamedAttribute", (2466.93, -273.67), "Frame.006", ()),
            "Points.002": ("GeometryNodePoints", (132.53, -498.23), "Frame.005", (("Count", "Reroute.034", "Output"), )),
            "Points.003": ("GeometryNodePoints", (201.34, -237.88), "Frame.006", (("Count", "Reroute.014", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (2472.99, -162.85), "Frame.006", ()),
            "Position.001": ("GeometryNodeInputPosition", (31.04, -96.4), "Frame.004", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (918.96, -409.41), "Frame.003", (("Geometry", "Remove Named Attribute.004", "Geometry"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (376.41, -411.27), "Frame.003", (("Geometry", "Separate Geometry.003", "Inverted"), )),
            "Remove Named Attribute.002": ("GeometryNodeRemoveAttribute", (1098.14, -410.14), "Frame.003", (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Remove Named Attribute.003": ("GeometryNodeRemoveAttribute", (559.72, -407.53), "Frame.003", (("Geometry", "Remove Named Attribute.001", "Geometry"), )),
            "Remove Named Attribute.004": ("GeometryNodeRemoveAttribute", (740.17, -405.36), "Frame.003", (("Geometry", "Remove Named Attribute.003", "Geometry"), )),
            "Reroute": ("NodeReroute", (3647.59, -1465.25), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.001": ("NodeReroute", (2509.45, -566.12), "Frame.006", (("Input", "Reroute.022", "Output"), )),
            "Reroute.002": ("NodeReroute", (318.29, -1479.41), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.003": ("NodeReroute", (2507.38, -547.24), "Frame.006", (("Input", "Reroute.021", "Output"), )),
            "Reroute.004": ("NodeReroute", (1399.54, -1464.49), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.005": ("NodeReroute", (5442.33, -1542.67), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.006": ("NodeReroute", (831.36, -104.12), "Frame.005", (("Input", "String", "String"), )),
            "Reroute.007": ("NodeReroute", (823.39, -127.65), "Frame.005", (("Input", "String.001", "String"), )),
            "Reroute.008": ("NodeReroute", (-977.57, -1454.91), None, (("Input", "Group.003", "V Count"), )),
            "Reroute.009": ("NodeReroute", (4802.6, -988.15), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.010": ("NodeReroute", (4394.11, -598.83), None, (("Input", "Reroute.025", "Output"), )),
            "Reroute.011": ("NodeReroute", (4383.79, -625.45), None, (("Input", "Reroute.026", "Output"), )),
            "Reroute.012": ("NodeReroute", (1447.76, -1463.91), None, (("Input", "Sample Index.005", "Value"), )),
            "Reroute.013": ("NodeReroute", (5443.14, -1563.97), None, (("Input", "Sample Index.006", "Value"), )),
            "Reroute.014": ("NodeReroute", (143.98, -234.97), "Frame.006", (("Input", "Reroute.012", "Output"), )),
            "Reroute.015": ("NodeReroute", (196.34, -293.17), "Frame.004", (("Input", "For Each Geometry Element Output.002", "Geometry#1"), )),
            "Reroute.016": ("NodeReroute", (662.65, -380.03), "Frame.005", (("Input", "Reroute.024", "Output"), )),
            "Reroute.017": ("NodeReroute", (3456.85, -1225.27), None, (("Input", "Sample Index.005", "Value"), )),
            "Reroute.018": ("NodeReroute", (5355.01, -1516.98), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.019": ("NodeReroute", (-1035.84, -1226.73), None, (("Input", "Group Input", "V End"), )),
            "Reroute.020": ("NodeReroute", (-1032.57, -1205.37), None, (("Input", "Group Input", "V Start"), )),
            "Reroute.021": ("NodeReroute", (969.04, -490.47), "Frame.006", (("Input", "String.002", "String"), )),
            "Reroute.022": ("NodeReroute", (980.28, -506.98), "Frame.006", (("Input", "String.003", "String"), )),
            "Reroute.023": ("NodeReroute", (2405.8, -1518.94), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.024": ("NodeReroute", (-392.72, -1502.11), None, (("Input", "Remove Named Attribute.002", "Geometry"), )),
            "Reroute.025": ("NodeReroute", (401.12, -600.77), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.026": ("NodeReroute", (388.82, -624.39), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.027": ("NodeReroute", (-418.38, -1858.27), None, (("Input", "Reroute.020", "Output"), )),
            "Reroute.028": ("NodeReroute", (-432.49, -1877.96), None, (("Input", "Reroute.019", "Output"), )),
            "Reroute.029": ("NodeReroute", (-872.28, -689.46), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.030": ("NodeReroute", (3788.95, -690.51), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.031": ("NodeReroute", (-1096.38, -1473.97), None, (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.032": ("NodeReroute", (2672.94, -1488.31), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.033": ("NodeReroute", (35.21, -523.58), "Frame.005", (("Input", "Group.003", "U Count"), )),
            "Reroute.034": ("NodeReroute", (-840.02, -1282.26), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.035": ("NodeReroute", (5907.23, -2074.51), None, (("Input", "Group Input.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (224.01, -30.32), "Frame.007", (("Geometry", "Reroute.030", "Output"), ("Value", "Is Shade Smooth", "Smooth"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2680.17, -30.01), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry#1"), ("Index", "Group.012", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2103.27, -435.05), "Frame.005", (("Geometry", "For Each Geometry Element Output.002", "Geometry"), ("Value", "For Each Geometry Element Output.002", "Segment Count"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (2204.43, -185.98), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry"), ("Value", "For Each Geometry Element Output.003", "Segment Index"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (289.53, -91.87), "Frame.004", (("Geometry", "Reroute.015", "Output"), ("Index", "Index.004", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (282.23, -299.1), "Frame.004", (("Geometry", "Reroute.015", "Output"), ("Index", "Index.004", "Index"), ("Value", "Named Attribute.009", "Attribute"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (2678.82, -230.8), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry#1"), ("Index", "Group.012", "Index"), ("Value", "Named Attribute.010", "Attribute"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (280.0, -508.86), "Frame.004", (("Geometry", "Reroute.015", "Output"), ("Value", "Named Attribute.009", "Exists"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (2670.51, -435.14), "Frame.006", (("Geometry", "For Each Geometry Element Output.003", "Geometry#1"), ("Value", "Named Attribute.010", "Exists"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1150.63, -172.45), "Frame.003", (("Bundle", "Group.007", "Geom Info"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (676.61, -406.43), "Frame.005", (("Geometry", "Reroute.016", "Output"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (836.34, -174.79), "Frame.006", (("Geometry", "Switch.004", "Output"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (213.23, -29.98), "Frame.003", (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.007", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (573.93, -231.79), "Frame.007", (("Geometry", "Set Shade Smooth", "Mesh"), ("Position", "Sample Index.004", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (487.69, -74.32), "Frame.004", (("Geometry", "Grid.001", "Mesh"), ("Position", "Sample Index.007", "Value"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (405.55, -255.96), "Frame.007", (("Mesh", "Grid", "Mesh"), ("Shade Smooth", "Sample Index", "Value"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1227.52, -272.39), "Frame.005", (("Geometry", "Group.006", "Geometry"), ("Value", "Separate Bundle", "Degree U"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1386.21, -56.3), "Frame.006", (("Geometry", "Group.010", "Geometry"), ("Value", "Separate Bundle", "Degree V"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (477.5, -322.65), "Frame.004", (("Geometry", "Set Position.001", "Geometry"), ("Value", "Sample Index.011", "Value"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (747.54, -229.05), "Frame.007", (("Geometry", "Set Position", "Geometry"), ("Value", "Sample Index.012", "Value"), )),
            "String": ("FunctionNodeInputString", (608.33, -30.41), "Frame.005", ()),
            "String.001": ("FunctionNodeInputString", (608.33, -131.81), "Frame.005", ()),
            "String.002": ("FunctionNodeInputString", (779.58, -409.26), "Frame.006", ()),
            "String.003": ("FunctionNodeInputString", (779.58, -510.66), "Frame.006", ()),
            "Switch": ("GeometryNodeSwitch", (6503.73, -1941.57), None, (("False", "Group", "Output"), ("Switch", "Boolean Math.005", "Boolean"), ("True", "Reroute.035", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (751.43, -195.21), "Frame.007", (("False", "Set Position", "Geometry"), ("Switch", "Sample Index.014", "Value"), ("True", "Store Named Attribute.011", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (479.17, -549.94), "Frame.004", (("False", "Set Position.001", "Geometry"), ("Switch", "Sample Index.013", "Value"), ("True", "Store Named Attribute.009", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.03, -36.03),
                "parent": "Frame.002",
                "links": [
                    ("Geometry", "Reroute.035", "Input"),
                    ("U End", "Compare.010", "A"),
                    ("U Start", "Compare.009", "A"),
                    ("V End", "Compare.012", "A"),
                    ("V Start", "Compare.011", "A"),
                ],
            },
        ]