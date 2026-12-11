from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPNearestPointOnBezierPatch import SPNearestPointOnBezierPatch
from nodebpy_lib.utils.SPIsAlreadyMeshed import SPIsAlreadyMeshed
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPShrinkwrapBezierPatch(CustomGeometryGroup):
    _name = "SP - Shrinkwrap Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_project_curve_on_bezier_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_patch = tree.inputs.object("Target Patch", optional_label=True)
        influence = tree.inputs.float("Influence", 1.0, description="Amount of mixing between the A and B inputs", min_value=0.0, max_value=1.0, subtype="FACTOR")
        with tree.inputs.panel("Quality", default_closed=True):
            initial_resolution = tree.inputs.integer("Initial Resolution", 16, min_value=1)
            refining_iterations = tree.inputs.integer("Refining Iterations", 4, min_value=0)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=target_patch, transform_space="RELATIVE")
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=333.72)
        with g.Frame():
            reroute = g.Reroute(input=initial_resolution).props(width=19.0)
            separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
            grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
            v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            with g.Frame():
                grid_1 = g.Grid(vertices_x=reroute, vertices_y=reroute)
                reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
                sample_nearest = (
                    SPEvaluateBezierPatchLoop(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Space Geometry": grid_1 >> g.SetPosition(position=g.CombineXYZ(x=grid_1.o.uv_map.y, y=grid_1.o.uv_map.x))}).props(width=224.88)
                    >> g.SampleNearest.point()
                )
                sp_grid_uv_map = SPGridUVMap(**{"U Count": reroute_1, "V Count": reroute_1}, Index=sample_nearest)
        reroute_2 = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame():
            reroute_3 = g.Reroute(input=v_count.output).props(width=19.0)
            reroute_4 = g.Reroute(input=grid.output).props(width=19.0)
            reroute_5 = g.Reroute(input=u_count.output).props(width=19.0)
            sp_nearest_point_on_bezier_patch = SPNearestPointOnBezierPatch(**{"Control Grid": reroute_4, "U Count": reroute_5, "V Count": reroute_3, "To Project": reroute_2}, Tolerence=-6, Iterations=refining_iterations, **{"Initial Guess": sp_grid_uv_map}).props(width=298.18)
            set_position = g.SetPosition(geometry=reroute_2, position=sp_nearest_point_on_bezier_patch.o.uv_position).props(hide_inputs=["Offset"])
            sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute_4, "U Count": reroute_5, "V Count": reroute_3, "UV Space Geometry": set_position}).props(width=284.17)
        set_position_1 = g.SetPosition(geometry=reroute_2, position=influence.mix.vector(g.Position(), sp_evaluate_bezier_patch_loop.o.position)).props(hide_inputs=["Offset"])
        with g.Frame("Skip"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            boolean_math = (SPIsAlreadyMeshed(**{"Object Geometry": reroute_2}).props(width=215.63).o.value | compare).props(width=100.0, hide=True)
            boolean_math.switch.geometry(set_position_1, geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (309.52, -115.86), "Frame.001", (("Boolean", "Group.001", "Value"), ("Boolean#1", "Compare.001", "Result"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (395.73, -98.06), "Frame", (("X", "Separate XYZ", "Y"), ("Y", "Separate XYZ", "X"), )),
            "Compare.001": ("FunctionNodeCompare", (92.02, -163.38), "Frame.001", (("A", "Object Info.001", "Scale"), )),
            "Frame": ("NodeFrame", (38.85, -30.18), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (5632.41, -253.02), None, ()),
            "Frame.002": ("NodeFrame", (2085.68, -878.82), None, ()),
            "Frame.003": ("NodeFrame", (4027.43, -657.53), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (30.41, -48.39), "Frame", (("Vertices X", "Reroute.003", "Output"), ("Vertices Y", "Reroute.003", "Output"), )),
            "Group Input.002": ("NodeGroupInput", (1328.75, -591.77), None, ()),
            "Group Output.001": ("NodeGroupOutput", (6397.11, -438.51), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (30.11, -36.23), "Frame.001", (("Object Geometry", "Reroute.006", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1725.55, -295.61), None, (("Meshed Patch", "Object Info.001", "Geometry"), ("Object Transform", "Object Info.001", "Transform"), )),
            "Group.004": ("GeometryNodeGroup", (1216.45, -30.28), "Frame", (("Index", "Sample Nearest", "Index"), ("U Count", "Reroute.004", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (216.44, -271.78), "Frame.003", (("Control Grid", "Reroute.001", "Output"), ("Initial Guess", "Group.004", "UV Map"), ("Iterations", "Group Input.002", "Refining Iterations"), ("To Project", "Reroute.006", "Output"), ("U Count", "Reroute.007", "Output"), ("V Count", "Reroute", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (742.85, -30.27), "Frame.003", (("Control Grid", "Reroute.001", "Output"), ("U Count", "Reroute.007", "Output"), ("UV Space Geometry", "Set Position.001", "Geometry"), ("V Count", "Reroute", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (789.91, -43.25), "Frame", (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Space Geometry", "Set Position", "Geometry"), ("V Count", "Separate Bundle", "V Count"), )),
            "Mix": ("ShaderNodeMix", (5231.23, -529.1), None, (("A#1", "Position", "Position"), ("B#1", "Group.011", "Position"), ("Factor", "Group Input.002", "Influence"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (1544.38, -370.48), None, (("Object", "Group Input.002", "Target Patch"), )),
            "Position": ("GeometryNodeInputPosition", (4834.83, -574.98), None, ()),
            "Reroute": ("NodeReroute", (35.21, -139.22), "Frame.003", (("Input", "Separate Bundle", "V Count"), )),
            "Reroute.001": ("NodeReroute", (35.67, -93.5), "Frame.003", (("Input", "Separate Bundle", "Grid"), )),
            "Reroute.003": ("NodeReroute", (35.21, -259.52), "Frame.002", (("Input", "Group Input.002", "Initial Resolution"), )),
            "Reroute.004": ("NodeReroute", (1160.0, -235.05), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (3878.34, -557.6), None, (("Input", "Group Input.002", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (35.21, -118.1), "Frame.003", (("Input", "Separate Bundle", "U Count"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (1050.57, -69.96), "Frame", (("Geometry", "Group.012", "Geometry"), )),
            "Separate Bundle": ("NodeSeparateBundle", (477.85, -496.9), "Frame.002", (("Bundle", "Group.003", "Geom Info"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (219.05, -104.32), "Frame", (("Vector", "Grid", "UV Map"), )),
            "Set Position": ("GeometryNodeSetPosition", (577.4, -37.05), "Frame", (("Geometry", "Grid", "Mesh"), ("Position", "Combine XYZ.001", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (551.58, -226.9), "Frame.003", (("Geometry", "Reroute.006", "Output"), ("Position", "Group.008", "UV Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (5479.69, -512.59), None, (("Geometry", "Reroute.006", "Output"), ("Position", "Mix", "Result#1"), )),
            "Switch.001": ("GeometryNodeSwitch", (469.68, -120.08), "Frame.001", (("False", "Set Position.002", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input.003", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.003",
                "location": (262.49, -387.85),
                "parent": "Frame.001",
                "links": [
                    ("Geometry", "Switch.001", "True"),
                ],
            },
        ]