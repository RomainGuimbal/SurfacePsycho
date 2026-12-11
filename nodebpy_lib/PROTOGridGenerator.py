from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOGridGenerator(CustomGeometryGroup):
    _name = "PROTO Grid generator"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.grid_generator_002", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        vertices_y = tree.inputs.integer("Vertices Y", 4, min_value=2, max_value=13)
        vertices_x = tree.inputs.integer("Vertices X", 2, min_value=2, max_value=13)
        vector = tree.inputs.vector("Vector", (1.0, 1.0, 7.2), min_value=-10_000.0, max_value=10_000.0)
        vector_1 = tree.inputs.vector("Vector", (11.71, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        scale = tree.inputs.float("Scale", 0.68, min_value=-1000.0, max_value=1000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        noise_texture = g.NoiseTexture(vector=g.Position().o.position + vector_1, scale=scale).props(width=140.0)
        map_range = g.MapRange.vector(noise_texture.o.color, to_min=(-0.5, -0.5, -0.5), to_max=(0.5, 0.5, 0.5))
        (
            g.Grid(size_x=(vertices_x * 0.5).props(width=126.0), size_y=(vertices_y * 0.5).props(width=126.0), vertices_x=vertices_x, vertices_y=vertices_y)
            >> g.SetPosition(offset=map_range.o.vector * vector)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Grid": ("GeometryNodeMeshGrid", (5.6, 18.26), None, (("Size X", "Math.001", "Value"), ("Size Y", "Math", "Value"), ("Vertices X", "Group Input", "Vertices X"), ("Vertices Y", "Group Input", "Vertices Y"), )),
            "Group Input": ("NodeGroupInput", (-545.19, -51.98), None, ()),
            "Group Output": ("NodeGroupOutput", (624.37, 10.05), None, (("Geometry", "Set Position", "Geometry"), )),
            "Map Range": ("ShaderNodeMapRange", (58.33, -200.62), None, (("Vector", "Noise Texture", "Color"), )),
            "Math": ("ShaderNodeMath", (-190.96, 52.11), None, (("Value", "Group Input", "Vertices Y"), )),
            "Math.001": ("ShaderNodeMath", (-188.77, 205.38), None, (("Value", "Group Input", "Vertices X"), )),
            "Noise Texture": ("ShaderNodeTexNoise", (-119.36, -191.14), None, (("Scale", "Group Input", "Scale"), ("Vector", "Vector Math.001", "Vector"), )),
            "Position": ("GeometryNodeInputPosition", (-534.69, -267.57), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (439.71, 8.62), None, (("Geometry", "Grid", "Mesh"), ("Offset", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (227.32, -155.17), None, (("Vector", "Map Range", "Vector"), ("Vector#1", "Group Input", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-344.57, -255.02), None, (("Vector", "Position", "Position"), ("Vector#1", "Group Input", "Vector#1"), )),
        }