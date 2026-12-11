import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CombineSpherical(CustomGeometryGroup):
    _name = "Combine Spherical"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Create a vector from its spherical components.", "default_group_node_width": 150, "node_tool_idname": "geometry.combine_spherical", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        r = tree.inputs.float("R", 0.0, description="Radius - Length of the vector", min_value=0.0, max_value=10_000.0)
        phi = tree.inputs.float("Phi", 0.0, description="Azimuth - Angle around the up axis", min_value=-math.pi, max_value=math.pi, subtype="ANGLE")
        theta = tree.inputs.float("Theta", 0.0, description="Zenith - Angle from the ground plane", min_value=-math.pi / 2, max_value=math.pi / 2, subtype="ANGLE")
        vector = tree.outputs.vector("Vector")

        vector_rotate = g.VectorRotate.y_axis(g.VectorMath.scale((1.0, 0.0, 0.0), r).props(show_options=False).o.vector, angle=theta, invert=True)
        vector_rotate_1 = g.VectorRotate.z_axis(vector_rotate, angle=phi)

        vector_rotate_1 >> vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-900.0, 240.0), None, ()),
            "Group Output": ("NodeGroupOutput", (-120.0, 200.0), None, (("Vector", "Vector Rotate.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-680.0, 240.0), None, (("Scale", "Group Input", "R"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (-500.0, 240.0), None, (("Angle", "Group Input", "Theta"), ("Vector", "Vector Math", "Vector"), )),
            "Vector Rotate.001": ("ShaderNodeVectorRotate", (-320.0, 240.0), None, (("Angle", "Group Input", "Phi"), ("Vector", "Vector Rotate", "Vector"), )),
        }