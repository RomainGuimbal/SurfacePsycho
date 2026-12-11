from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPEvaluateExtrusionSurface(CustomGeometryGroup):
    _name = "SP - Evaluate Extrusion Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_evaluate_extrusion_surface", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        offset = tree.inputs.vector("Offset", (0.0, 0.0, 0.0), hide_value=True, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        flip_faces = tree.inputs.boolean("Flip faces", True, hide_value=True, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        geometry = tree.outputs.geometry("Geometry")
        clamped = tree.outputs.boolean("Clamped")
        periodic = tree.outputs.boolean("Periodic")

        reroute = g.Reroute(input=offset).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=flip_faces).props(width=19.0).o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(uv_mesh, g.Position().props(width=100.0, hide=True), g.Index().props(width=100.0, hide=True)).props(hide=True)
        sample_index_1 = g.SampleIndex.spline.boolean(g.MeshToCurve(segment_cp).props(hide=True), g.IsSplineCyclic())
        reroute_2 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        (~reroute_2.o.output).props(width=100.0, hide=True) >> clamped
        separate_bundle = g.SeparateBundle(g.Reroute(input=segment_info).props(width=19.0))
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
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_cp, "Parameter Support": uv_mesh}, Parameter=sample_index.o.value.x, **{"[0,1] Range": False, "Segment Info": segment_info})
        vector_math = (sp_segment_derivatives.o.position + reroute.o.output * sample_index.o.value.y).props(hide=True)
        vector_math_1 = sp_segment_derivatives.o.velocity.normalize().props(width=100.0, hide=True).cross(reroute.o.output.normalize().props(width=100.0, hide=True)).props(width=116.44, hide=True)
        switch = (reroute_1.o.output ^ (min_parameter.output > max_parameter.output).props(hide=True)).switch.vector(vector_math_1, ((0.0, 0.0, 0.0) - vector_math_1).props(width=100.0, hide=True))
        (
            g.SetPosition(geometry=uv_mesh, position=vector_math)
            >> g.SetMeshNormal.free(custom_normal=switch)
            >> g.FlipFaces(selection=reroute_1)
            >> geometry
        )
        viewer = g.Viewer()
        viewer.items.geometry(uv_mesh, "UV Mesh")

        reroute_2 >> periodic

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (2265.37, 61.08), None, (("Boolean", "Reroute.003", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1417.0, 488.22), None, (("Boolean", "Reroute.002", "Output"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (1247.85, 399.42), None, (("A", "Separate Bundle", "Min Parameter"), ("B", "Separate Bundle", "Max Parameter"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (2106.29, 159.5), None, (("Mesh", "Set Mesh Normal", "Mesh"), ("Selection", "Reroute.002", "Output"), )),
            "Group Input": ("NodeGroupInput", (-317.16, -47.41), None, ()),
            "Group Output": ("NodeGroupOutput", (2394.11, 106.17), None, (("Clamped", "Boolean Math", "Boolean"), ("Geometry", "Flip Faces", "Mesh"), ("Periodic", "Reroute.003", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-154.3, -278.47), None, ()),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (1885.61, -113.22), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1887.89, -81.31), None, (("Mesh", "Group Input", "Segment CP"), )),
            "Position": ("GeometryNodeInputPosition", (-154.3, -240.54), None, ()),
            "Reroute": ("NodeReroute", (1025.39, -165.73), None, (("Input", "Group Input", "Flip faces"), )),
            "Reroute.001": ("NodeReroute", (492.0, -107.44), None, (("Input", "Group Input", "Offset"), )),
            "Reroute.002": ("NodeReroute", (1234.97, 106.54), None, (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (2240.55, 27.03), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.004": ("NodeReroute", (426.32, 363.26), None, (("Input", "Group Input", "Segment Info"), )),
            "SP - Derivatives at Segment Parameters": ("GeometryNodeGroup", (440.0, 320.0), None, (("Control Geom", "Group Input", "Segment CP"), ("Parameter", "Separate XYZ", "X"), ("Parameter Support", "Group Input", "UV Mesh"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-7.4, -256.38), None, (("Geometry", "Group Input", "UV Mesh"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (2051.24, 19.77), None, (("Geometry", "Mesh to Curve", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1030.07, 443.66), None, (("Bundle", "Reroute.004", "Output"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (156.65, -185.84), None, (("Vector", "Sample Index", "Value"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (1890.86, 249.58), None, (("Custom Normal", "Switch", "Output"), ("Mesh", "Set Position", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (1176.74, -108.98), None, (("Geometry", "Group Input", "UV Mesh"), ("Position", "Vector Math.001", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (1703.37, 345.9), None, (("False", "Vector Math.002", "Vector"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Vector Math.005", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (623.42, -225.6), None, (("Scale", "Separate XYZ", "Y"), ("Vector", "Reroute.001", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (813.92, -207.46), None, (("Vector", "SP - Derivatives at Segment Parameters", "Position"), ("Vector#1", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (949.65, 254.08), None, (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (813.9, 233.36), None, (("Vector", "Reroute.001", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (814.19, 276.46), None, (("Vector", "SP - Derivatives at Segment Parameters", "Velocity"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1098.73, 230.02), None, (("Vector#1", "Vector Math.002", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (-135.29, 62.94), None, (("UV Mesh", "Group Input", "UV Mesh"), )),
        }