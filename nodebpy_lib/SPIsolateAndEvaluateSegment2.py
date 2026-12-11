from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPIsolateAndEvaluateSegment2(CustomGeometryGroup):
    _name = "SP - Isolate and Evaluate Segment2"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_isolate_and_evaluate_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bundle = tree.inputs.bundle("Bundle")
        exists = tree.outputs.boolean("Exists")
        type = tree.outputs.integer("Type", description="0 Bezier, 1 Nurbs, 2 Arc, 3 Circle")
        cp = tree.outputs.geometry("CP")
        point_count = tree.outputs.integer("Point Count")
        position = tree.outputs.vector("Position")
        tangent = tree.outputs.vector("Tangent")
        normal = tree.outputs.vector("Normal")

        separate_bundle = g.SeparateBundle(bundle)
        object = separate_bundle.items.object("Object")
        segment = separate_bundle.items.integer("Segment")
        end_1 = separate_bundle.items.float("End 1")
        end_2 = separate_bundle.items.float("End 2")
        with g.Frame():
            object_info = g.ObjectInfo(object=object.output, transform_space="RELATIVE")
            with g.Frame():
                sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry}).props(width=295.0)
                sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=segment.output).props(width=295.0)
            with g.Frame("Is non-trimmed bezier surf"):
                compare = g.Compare.integer.equal(SPObjectTypeID(**{"Object Type": "Bezier Surface"}).props(width=172.72), SPObjectType(**{"Object Geometry": object_info.o.geometry}).props(width=172.72)).props(hide=True)
                compare_1 = g.Compare.integer.equal(g.DomainSize(geometry=sp_rebuild_contour_control_geom, component="INSTANCES").o.instance_count, 0).props(hide=True)
                boolean_math = (compare.o.result & compare_1).props(hide=True)
            with g.Frame():
                sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=295.0)
                sp_isolate_control_grid_side = SPIsolateControlGridSide(**{"Control Grid": sp_rebuild_patch_control_geom, "U Count": sp_rebuild_patch_control_geom.o.u_count, "V Count": sp_rebuild_patch_control_geom.o.v_count}, Side=segment.output).props(width=198.97)
            switch = boolean_math.switch.geometry(sp_isolate_segment_from_flat_list.o.segment, sp_isolate_control_grid_side)
        (object_info.o.scale > (0.0, 0.0, 0.0)).props(hide=True) >> exists
        sp_segment_info = SPSegmentInfo(**{"Segment CP": switch}).props(width=210.0)
        sp_crop_segment = SPCropSegment(Input=switch, **{"End 1": end_1.output, "End 2": end_2.output, "Segment Info": sp_segment_info}).props(width=254.76)
        reroute = g.Reroute(input=sp_crop_segment.o.output).props(width=19.0)
        separate_bundle_1 = g.SeparateBundle(sp_segment_info)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        point_count_1 = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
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
        reroute_1 = g.Reroute(input=point_count_1.output).props(width=19.0)
        g.Reroute(input=segment_type.output).props(width=19.0) >> type
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute, "Parameter Support": reroute}, Parameter=(g.Index().o.index / (reroute_1.o.output - 1).props(hide=True)).props(hide=True), **{"Segment Info": sp_segment_info}).props(width=177.6)
        with g.Frame("normal"):
            reroute_2 = g.Reroute(input=sp_segment_derivatives.o.velocity).props(width=19.0)
            vector_math = sp_segment_derivatives.o.acceleration.cross(reroute_2).props(hide=True).cross(reroute_2).props(hide=True)
            vector_math_1 = vector_math.normalize().props(hide=True)
        vector_math_2 = sp_segment_derivatives.o.velocity.normalize().props(hide=True)
        _join_geometry = g.JoinGeometry((g.ExtrudeMesh.vertices(switch, offset=vector_math_2), g.ExtrudeMesh.vertices(switch, offset=vector_math_1), g.ExtrudeMesh.vertices(switch, offset=vector_math_2.cross(vector_math_1))))
        _viewer = g.Viewer()

        reroute >> cp
        reroute_1 >> point_count
        sp_segment_derivatives >> position
        vector_math_2 >> tangent
        vector_math_1 >> normal

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (416.58, -260.94), "Frame.005", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (254.87, -120.57), "Frame.005", (("A", "Group.008", "ID"), ("B", "Group.007", "Type"), )),
            "Compare.001": ("FunctionNodeCompare", (244.41, -324.11), "Frame.005", (("A", "Domain Size", "Instance Count"), )),
            "Compare.002": ("FunctionNodeCompare", (1544.91, 162.03), None, (("A", "Object Info", "Scale"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (65.11, -314.49), "Frame.005", (("Geometry", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1820.62, -253.64), None, (("Mesh", "Switch", "Output"), ("Offset", "Vector Math.034", "Vector"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (1808.56, -490.06), None, (("Mesh", "Switch", "Output"), ("Offset", "Vector Math.033", "Vector"), )),
            "Extrude Mesh.002": ("GeometryNodeExtrudeMesh", (1819.34, -729.86), None, (("Mesh", "Switch", "Output"), ("Offset", "Vector Math", "Vector"), )),
            "Frame": ("NodeFrame", (207.53, -514.09), "Frame.004", ()),
            "Frame.001": ("NodeFrame", (77.29, 111.06), None, ()),
            "Frame.002": ("NodeFrame", (1485.89, -47.82), None, ()),
            "Frame.003": ("NodeFrame", (279.0, -849.62), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-1519.94, 561.09), None, ()),
            "Frame.005": ("NodeFrame", (525.18, -30.18), "Frame.004", ()),
            "Group Input": ("NodeGroupInput", (-1972.1, -198.91), None, ()),
            "Group Output": ("NodeGroupOutput", (1810.34, 192.38), None, (("CP", "Reroute.002", "Output"), ("Exists", "Compare.002", "Result"), ("Normal", "Vector Math.033", "Vector"), ("Point Count", "Reroute", "Output"), ("Position", "SP - Evaluate Segment.001", "Position"), ("Tangent", "Vector Math.034", "Vector"), ("Type", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (382.91, -62.73), "Frame.003", (("Control Grid", "SP - Rebuild Contour Control Geom.002", "Control Grid"), ("Side", "Separate Bundle", "Segment"), ("U Count", "SP - Rebuild Contour Control Geom.002", "U Count"), ("V Count", "SP - Rebuild Contour Control Geom.002", "V Count"), )),
            "Group.007": ("GeometryNodeGroup", (36.42, -175.08), "Frame.005", (("Object Geometry", "Object Info", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (30.19, -56.06), "Frame.005", ()),
            "Index": ("GeometryNodeInputIndex", (748.48, -174.55), "Frame.001", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (748.63, -247.01), "Frame.001", (("Value", "Reroute", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2195.81, -499.31), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Geometry", "Extrude Mesh.001", "Mesh"), ("Geometry", "Extrude Mesh.002", "Mesh"), )),
            "Math": ("ShaderNodeMath", (926.55, -234.9), "Frame.001", (("Value", "Index", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Object Info": ("GeometryNodeObjectInfo", (30.34, -553.93), "Frame.004", (("Object", "Separate Bundle", "Object"), )),
            "Reroute": ("NodeReroute", (689.07, -143.06), "Frame.001", (("Input", "Separate Bundle.002", "Point Count"), )),
            "Reroute.001": ("NodeReroute", (692.83, -114.73), "Frame.001", (("Input", "Separate Bundle.002", "Segment Type"), )),
            "Reroute.002": ("NodeReroute", (1048.78, -147.61), "Frame.001", (("Input", "SP - Crop Segment", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -94.54), "Frame.002", (("Input", "SP - Evaluate Segment.001", "Velocity"), )),
            "SP - Crop Segment": ("GeometryNodeGroup", (492.99, 413.29), None, (("End 1", "Separate Bundle", "End 1"), ("End 2", "Separate Bundle", "End 2"), ("Input", "Switch", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "SP - Evaluate Segment.001": ("GeometryNodeGroup", (1159.01, -50.31), "Frame.001", (("Control Geom", "Reroute.002", "Output"), ("Parameter", "Math", "Value"), ("Parameter Support", "Reroute.002", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "SP - Rebuild Contour Control Geom": ("GeometryNodeGroup", (30.15, -50.14), "Frame", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "SP - Rebuild Contour Control Geom.001": ("GeometryNodeGroup", (521.8, -115.09), "Frame", (("Segment", "Separate Bundle", "Segment"), ("Wires", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "SP - Rebuild Contour Control Geom.002": ("GeometryNodeGroup", (30.32, -30.01), "Frame.003", (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (30.34, -69.12), "Frame.001", (("Segment CP", "Switch", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1753.82, -180.07), None, (("Bundle", "Group Input", "Bundle"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (434.31, -97.75), "Frame.001", (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (1187.63, -632.16), "Frame.004", (("False", "SP - Rebuild Contour Control Geom.001", "Segment"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.005", "Selection"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1547.86, -816.74), None, (("Vector", "Vector Math.034", "Vector"), ("Vector#1", "Vector Math.033", "Vector"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (65.72, -39.83), "Frame.002", (("Vector", "SP - Evaluate Segment.001", "Acceleration"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (62.89, -83.19), "Frame.002", (("Vector", "Vector Math.030", "Vector"), ("Vector#1", "Reroute.009", "Output"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (62.89, -125.19), "Frame.002", (("Vector", "Vector Math.032", "Vector"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (1518.72, 23.15), None, (("Vector", "SP - Evaluate Segment.001", "Velocity"), )),
            "Viewer": ("GeometryNodeViewer", (948.06, 300.37), None, ()),
        }