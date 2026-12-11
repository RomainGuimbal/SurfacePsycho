from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class WORKSPACEGRID(CustomGeometryGroup):
    _name = "WORKSPACE GRID"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.workspace_grid", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        size_x = tree.inputs.float("Size X", 1.0, description="Side length of the plane in the X direction", min_value=0.0, subtype="DISTANCE")
        size_y = tree.inputs.float("Size Y", 1.0, description="Side length of the plane in the Y direction", min_value=0.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        math_1 = size_x / 3.0
        math_2 = size_y / 4.0
        (
            (g.Grid(size_x=math_1 * 3.0, size_y=math_2 * 4.0, vertices_x=math_1, vertices_y=math_2) >> g.TransformGeometry()).props(width=140.0)
            >> g.MeshToPoints()
            >> g.PointsToVertices()
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Grid": ("GeometryNodeMeshGrid", (-369.61, -179.86), None, (("Size X", "Math.004", "Value"), ("Size Y", "Math.005", "Value"), ("Vertices X", "Math.001", "Value"), ("Vertices Y", "Math.002", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1047.75, -65.23), None, ()),
            "Group Output": ("NodeGroupOutput", (383.68, -153.83), None, (("Geometry", "Points to Vertices", "Mesh"), )),
            "Math.001": ("ShaderNodeMath", (-761.69, -241.18), None, (("Value", "Group Input", "Size X"), )),
            "Math.002": ("ShaderNodeMath", (-761.0, -407.44), None, (("Value", "Group Input", "Size Y"), )),
            "Math.004": ("ShaderNodeMath", (-544.34, -23.07), None, (("Value", "Math.001", "Value"), )),
            "Math.005": ("ShaderNodeMath", (-535.54, -186.27), None, (("Value", "Math.002", "Value"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (46.61, -171.66), None, (("Mesh", "Transform Geometry", "Geometry"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (212.59, -174.41), None, (("Points", "Mesh to Points", "Points"), )),
            "Transform Geometry": ("GeometryNodeTransform", (-125.03, -143.11), None, (("Geometry", "Grid", "Mesh"), )),
        }