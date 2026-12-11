import bpy
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPDetectOuterWire import SPDetectOuterWire
from nodebpy_lib.SPInternalCurvesToWires import SPInternalCurvesToWires
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.SPWireOrientation import SPWireOrientation
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPIs2DBoundingBoxInsideOther import SPIs2DBoundingBoxInsideOther


class SPTextToCompound(CustomGeometryGroup):
    _name = "SP - Text to Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_text_to_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        text = tree.inputs.string("Text", "Text")
        size = tree.inputs.float("Size", 0.1, min_value=0.0, subtype="DISTANCE")
        font = tree.inputs.font("Font", bpy.data.fonts.get("Bfont Regular"), optional_label=True)
        keep_existing = tree.inputs.boolean("Keep Existing", True, description="Keep geometry already present above this modifier", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Alignment", default_closed=True):
            align_x = tree.inputs.menu("Align X", "Left", optional_label=True)
            align_y = tree.inputs.menu("Align Y", "Top Baseline", optional_label=True)
            pivot_point = tree.inputs.menu("Pivot Point", "Bottom Left")
        with tree.inputs.panel("Spacing", default_closed=True):
            character_spacing = tree.inputs.float("Character Spacing", 1.0, min_value=0.0)
            word_spacing = tree.inputs.float("Word Spacing", 1.0, min_value=0.0)
            line_spacing = tree.inputs.float("Line Spacing", 1.0, min_value=0.0)
        with tree.inputs.panel("Text Box", default_closed=True):
            overflow = tree.inputs.menu("Overflow", "Overflow", optional_label=True)
            width = tree.inputs.float("Width", 0.0, min_value=0.0, subtype="DISTANCE")
            height = tree.inputs.float("Height", 0.0, min_value=0.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Fails for the moment"):
            _index = g.Index().props(mute=True)
            reroute = g.Reroute().props(width=19.0, mute=True)
            _switch = SPWireOrientation(**{"Wire CP": reroute}).props(width=298.61, mute=True).o.isreversed.switch.geometry(reroute, SPSwitchCurveDirection(Geometry=reroute).props(width=298.61, mute=True)).props(mute=True)
        mesh_island = g.MeshIsland()
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        string_to_curves = g.StringToCurves(string=text, size=size, font=font, align_x=align_x, align_y=align_y, pivot_point=pivot_point, character_spacing=character_spacing, word_spacing=word_spacing, line_spacing=line_spacing, overflow=overflow, text_box_width=width, text_box_height=height).props(width=190.0)
        for_each = g.ForEachGeometryElementZone.instance(geometry=string_to_curves.o.curve_instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        for_each_1 = g.ForEachGeometryElementZone.instance(geometry=string_to_curves.o.curve_instances)
        outer_patch = for_each_1.generated_items.geometry(name="Outer Patch")
        iner_patches = for_each_1.generated_items.geometry(name="Iner Patches")
        sp_internal_curves_to_wires = SPInternalCurvesToWires(Geometry=g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)).props(width=298.61)
        material_pass_through = MaterialPassThrough(**{"Geom To paint": sp_internal_curves_to_wires, "Painted Geom": reroute_1}).props(width=236.83)
        g.GeometryToInstance(material_pass_through) >> geometry_2.input
        sp_internal_curves_to_wires_1 = SPInternalCurvesToWires(Geometry=g.RealizeInstances(geometry=for_each_1.input.o.element, realize_to_point_domain=True)).props(width=298.61)
        compare = g.Compare.integer.equal(mesh_island.o.island_index, SPDetectOuterWire(Geometry=sp_internal_curves_to_wires_1).props(width=160.0)).props(hide=True)
        reroute_4 = g.Reroute(input=g.Reroute(input=geometry_2.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Speed up with single wire"):
            sample_index = g.SampleIndex.point.integer(sp_internal_curves_to_wires_1, mesh_island.o.island_count).props(hide=True)
            boolean_math = (g.Compare.integer.equal(sample_index, 1).o.result | compare).props(hide=True)
        separate_geometry = g.SeparateGeometry.point(sp_internal_curves_to_wires_1, boolean_math)
        domain_size = g.DomainSize(separate_geometry.o.inverted).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        material_pass_through_1 = MaterialPassThrough(**{"Geom To paint": separate_geometry.o.selection, "Painted Geom": reroute_3}).props(width=236.83)
        sp_is_2d_bounding_box_inside_other = SPIs2DBoundingBoxInsideOther(Child=separate_geometry.o.inverted, Parent=separate_geometry.o.selection).props(width=236.83)
        boolean_math_1 = sp_is_2d_bounding_box_inside_other.o.intersects & (domain_size.o.point_count > 0).props(hide=True)
        material_pass_through_2 = MaterialPassThrough(**{"Geom To paint": g.SetGeometryName(geometry=separate_geometry.o.inverted, name="Iner Patch Edges"), "Painted Geom": reroute_3}).props(width=236.83)
        geometry_to_instance = g.GeometryToInstance(material_pass_through_2)
        switch_1 = boolean_math_1.switch.geometry(true=geometry_to_instance)
        join_geometry = g.JoinGeometry((material_pass_through_1, sp_is_2d_bounding_box_inside_other.o.intersects.switch.geometry(geometry_to_instance)))
        join_geometry >> outer_patch.input
        switch_1 >> iner_patches.input
        transform_geometry = g.TransformGeometry(geometry=reroute_2, scale=(1.0, 1.0, 0.0)).props(label="Flatten", width=140.0, hide=True)
        join_geometry_1 = g.JoinGeometry((g.Reroute(input=transform_geometry.o.geometry).props(width=19.0), outer_patch.output))
        join_geometry_2 = g.JoinGeometry((g.GeometryToInstance(g.SetGeometryName(geometry=join_geometry_1, name="Outer Patch")), iner_patches.output))
        (
            SPSetPatchInstanceType(Geometry=keep_existing.switch.geometry(reroute_4, join_geometry_2)).props(width=185.0)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(switch_1, "Output")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (381.36, -101.8), "Frame.004", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2476.17, -1002.03), None, (("Boolean", "Group.031", "Intersects"), ("Boolean#1", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (2269.68, -1310.5), None, (("A", "Domain Size", "Point Count"), )),
            "Compare.005": ("FunctionNodeCompare", (209.85, -36.21), "Frame.004", (("A", "Sample Index.003", "Value"), )),
            "Compare.010": ("FunctionNodeCompare", (1075.76, -880.34), None, (("A", "Mesh Island.005", "Island Index"), ("B", "Group.003", "Island Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (2271.0, -1271.54), None, (("Geometry", "Separate Geometry", "Inverted"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (303.21, -138.86), None, (("Geometry", "String to Curves.001", "Curve Instances"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-329.44, -609.29), None, (("Geometry", "String to Curves.001", "Curve Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1511.09, -125.63), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2872.39, -649.1), None, (("Iner Patches", "Switch.002", "Output"), ("Outer Patch", "Join Geometry.002", "Geometry"), )),
            "Frame": ("NodeFrame", (2997.15, -956.08), None, ()),
            "Frame.004": ("NodeFrame", (869.82, -596.61), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1295.25, -182.04), None, (("Geometry", "Group.028", "Output"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (2238.78, -1114.21), None, (("Geometry", "Group.029", "Output"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (3475.03, -609.57), None, (("Geometry", "Set Geometry Name.002", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (4160.97, -381.23), None, (("Geometry", "Switch", "Output"), )),
            "Group Input": ("NodeGroupInput", (-995.39, -308.05), None, ()),
            "Group Output": ("NodeGroupOutput", (4398.93, -391.0), None, (("Geometry", "Group", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (668.12, -162.36), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (73.85, -202.25), "Frame", (("Geometry", "Reroute.003", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (640.6, -876.99), None, (("Geometry", "Group.006", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (11.46, -715.31), None, (("Geometry", "Realize Instances.002", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (70.15, -87.08), "Frame", (("Wire CP", "Reroute.003", "Output"), )),
            "Group.028": ("GeometryNodeGroup", (1036.85, -159.71), None, (("Geom To paint", "Group.001", "Geometry"), ("Painted Geom", "Reroute.004", "Output"), )),
            "Group.029": ("GeometryNodeGroup", (1932.26, -1122.37), None, (("Geom To paint", "Set Geometry Name.001", "Geometry"), ("Painted Geom", "Reroute.002", "Output"), )),
            "Group.030": ("GeometryNodeGroup", (2176.78, -695.08), None, (("Geom To paint", "Separate Geometry", "Selection"), ("Painted Geom", "Reroute.002", "Output"), )),
            "Group.031": ("GeometryNodeGroup", (2161.04, -921.57), None, (("Child", "Separate Geometry", "Inverted"), ("Parent", "Separate Geometry", "Selection"), )),
            "Index": ("GeometryNodeInputIndex", (490.42, -36.29), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3114.51, -610.21), None, (("Geometry", "For Each Geometry Element Output.001", "Outer Patch"), ("Geometry", "Reroute", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3758.63, -733.78), None, (("Geometry", "For Each Geometry Element Output.001", "Iner Patches"), ("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2670.87, -697.78), None, (("Geometry", "Group.030", "Output"), ("Geometry", "Switch.004", "Output"), )),
            "Mesh Island.005": ("GeometryNodeInputMeshIsland", (647.05, -756.6), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (495.12, -157.64), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (-154.44, -686.03), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (2850.06, -380.44), None, (("Input", "Transform Geometry", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (3178.61, -482.54), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.002": ("NodeReroute", (1958.99, -594.45), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.003": ("NodeReroute", (35.21, -72.03), "Frame", ()),
            "Reroute.004": ("NodeReroute", (921.89, -371.2), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (2903.04, -228.55), None, (("Input", "For Each Geometry Element Output", "Geometry#1"), )),
            "Reroute.006": ("NodeReroute", (1904.5, -366.83), None, (("Input", "Reroute.004", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.38, -87.24), "Frame.004", (("Geometry", "Group.006", "Geometry"), ("Value", "Mesh Island.005", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1495.3, -723.29), None, (("Geometry", "Group.006", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Set Geometry Name.001": ("GeometryNodeSetGeometryName", (1741.37, -1157.91), None, (("Geometry", "Separate Geometry", "Inverted"), )),
            "Set Geometry Name.002": ("GeometryNodeSetGeometryName", (3294.3, -610.56), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (-660.56, -499.16), None, (("Align X", "Group Input", "Align X"), ("Align Y", "Group Input", "Align Y"), ("Character Spacing", "Group Input", "Character Spacing"), ("Font", "Group Input", "Font"), ("Line Spacing", "Group Input", "Line Spacing"), ("Overflow", "Group Input", "Overflow"), ("Pivot Point", "Group Input", "Pivot Point"), ("Size", "Group Input", "Size"), ("String", "Group Input", "Text"), ("Text Box Height", "Group Input", "Height"), ("Text Box Width", "Group Input", "Width"), ("Word Spacing", "Group Input", "Word Spacing"), )),
            "Switch": ("GeometryNodeSwitch", (3982.62, -378.26), None, (("False", "Reroute.001", "Output"), ("Switch", "Group Input", "Keep Existing"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (431.05, -127.73), "Frame", (("False", "Reroute.003", "Output"), ("Switch", "Group.007", "IsReversed"), ("True", "Group.002", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (2655.43, -1006.86), None, (("Switch", "Boolean Math.001", "Boolean"), ("True", "Geometry to Instance.001", "Instances"), )),
            "Switch.004": ("GeometryNodeSwitch", (2483.7, -836.31), None, (("False", "Geometry to Instance.001", "Instances"), ("Switch", "Group.031", "Intersects"), )),
            "Transform Geometry": ("GeometryNodeTransform", (2631.78, -369.51), None, (("Geometry", "Reroute.006", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (2870.71, -560.29), None, (("Output", "Switch.002", "Output"), )),
        }