import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SmoothByAngle(CustomGeometryGroup):
    _name = "Smooth by Angle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"description": "Set the sharpness of mesh edges based on the angle between the neighboring faces", "default_group_node_width": 160, "node_tool_idname": "geometry.smooth_by_angle", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        angle = tree.inputs.float("Angle", math.pi / 6, description="Maximum face angle for smooth edges", min_value=0.0, max_value=math.pi, structure_type="FIELD", subtype="ANGLE")
        ignore_sharpness = tree.inputs.boolean("Ignore Sharpness", False, structure_type="SINGLE", force_non_field=True)
        mesh_1 = tree.outputs.geometry("Mesh")

        boolean_math = ((g.EdgeAngle().o.unsigned_angle <= angle).props(show_options=False) & (g.IsFaceSmooth().o.smooth | ignore_sharpness).props(show_options=False)).props(show_options=False)
        (
            mesh
            >> g.SetShadeSmooth.edge(selection=(g.IsEdgeSmooth().o.smooth | ignore_sharpness).props(show_options=False), shade_smooth=boolean_math)
            >> g.SetShadeSmooth.face()
            >> mesh_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-80.0, -149.14), None, (("Boolean", "Is Edge Smooth", "Smooth"), ("Boolean#1", "Group Input.002", "Ignore Sharpness"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-80.0, -260.0), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-260.0, -380.0), None, (("Boolean", "Is Shade Smooth", "Smooth"), ("Boolean#1", "Group Input.003", "Ignore Sharpness"), )),
            "Compare": ("FunctionNodeCompare", (-260.0, -260.0), None, (("A", "Edge Angle", "Unsigned Angle"), ("B", "Group Input.001", "Angle"), )),
            "Edge Angle": ("GeometryNodeInputMeshEdgeAngle", (-440.0, -240.0), None, ()),
            "Group Input": ("NodeGroupInput", (-80.0, -80.0), None, ()),
            "Group Output": ("NodeGroupOutput", (480.0, -80.0), None, (("Mesh", "Set Shade Smooth.001", "Mesh"), )),
            "Is Edge Smooth": ("GeometryNodeInputEdgeSmooth", (-260.0, -120.0), None, ()),
            "Is Shade Smooth": ("GeometryNodeInputShadeSmooth", (-439.52, -396.63), None, ()),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (120.0, -80.0), None, (("Mesh", "Group Input", "Mesh"), ("Selection", "Boolean Math", "Boolean"), ("Shade Smooth", "Boolean Math.001", "Boolean"), )),
            "Set Shade Smooth.001": ("GeometryNodeSetShadeSmooth", (300.0, -80.0), None, (("Mesh", "Set Shade Smooth", "Mesh"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-439.52, -329.14),
                "parent": None,
                "links": [
                    ("Angle", "Compare", "B"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (-259.04, -188.66),
                "parent": None,
                "links": [
                    ("Ignore Sharpness", "Boolean Math", "Boolean#1"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (-440.0, -460.0),
                "parent": None,
                "links": [
                    ("Ignore Sharpness", "Boolean Math.002", "Boolean#1"),
                ],
            },
        ]