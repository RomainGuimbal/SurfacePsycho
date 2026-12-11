import bpy
import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPlotDistanceFromMesh(CustomGeometryGroup):
    _name = "SP - Plot Distance from Mesh"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_plot_distance_from_mesh", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object")
        auto_color_range = tree.inputs.boolean("Auto Color Range", True, structure_type="SINGLE", force_non_field=True)
        range = tree.inputs.float("Range", 0.1, description="Maximum distance at which color is still affected by distance", min_value=0.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        color_increments = tree.inputs.float("Color increments", 0.005, min_value=0.0, max_value=100.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        gamma = tree.inputs.float("Gamma", 2.2, description="To improve contrast between color increments", min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        under_tolerance = tree.inputs.float("Under Tolerance", 0.0001, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        with tree.inputs.panel("Exagerate", default_closed=True):
            exagerate = tree.inputs.boolean("Exagerate", False, is_panel_toggle=True)
            scale = tree.inputs.float("Scale", 10.0, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Extremum Points", default_closed=True):
            extremum_points = tree.inputs.boolean("Extremum Points", False, is_panel_toggle=True)
            text_size = tree.inputs.float("Text Size", 0.05, min_value=0.0, subtype="DISTANCE")
            translation = tree.inputs.vector("Translation", (0.0, 0.0, 0.0), structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
            rotation = tree.inputs.rotation("Rotation", (math.pi / 2, 0.0, 0.0), structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Prepare"):
            separate_geometry = g.SeparateGeometry.edge(geometry, g.Compare.integer.equal(g.EdgeNeighbors(), 0))
        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        with g.Frame("Crop to bounding box"):
            bounding_box = g.BoundingBox(geometry=geometry, use_radius=False)
            position = g.Position()
            reroute = g.Reroute(input=range).props(width=19.0)
            separate_geometry_1 = g.SeparateGeometry.point(object_info.o.geometry, (position > bounding_box.o.min - reroute) & (position < bounding_box.o.max + reroute))
        with g.Frame("Raycast"):
            normal = g.Normal(True)
            reroute_1 = g.Reroute(input=range).props(width=19.0)
            reroute_2 = g.Reroute(input=separate_geometry_1.o.selection).props(width=19.0)
            raycast = g.Raycast.float(reroute_2, ray_direction=normal.o.normal, ray_length=reroute_1).props(width=150.0)
            raycast_1 = g.Raycast.float(reroute_2, ray_direction=((0.0, 0.0, 0.0) - normal.o.normal).props(hide=True), ray_length=reroute_1).props(width=150.0)
            capture = g.CaptureAttribute.point(geometry=separate_geometry.o.inverted)
            output = capture.items.float(raycast_1.o.is_hit.switch.float(raycast.o.hit_distance, raycast_1.o.hit_distance), "Output")
            output_002 = capture.items.boolean(raycast_1.o.is_hit, "Output.002")
            boolean = capture.items.boolean((raycast.o.is_hit | raycast_1.o.is_hit).props(hide=True), "Boolean")
            reroute_3 = g.Reroute(input=capture.o.geometry).props(width=19.0)
            math_1 = (output.output * output_002.output.switch.float(1.0, -1.0)).props(hide=True)
        with g.Frame("Min max"):
            with g.Frame("Argmax"):
                reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
                capture_1 = g.CaptureAttribute.point(geometry=reroute_4)
                index = capture_1.items.integer(g.Index(), "Index")
                domain_size = g.DomainSize(reroute_4).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                integer_math = domain_size.o.point_count - 1
                reroute_5 = g.Reroute(input=math_1).props(width=19.0)
                sort_elements = (
                    capture_1.o.geometry
                    >> g.SortElements.point(sort_weight=reroute_5)
                )
            with g.Frame("Max"):
                sample_index = g.SampleIndex.point.integer(sort_elements, index.output, integer_math)
                sample_index_1 = g.SampleIndex.point.float(sort_elements, reroute_5, integer_math)
            with g.Frame("Min"):
                sample_index_2 = g.SampleIndex.point.float(sort_elements, reroute_5)
                sample_index_3 = g.SampleIndex.point.integer(sort_elements, index.output)
        reroute_6 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        with g.Frame():
            math_2 = abs(sample_index_2.o.value).props(hide=True).max(abs(sample_index_1.o.value).props(hide=True)).props(hide=True)
        switch = auto_color_range.switch.float(range, math_2)
        with g.Frame("Not hit = max +1"):
            switch_1 = boolean.output.switch.float((switch + 1.0).props(hide=True), math_1)
        with g.Frame("Attributes"):
            set_material = (
                ((((g.StoreNamedAttribute.point.float(reroute_6, name="SP_distance", value=switch_1).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="SP_color_range", value=switch)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="increment", value=g.Reroute(input=color_increments).props(width=19.0))).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="gamma", value=g.Reroute(input=gamma).props(width=19.0))).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="tol", value=g.Reroute(input=under_tolerance).props(width=19.0))).props(width=140.0)
                >> g.SetMaterial(material=bpy.data.materials.get("SP - Plot Distance from Mesh"))
            )
        with g.Frame("Exagerate effect"):
            map_range = g.SampleIndex.point.float(reroute_6, switch_1, g.Index()).props(hide=True).o.value.map_range(from_max=math_2, clamp=False)
            reroute_7 = g.Reroute(input=set_material.o.geometry).props(width=19.0)
            set_position = g.SetPosition(geometry=reroute_7, offset=g.Normal().o.normal * (map_range * scale).props(hide=True))
            switch_2 = exagerate.switch.geometry(reroute_7, set_position)
        with g.Frame("Extremum labels"):
            reroute_8 = g.Reroute(input=translation).props(width=19.0)
            reroute_9 = g.Reroute(input=rotation).props(width=19.0)
            reroute_10 = g.Reroute(input=g.Reroute(input=text_size).props(width=19.0).o.output).props(width=19.0)
            with g.Frame("Text"):
                join_strings = g.JoinStrings((g.String("Max :"), (sample_index_1.o.value * 1000.0).to_string(1), g.String("mm")), delimiter=" ")
                string_to_curves = g.StringToCurves(string=join_strings, size=reroute_10, pivot_point="Bottom Left").props(width=190.0)
                fill_curve = g.FillCurve(string_to_curves)
            with g.Frame("Text"):
                join_strings_1 = g.JoinStrings((g.String("Min :"), (sample_index_2.o.value * 1000.0).to_string(1), g.String("mm")), delimiter=" ")
                string_to_curves_1 = g.StringToCurves(string=join_strings_1, size=reroute_10, pivot_point="Bottom Left").props(width=190.0)
                fill_curve_1 = g.FillCurve(string_to_curves_1)
            with g.Frame():
                reroute_11 = g.Reroute(input=switch_2).props(width=19.0)
                sample_index_4 = g.SampleIndex.point.vector(reroute_11, g.SampleIndex.point.vector(reroute_11, g.Position(), sample_index_3))
                points = g.Points(position=sample_index_4)
                instance_on_points = g.InstanceOnPoints(points=points, instance=fill_curve_1, rotation=g.Reroute(input=reroute_9.o.output).props(width=19.0))
                translate_instances = g.TranslateInstances(instances=instance_on_points, translation=g.Reroute(input=reroute_8.o.output).props(width=19.0), local_space=False)
                join_geometry = g.JoinGeometry((translate_instances, g.InstanceOnPoints(points=points, instance=g.IcoSphere(0.01))))
            with g.Frame():
                reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
                sample_index_5 = g.SampleIndex.point.vector(reroute_12, g.SampleIndex.point.vector(reroute_12, g.Position(), sample_index))
                points_1 = g.Points(position=sample_index_5)
                instance_on_points_1 = g.InstanceOnPoints(points=points_1, instance=fill_curve, rotation=g.Reroute(input=reroute_9.o.output).props(width=19.0))
                translate_instances_1 = g.TranslateInstances(instances=instance_on_points_1, translation=g.Reroute(input=reroute_8.o.output).props(width=19.0), local_space=False)
                join_geometry_1 = g.JoinGeometry((translate_instances_1, g.InstanceOnPoints(points=points_1, instance=g.IcoSphere(0.01))))
            switch_3 = g.Reroute(input=extremum_points).props(width=19.0).o.output.switch.geometry(true=g.JoinGeometry((join_geometry, join_geometry_1)))
        (
            g.IsViewport().o.is_viewport.switch.geometry(geometry, g.JoinGeometry((switch_2, separate_geometry.o.selection, switch_3)))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (650.89, -142.32), "Frame.017", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (632.72, -216.03), "Frame.002", (("Boolean", "Raycast", "Is Hit"), ("Boolean#1", "Raycast.001", "Is Hit"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (30.13, -163.73), "Frame.017", (("Geometry", "Group Input", "Geometry"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (885.64, -118.86), "Frame.002", (("Boolean", "Boolean Math.001", "Boolean"), ("Geometry", "Separate Geometry.001", "Inverted"), ("Output", "Switch", "Output"), ("Output.002", "Raycast.001", "Is Hit"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (207.08, -47.97), "Frame.012", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.002", "Index"), )),
            "Compare": ("FunctionNodeCompare", (475.14, -36.19), "Frame.017", (("A", "Position.002", "Position"), ("B", "Vector Math.002", "Vector"), )),
            "Compare.001": ("FunctionNodeCompare", (475.51, -212.82), "Frame.017", (("A", "Position.002", "Position"), ("B", "Vector Math.003", "Vector"), )),
            "Compare.003": ("FunctionNodeCompare", (216.38, -36.25), "Frame", (("A", "Edge Neighbors", "Face Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (160.27, -224.52), "Frame.012", (("Geometry", "Reroute.005", "Output"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (30.01, -93.87), "Frame", ()),
            "Fill Curve": ("GeometryNodeFillCurve", (775.5, -94.41), "Frame.001", (("Curve", "String to Curves", "Curve Instances"), )),
            "Fill Curve.001": ("GeometryNodeFillCurve", (775.21, -94.36), "Frame.010", (("Curve", "String to Curves.001", "Curve Instances"), )),
            "Frame": ("NodeFrame", (-814.76, 319.8), None, ()),
            "Frame.001": ("NodeFrame", (276.73, -2040.33), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (-864.0, -434.08), None, ()),
            "Frame.003": ("NodeFrame", (2549.12, 799.45), None, ()),
            "Frame.004": ("NodeFrame", (481.08, -1322.48), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (3370.39, -155.11), None, ()),
            "Frame.006": ("NodeFrame", (709.94, -546.39), "Frame.008", ()),
            "Frame.007": ("NodeFrame", (2511.0, 437.86), None, ()),
            "Frame.008": ("NodeFrame", (855.0, -430.34), None, ()),
            "Frame.009": ("NodeFrame", (716.29, -36.04), "Frame.008", ()),
            "Frame.010": ("NodeFrame", (221.14, -826.91), "Frame.005", ()),
            "Frame.011": ("NodeFrame", (425.5, -109.07), "Frame.005", ()),
            "Frame.012": ("NodeFrame", (30.18, -327.0), "Frame.008", ()),
            "Frame.013": ("NodeFrame", (1886.29, -372.92), None, ()),
            "Frame.014": ("NodeFrame", (2180.65, 276.39), None, ()),
            "Frame.017": ("NodeFrame", (-1987.41, -534.67), None, ()),
            "Group Input": ("NodeGroupInput", (-2179.01, 125.54), None, ()),
            "Group Output": ("NodeGroupOutput", (6278.58, 16.78), None, (("Geometry", "Switch.005", "Output"), )),
            "Ico Sphere": ("GeometryNodeMeshIcoSphere", (601.14, -404.29), "Frame.004", ()),
            "Ico Sphere.001": ("GeometryNodeMeshIcoSphere", (600.85, -404.24), "Frame.011", ()),
            "Index": ("GeometryNodeInputIndex", (30.4, -36.17), "Frame.003", ()),
            "Index.002": ("GeometryNodeInputIndex", (29.94, -130.41), "Frame.012", ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (829.74, -30.22), "Frame.004", (("Instance", "Fill Curve", "Mesh"), ("Points", "Points", "Points"), ("Rotation", "Reroute.008", "Output"), )),
            "Instance on Points.001": ("GeometryNodeInstanceOnPoints", (824.68, -326.59), "Frame.004", (("Instance", "Ico Sphere", "Mesh"), ("Points", "Points", "Points"), )),
            "Instance on Points.002": ("GeometryNodeInstanceOnPoints", (829.45, -30.17), "Frame.011", (("Instance", "Fill Curve.001", "Mesh"), ("Points", "Points.001", "Points"), ("Rotation", "Reroute.013", "Output"), )),
            "Instance on Points.003": ("GeometryNodeInstanceOnPoints", (824.39, -326.54), "Frame.011", (("Instance", "Ico Sphere.001", "Mesh"), ("Points", "Points.001", "Points"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (341.81, -279.73), "Frame.012", (("Value", "Domain Size", "Point Count"), )),
            "Is Viewport": ("GeometryNodeIsViewport", (5778.57, 120.84), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (5796.71, -9.26), None, (("Geometry", "Separate Geometry.001", "Selection"), ("Geometry", "Switch.003", "Output"), ("Geometry", "Switch.004", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1228.67, -187.76), "Frame.004", (("Geometry", "Instance on Points.001", "Instances"), ("Geometry", "Translate Instances", "Instances"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1228.38, -187.71), "Frame.011", (("Geometry", "Instance on Points.003", "Instances"), ("Geometry", "Translate Instances.001", "Instances"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (1994.95, -461.5), "Frame.005", (("Geometry", "Join Geometry.001", "Geometry"), ("Geometry", "Join Geometry.002", "Geometry"), )),
            "Join Strings": ("GeometryNodeStringJoin", (368.54, -118.84), "Frame.001", (("Strings", "String", "String"), ("Strings", "String.001", "String"), ("Strings", "Value to String", "String"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (368.24, -118.79), "Frame.010", (("Strings", "String.002", "String"), ("Strings", "String.003", "String"), ("Strings", "Value to String.001", "String"), )),
            "Map Range": ("ShaderNodeMapRange", (299.55, -58.69), "Frame.003", (("From Max", "Math.007", "Value"), ("Value", "Sample Index.004", "Value"), )),
            "Math": ("ShaderNodeMath", (547.98, -148.96), "Frame.003", (("Value", "Map Range", "Result"), ("Value#1", "Group Input", "Scale"), )),
            "Math.001": ("ShaderNodeMath", (30.42, -207.68), "Frame.014", (("Value", "Switch.002", "Output"), )),
            "Math.002": ("ShaderNodeMath", (30.36, -72.68), "Frame.013", (("Value", "Sample Index.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1286.5, -204.58), "Frame.002", (("Value", "Capture Attribute", "Output"), ("Value#1", "Switch.001", "Output"), )),
            "Math.004": ("ShaderNodeMath", (30.24, -98.05), "Frame.001", (("Value", "Sample Index.003", "Value"), )),
            "Math.005": ("ShaderNodeMath", (29.95, -98.01), "Frame.010", (("Value", "Sample Index.005", "Value"), )),
            "Math.006": ("ShaderNodeMath", (31.26, -33.97), "Frame.013", (("Value", "Sample Index.005", "Value"), )),
            "Math.007": ("ShaderNodeMath", (190.01, -52.01), "Frame.013", (("Value", "Math.006", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Normal": ("GeometryNodeInputNormal", (29.94, -420.74), "Frame.002", ()),
            "Normal.001": ("GeometryNodeInputNormal", (552.66, -43.55), "Frame.003", ()),
            "Object Info": ("GeometryNodeObjectInfo", (-1737.77, -260.43), None, (("Object", "Group Input", "Object"), )),
            "Points": ("GeometryNodePoints", (573.24, -157.19), "Frame.004", (("Position", "Sample Index.001", "Value"), )),
            "Points.001": ("GeometryNodePoints", (572.95, -157.15), "Frame.011", (("Position", "Sample Index.008", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.21, -221.09), "Frame.004", ()),
            "Position.001": ("GeometryNodeInputPosition", (29.92, -221.04), "Frame.011", ()),
            "Position.002": ("GeometryNodeInputPosition", (243.64, -55.63), "Frame.017", ()),
            "Raycast": ("GeometryNodeRaycast", (342.94, -35.97), "Frame.002", (("Ray Direction", "Normal", "Normal"), ("Ray Length", "Reroute.017", "Output"), ("Target Geometry", "Reroute.016", "Output"), )),
            "Raycast.001": ("GeometryNodeRaycast", (343.91, -377.82), "Frame.002", (("Ray Direction", "Vector Math.004", "Vector"), ("Ray Length", "Reroute.017", "Output"), ("Target Geometry", "Reroute.016", "Output"), )),
            "Reroute": ("NodeReroute", (899.34, -243.87), "Frame.003", (("Input", "Set Material", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (331.34, -208.5), "Frame.012", (("Input", "Math.003", "Value"), )),
            "Reroute.002": ("NodeReroute", (35.21, -86.77), "Frame.005", (("Input", "Group Input", "Translation"), )),
            "Reroute.003": ("NodeReroute", (164.92, -86.27), "Frame.004", (("Input", "Reroute.012", "Output"), )),
            "Reroute.004": ("NodeReroute", (1135.67, 263.86), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.005": ("NodeReroute", (131.81, -41.06), "Frame.012", (("Input", "Reroute.010", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -119.77), "Frame.005", (("Input", "Group Input", "Rotation"), )),
            "Reroute.007": ("NodeReroute", (38.38, -41.06), "Frame.005", (("Input", "Group Input", "Extremum Points"), )),
            "Reroute.008": ("NodeReroute", (72.75, -138.98), "Frame.004", (("Input", "Reroute.006", "Output"), )),
            "Reroute.009": ("NodeReroute", (174.39, -1714.96), "Frame.005", (("Input", "Reroute.014", "Output"), )),
            "Reroute.010": ("NodeReroute", (1446.69, -88.85), "Frame.002", (("Input", "Capture Attribute", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (72.75, -105.98), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.012": ("NodeReroute", (164.63, -86.22), "Frame.011", (("Input", "Switch.003", "Output"), )),
            "Reroute.013": ("NodeReroute", (72.46, -138.93), "Frame.011", (("Input", "Reroute.006", "Output"), )),
            "Reroute.014": ("NodeReroute", (37.43, -65.67), "Frame.005", (("Input", "Group Input", "Text Size"), )),
            "Reroute.015": ("NodeReroute", (72.46, -105.93), "Frame.011", (("Input", "Reroute.002", "Output"), )),
            "Reroute.016": ("NodeReroute", (175.32, -189.54), "Frame.002", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.017": ("NodeReroute", (159.18, -243.31), "Frame.002", (("Input", "Group Input", "Range"), )),
            "Reroute.018": ("NodeReroute", (145.01, -263.37), "Frame.007", (("Input", "Group Input", "Under Tolerance"), )),
            "Reroute.019": ("NodeReroute", (150.37, -251.52), "Frame.007", (("Input", "Group Input", "Gamma"), )),
            "Reroute.020": ("NodeReroute", (159.32, -236.16), "Frame.007", (("Input", "Group Input", "Color increments"), )),
            "Reroute.021": ("NodeReroute", (193.73, -351.7), "Frame.017", (("Input", "Group Input", "Range"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (238.75, -133.85), "Frame.004", (("Geometry", "Reroute.003", "Output"), ("Index", "Sample Index.002", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (410.72, -139.95), "Frame.004", (("Geometry", "Reroute.003", "Output"), ("Value", "Sample Index", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (34.89, -35.97), "Frame.006", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Capture Attribute.001", "Index"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (30.24, -243.52), "Frame.006", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Reroute.001", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (35.44, -120.25), "Frame.003", (("Geometry", "Reroute.004", "Output"), ("Index", "Index", "Index"), ("Value", "Switch.006", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (30.29, -245.67), "Frame.009", (("Geometry", "Sort Elements", "Geometry"), ("Value", "Reroute.001", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (31.06, -35.79), "Frame.009", (("Geometry", "Sort Elements", "Geometry"), ("Value", "Capture Attribute.001", "Index"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (238.46, -133.8), "Frame.011", (("Geometry", "Reroute.012", "Output"), ("Index", "Sample Index.006", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (410.43, -139.91), "Frame.011", (("Geometry", "Reroute.012", "Output"), ("Value", "Sample Index.007", "Value"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (834.5, -38.31), "Frame.017", (("Geometry", "Object Info", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (414.2, -85.04), "Frame", (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.003", "Result"), )),
            "Set Material": ("GeometryNodeSetMaterial", (898.69, -98.7), "Frame.007", (("Geometry", "Store Named Attribute.006", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (951.32, -97.13), "Frame.003", (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.001", "Vector"), )),
            "Sort Elements": ("GeometryNodeSortElements", (371.81, -40.07), "Frame.012", (("Geometry", "Capture Attribute.001", "Geometry"), ("Sort Weight", "Reroute.001", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (30.0, -43.02), "Frame.007", (("Geometry", "Reroute.004", "Output"), ("Value", "Switch.006", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (190.5, -40.43), "Frame.007", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Switch.002", "Output"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (370.72, -36.05), "Frame.007", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Reroute.020", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (550.71, -40.79), "Frame.007", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Reroute.019", "Output"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (711.93, -56.15), "Frame.007", (("Geometry", "Store Named Attribute.005", "Geometry"), ("Value", "Reroute.018", "Output"), )),
            "String": ("FunctionNodeInputString", (203.31, -222.29), "Frame.001", ()),
            "String to Curves": ("GeometryNodeStringToCurves", (544.12, -59.99), "Frame.001", (("Size", "Reroute.009", "Output"), ("String", "Join Strings", "String"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (543.83, -59.94), "Frame.010", (("Size", "Reroute.009", "Output"), ("String", "Join Strings.001", "String"), )),
            "String.001": ("FunctionNodeInputString", (188.22, -36.17), "Frame.001", ()),
            "String.002": ("FunctionNodeInputString", (203.02, -222.24), "Frame.010", ()),
            "String.003": ("FunctionNodeInputString", (187.93, -36.12), "Frame.010", ()),
            "Switch": ("GeometryNodeSwitch", (624.98, -356.11), "Frame.002", (("False", "Raycast", "Hit Distance"), ("Switch", "Raycast.001", "Is Hit"), ("True", "Raycast.001", "Hit Distance"), )),
            "Switch.001": ("GeometryNodeSwitch", (1075.56, -227.41), "Frame.002", (("Switch", "Capture Attribute", "Output.002"), )),
            "Switch.002": ("GeometryNodeSwitch", (2217.12, 17.54), None, (("False", "Group Input", "Range"), ("Switch", "Group Input", "Auto Color Range"), ("True", "Math.007", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1126.84, -151.11), "Frame.003", (("False", "Reroute", "Output"), ("Switch", "Group Input", "Exagerate"), ("True", "Set Position", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (2120.74, -43.32), "Frame.005", (("Switch", "Reroute.007", "Output"), ("True", "Join Geometry.003", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (6098.87, 61.86), None, (("False", "Group Input.001", "Geometry"), ("Switch", "Is Viewport", "Is Viewport"), ("True", "Join Geometry", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (36.63, -35.98), "Frame.014", (("False", "Math.001", "Value"), ("Switch", "Capture Attribute", "Boolean"), ("True", "Math.003", "Value"), )),
            "Translate Instances": ("GeometryNodeTranslateInstances", (1009.79, -34.65), "Frame.004", (("Instances", "Instance on Points", "Instances"), ("Translation", "Reroute.011", "Output"), )),
            "Translate Instances.001": ("GeometryNodeTranslateInstances", (1009.49, -34.61), "Frame.011", (("Instances", "Instance on Points.002", "Instances"), ("Translation", "Reroute.015", "Output"), )),
            "Value to String": ("FunctionNodeValueToString", (196.26, -92.18), "Frame.001", (("Value", "Math.004", "Value"), )),
            "Value to String.001": ("FunctionNodeValueToString", (195.97, -92.13), "Frame.010", (("Value", "Math.005", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (728.25, -36.24), "Frame.003", (("Scale", "Math", "Value"), ("Vector", "Normal.001", "Normal"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (237.4, -135.12), "Frame.017", (("Vector", "Bounding Box", "Min"), ("Vector#1", "Reroute.021", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (237.24, -277.57), "Frame.017", (("Vector", "Bounding Box", "Max"), ("Vector#1", "Reroute.021", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (134.01, -613.27), "Frame.002", (("Vector#1", "Normal", "Normal"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (5513.01, 595.34),
                "parent": None,
                "links": [
                    ("Geometry", "Switch.005", "False"),
                ],
            },
        ]