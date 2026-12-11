from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPInitialGuessPatchPatchIntersection(CustomGeometryGroup):
    _name = "SP - Initial Guess Patch-Patch Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 270, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        patch_1 = tree.inputs.bundle("Patch 1")
        patch_2 = tree.inputs.bundle("Patch 2")
        resolution = tree.inputs.integer("Resolution", 16, min_value=0)
        selection = tree.outputs.geometry("Selection", description="The parts of the geometry in the selection")
        selection_1 = tree.outputs.geometry("Selection", description="The parts of the geometry in the selection")
        initial_guess_uv_1 = tree.outputs.vector("Initial Guess UV 1")
        initial_guess_uv_2 = tree.outputs.vector("Initial Guess UV 2")

        integer_math = resolution + 1
        named_attribute = g.NamedAttribute.vector("UVMap")
        sp_grid_mesh = SPGridMesh(**{"U Count": integer_math, "V Count": integer_math}).props(width=189.61)
        separate_bundle = g.SeparateBundle(patch_2)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        sp_evaluate_bezier_patch = SPEvaluateBezierPatch(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": sp_grid_mesh})
        bounding_box = g.BoundingBox(geometry=sp_evaluate_bezier_patch, use_radius=False)
        capture = g.CaptureAttribute.point(geometry=sp_evaluate_bezier_patch)
        uv_map = capture.items.vector(named_attribute.o.attribute, "UV Map")
        separate_bundle_1 = g.SeparateBundle(patch_1)
        grid_1 = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        u_count_1 = separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        v_count_1 = separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        sp_evaluate_bezier_patch_1 = SPEvaluateBezierPatch(**{"Control Grid": grid_1.output, "U Count": u_count_1.output, "V Count": v_count_1.output, "UV Mesh": sp_grid_mesh})
        bounding_box_1 = g.BoundingBox(geometry=sp_evaluate_bezier_patch_1, use_radius=False)
        capture_1 = g.CaptureAttribute.point(geometry=sp_evaluate_bezier_patch_1)
        uv_map_1 = capture_1.items.vector(named_attribute.o.attribute, "UV Map")
        compare = (g.GeometryProximity(sp_evaluate_bezier_patch).o.distance < (bounding_box_1.o.max - bounding_box_1.o.min).props(hide=True).length() / 32.0).props(hide=True)
        separate_geometry = (
            capture_1.o.geometry
            >> g.SeparateGeometry.face(selection=compare)
        )
        compare_1 = (g.GeometryProximity(sp_evaluate_bezier_patch_1).o.distance < (bounding_box.o.max - bounding_box.o.min).props(hide=True).length() / 32.0).props(hide=True)
        separate_geometry_1 = (
            capture.o.geometry
            >> g.SeparateGeometry.face(selection=compare_1)
        )
        with g.Frame("Sample UV"):
            sample_nearest_surface = g.SampleNearestSurface.vector(separate_geometry.o.selection, uv_map_1.output).props(width=150.0)
            sample_nearest_surface_1 = g.SampleNearestSurface.vector(separate_geometry_1.o.selection, uv_map.output).props(width=150.0)

        separate_geometry >> selection
        separate_geometry_1 >> selection_1
        sample_nearest_surface >> initial_guess_uv_1
        sample_nearest_surface_1 >> initial_guess_uv_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Bounding Box": ("GeometryNodeBoundBox", (-405.47, 361.6), None, (("Geometry", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (-406.46, 204.1), None, (("Geometry", "SP - Evaluate Bezier Patch.002", "3D Mesh"), )),
            "Capture Attribute.006": ("GeometryNodeCaptureAttribute", (338.52, -272.58), None, (("Geometry", "SP - Evaluate Bezier Patch.002", "3D Mesh"), ("UV Map", "Named Attribute", "Attribute"), )),
            "Capture Attribute.007": ("GeometryNodeCaptureAttribute", (329.26, -61.04), None, (("Geometry", "SP - Evaluate Bezier Patch", "3D Mesh"), ("UV Map", "Named Attribute", "Attribute"), )),
            "Compare": ("FunctionNodeCompare", (333.64, -210.03), None, (("A", "Geometry Proximity", "Distance"), ("B", "Math.002", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (326.64, 10.29), None, (("A", "Geometry Proximity.001", "Distance"), ("B", "Math.001", "Value"), )),
            "Frame.010": ("NodeFrame", (833.82, -30.14), None, ()),
            "Geometry Proximity": ("GeometryNodeProximity", (-170.9, -188.0), None, (("Geometry", "SP - Evaluate Bezier Patch", "3D Mesh"), )),
            "Geometry Proximity.001": ("GeometryNodeProximity", (-169.59, 41.94), None, (("Geometry", "SP - Evaluate Bezier Patch.002", "3D Mesh"), )),
            "Group Input": ("NodeGroupInput", (-1188.14, -135.94), None, ()),
            "Group Output": ("NodeGroupOutput", (1289.18, -57.93), None, (("Initial Guess UV 1", "Sample Nearest Surface", "Value"), ("Initial Guess UV 2", "Sample Nearest Surface.001", "Value"), ("Selection", "Separate Geometry.001", "Selection"), ("Selection#1", "Separate Geometry", "Selection"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-1014.61, -49.27), None, (("Value", "Group Input", "Resolution"), )),
            "Math.001": ("ShaderNodeMath", (119.23, 351.32), None, (("Value", "Vector Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (122.73, 181.47), None, (("Value", "Vector Math.005", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (4.58, -417.84), None, ()),
            "SP - Evaluate Bezier Patch": ("GeometryNodeGroup", (-604.01, -83.07), None, (("Control Grid", "Separate Bundle.001", "Grid"), ("U Count", "Separate Bundle.001", "U Count"), ("UV Mesh", "SP - Evaluate Bezier Patch.001", "Mesh"), ("V Count", "Separate Bundle.001", "V Count"), )),
            "SP - Evaluate Bezier Patch.001": ("GeometryNodeGroup", (-832.67, 208.06), None, (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math", "Value"), )),
            "SP - Evaluate Bezier Patch.002": ("GeometryNodeGroup", (-603.69, -277.93), None, (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Mesh", "SP - Evaluate Bezier Patch.001", "Mesh"), ("V Count", "Separate Bundle", "V Count"), )),
            "Sample Nearest Surface": ("GeometryNodeSampleNearestSurface", (30.21, -36.01), "Frame.010", (("Mesh", "Separate Geometry.001", "Selection"), ("Value", "Capture Attribute.007", "UV Map"), )),
            "Sample Nearest Surface.001": ("GeometryNodeSampleNearestSurface", (31.32, -265.14), "Frame.010", (("Mesh", "Separate Geometry", "Selection"), ("Value", "Capture Attribute.006", "UV Map"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-791.87, -331.46), None, (("Bundle", "Group Input", "Patch 2"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-798.48, -47.81), None, (("Bundle", "Group Input", "Patch 1"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (596.62, -215.84), None, (("Geometry", "Capture Attribute.006", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (597.39, -32.41), None, (("Geometry", "Capture Attribute.007", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-224.9, 306.28), None, (("Vector", "Bounding Box", "Max"), ("Vector#1", "Bounding Box", "Min"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-51.09, 359.75), None, (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-229.4, 142.05), None, (("Vector", "Bounding Box.001", "Max"), ("Vector#1", "Bounding Box.001", "Min"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (-47.59, 189.9), None, (("Vector", "Vector Math.004", "Vector"), )),
        }