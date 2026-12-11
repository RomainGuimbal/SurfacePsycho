from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPTubeCompound import SPTubeCompound


class SPTubesCompound(CustomGeometryGroup):
    _name = "SP - Tubes Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_tubes_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 0.5, hide_value=True, subtype="DISTANCE")
        thickness = tree.inputs.float("Thickness", 0.1, min_value=0.0, hide_value=True, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        get_geometry_component = (
            (geometry >> g.RemoveNamedAttribute(name="Weight")).props(warning_propagation="NONE")
            >> g.GetGeometryComponent()
        )
        for_each = g.ForEachGeometryElementZone.edge(geometry=get_geometry_component.o.component)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        reroute = g.Reroute(input=radius).props(width=19.0)
        reroute_1 = g.Reroute(input=thickness).props(width=19.0)
        with g.Frame():
            math_1 = (reroute.o.output - reroute.o.output.min(reroute_1).props(hide=True)).props(width=144.77, hide=True)
        with g.Frame("Gizmos"):
            separate_geometry = g.SeparateGeometry.edge(get_geometry_component.o.component, g.Compare.integer.equal(g.Index(), 0))
            with g.Frame():
                position = g.Position()
                reroute_2 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
                sample_index = g.SampleIndex.point.vector(reroute_2, position)
                sample_index_1 = g.SampleIndex.point.vector(reroute_2, position, 1)
                mix = g.Mix.vector(0.5, sample_index, sample_index_1).props(hide=True)
                align_rotation_to_vector = g.AlignRotationToVector(vector=(sample_index_1.o.value - sample_index).props(hide=True)).props(hide=True)
            with g.Frame():
                reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_4 = g.Reroute(input=mix.o.result_vector).props(width=19.0)
                reroute_5 = g.Reroute(input=align_rotation_to_vector.o.rotation).props(width=19.0)
                rotate_vector = g.CombineXYZ(reroute_3).props(hide=True).o.vector.rotate(reroute_5)
                rotate_vector_1 = g.CombineXYZ(y=g.Reroute(input=reroute_3.o.output).props(width=19.0)).props(hide=True).o.vector.rotate(reroute_5)
                rotate_vector_2 = g.CombineXYZ(g.Reroute(input=math_1).props(width=19.0)).props(hide=True).o.vector.rotate(reroute_5)
                _linear_gizmo = g.LinearGizmo(value=(reroute_3,), position=(reroute_4.o.output + rotate_vector).props(hide=True), direction=rotate_vector, draw_style="BOX").props(pin_gizmo=True)
                _linear_gizmo_1 = g.LinearGizmo(value=(g.Reroute(input=reroute_1.o.output).props(width=19.0),), position=(reroute_4.o.output + rotate_vector_1).props(hide=True), direction=rotate_vector_1, color_id="SECONDARY", draw_style="BOX").props(pin_gizmo=True)
                _vector_math = (rotate_vector + g.Reroute(input=sample_index.o.value).props(width=19.0)).props(hide=True)
                _vector_math_1 = (reroute_4.o.output + rotate_vector_2).props(hide=True)
        sp_tube_compound = SPTubeCompound(Geometry=for_each.input.o.element, Radius=reroute, Thickness=reroute_1).props(width=162.0)
        sp_tube_compound >> geometry_2.input
        join_geometry = g.JoinGeometry((g.JoinGeometry((get_geometry_component.o.geometry, geometry_2.output)), get_geometry_component.o.component))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector.002": ("FunctionNodeAlignRotationToVector", (658.78, -136.33), "Frame.002", (("Vector", "Vector Math.001", "Vector"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (207.41, -131.2), "Frame", (("X", "Reroute.017", "Output"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (172.08, -434.65), "Frame", (("Y", "Reroute.003", "Output"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (169.7, -486.13), "Frame", (("X", "Reroute.004", "Output"), )),
            "Compare": ("FunctionNodeCompare", (216.61, -224.68), "Frame.005", (("A", "Index", "Index"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (348.97, -107.48), None, (("Geometry", "Get Geometry Component", "Component"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (770.06, -103.38), None, (("Geometry", "SP - Tube Compound", "Geometry"), )),
            "Frame": ("NodeFrame", (1465.79, -36.04), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (581.82, -64.74), "Frame.005", ()),
            "Frame.004": ("NodeFrame", (-258.35, 68.61), None, ()),
            "Frame.005": ("NodeFrame", (-973.59, 826.98), None, ()),
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (-1039.56, -289.97), None, (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1430.36, -156.39), None, ()),
            "Group Output": ("NodeGroupOutput", (1839.95, -323.28), None, (("Geometry", "Join Geometry.009", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (30.33, -245.9), "Frame.005", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1268.89, -302.55), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Geometry", "Get Geometry Component", "Geometry"), )),
            "Join Geometry.009": ("GeometryNodeJoinGeometry", (1524.81, -325.59), None, (("Geometry", "Get Geometry Component", "Component"), ("Geometry", "Join Geometry", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (791.46, -30.38), "Frame", (("Direction", "Rotate Vector.001", "Vector"), ("Position", "Vector Math.003", "Vector"), ("Value", "Reroute.017", "Output"), )),
            "Linear Gizmo.001": ("GeometryNodeGizmoLinear", (763.73, -284.97), "Frame", (("Direction", "Rotate Vector.002", "Vector"), ("Position", "Vector Math.005", "Vector"), ("Value", "Reroute.011", "Output"), )),
            "Math": ("ShaderNodeMath", (33.3, -34.14), "Frame.004", (("Value", "Reroute.009", "Output"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (30.07, -76.37), "Frame.004", (("Value", "Reroute.009", "Output"), ("Value#1", "Reroute.010", "Output"), )),
            "Mix": ("ShaderNodeMix", (457.91, -259.88), "Frame.002", (("A#1", "Sample Index", "Value"), ("B#1", "Sample Index.001", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.36, -281.68), "Frame.002", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (-1244.43, -299.89), None, (("Geometry", "Group Input", "Geometry"), )),
            "Reroute": ("NodeReroute", (200.72, -250.63), "Frame", (("Input", "Align Rotation to Vector.002", "Rotation"), )),
            "Reroute.003": ("NodeReroute", (55.11, -161.51), "Frame", (("Input", "Reroute.017", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -174.58), "Frame", (("Input", "Math", "Value"), )),
            "Reroute.005": ("NodeReroute", (178.7, -176.63), "Frame.002", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.007": ("NodeReroute", (214.46, -218.75), "Frame", (("Input", "Mix", "Result#1"), )),
            "Reroute.008": ("NodeReroute", (199.99, -273.68), "Frame", (("Input", "Sample Index", "Value"), )),
            "Reroute.009": ("NodeReroute", (-691.66, -158.58), None, (("Input", "Group Input", "Radius"), )),
            "Reroute.010": ("NodeReroute", (-696.09, -181.84), None, (("Input", "Group Input", "Thickness"), )),
            "Reroute.011": ("NodeReroute", (59.88, -143.93), "Frame", (("Input", "Reroute.010", "Output"), )),
            "Reroute.017": ("NodeReroute", (39.42, -107.26), "Frame", (("Input", "Reroute.009", "Output"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (375.04, -154.58), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.003", "Vector"), )),
            "Rotate Vector.002": ("FunctionNodeRotateVector", (388.35, -400.78), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.004", "Vector"), )),
            "Rotate Vector.003": ("FunctionNodeRotateVector", (387.5, -479.41), "Frame", (("Rotation", "Reroute", "Output"), ("Vector", "Combine XYZ.005", "Vector"), )),
            "SP - Tube Compound": ("GeometryNodeGroup", (572.1, -147.22), None, (("Geometry", "For Each Geometry Element Input", "Element"), ("Radius", "Reroute.009", "Output"), ("Thickness", "Reroute.010", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (266.21, -49.96), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (260.41, -263.43), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (402.57, -204.1), "Frame.005", (("Geometry", "Get Geometry Component", "Component"), ("Selection", "Compare", "Result"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (459.39, -212.34), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (576.74, -155.63), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (580.77, -478.1), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (578.03, -194.92), "Frame", (("Vector", "Rotate Vector.001", "Vector"), ("Vector#1", "Reroute.008", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (579.92, -521.03), "Frame", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Rotate Vector.003", "Vector"), )),
        }