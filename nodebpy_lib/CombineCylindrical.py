import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CombineCylindrical(CustomGeometryGroup):
    _name = "Combine Cylindrical"
    _color_tag = "CONVERTER"
    _tree_properties = {"description": "Create a vector from its cylindrical components.", "default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        r = tree.inputs.float("R", 0.0, description="Radius - Length of the vector", min_value=0.0, max_value=10_000.0)
        phi = tree.inputs.float("Phi", 0.0, description="Azimuth - Angle around the up axis", min_value=-math.pi, max_value=math.pi, subtype="ANGLE")
        z = tree.inputs.float("Z", 0.0, description="Offset from the ground plane", min_value=-10_000.0, max_value=10_000.0)
        vector = tree.outputs.vector("Vector")

        vector_rotate = g.VectorRotate.z_axis(g.VectorMath.scale((1.0, 0.0, 0.0), r).props(show_options=False).o.vector, angle=phi).props(show_options=False)
        (vector_rotate.o.vector + g.CombineXYZ(z=z)).props(show_options=False) >> vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-500.0, -200.0), None, (("Z", "Group Input", "Z"), )),
            "Group Input": ("NodeGroupInput", (-920.0, -100.0), None, ()),
            "Group Output": ("NodeGroupOutput", (-60.0, -100.0), None, (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-720.0, 40.0), None, (("Scale", "Group Input", "R"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-260.0, -100.0), None, (("Vector", "Vector Rotate.002", "Vector"), ("Vector#1", "Combine XYZ.001", "Vector"), )),
            "Vector Rotate.002": ("ShaderNodeVectorRotate", (-500.0, -20.0), None, (("Angle", "Group Input", "Phi"), ("Vector", "Vector Math", "Vector"), )),
        }