from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSimpleDirectionLine(CustomGeometryGroup):
    _name = "SP - Simple Direction Line"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_simple_direction_line", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        direction = tree.inputs.menu("Direction", "Max", optional_label=True)
        max_principal_direction = tree.inputs.vector("Max Principal Direction", (0.0, 0.0, 1.0), subtype="XYZ")
        min_principal_direction = tree.inputs.vector("Min Principal Direction", (0.0, 0.0, 0.0), subtype="XYZ")
        geometry = tree.outputs.geometry("Geometry")

        edge_vertices = g.EdgeVertices()
        menu_switch = g.MenuSwitch.vector(direction, {"Max": max_principal_direction, "Min": min_principal_direction})
        attribute_statistic = g.AttributeStatistic.edge.float(points, attribute=edge_vertices.o.position_1.distance(edge_vertices.o.position_2))
        (
            (g.InstanceOnPoints(points=points, instance=g.CurveLine((0.0, 0.0, -1.0)), rotation=g.AlignRotationToVector(vector=menu_switch.o.output), scale=attribute_statistic.o.mean / 2.5) >> g.JoinGeometry()).props(hide=True)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (-323.42, -119.13), None, (("Vector", "Menu Switch", "Output"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (-529.74, 409.89), None, (("Attribute", "Vector Math", "Value"), ("Geometry", "Group Input", "Points"), )),
            "Curve Line.001": ("GeometryNodeCurvePrimitiveLine", (-299.61, 343.24), None, ()),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (-858.65, 241.1), None, ()),
            "Group Input": ("NodeGroupInput", (-810.17, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (342.78, 28.48), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (-82.52, 134.05), None, (("Instance", "Curve Line.001", "Curve"), ("Points", "Group Input", "Points"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Math.001", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (186.84, 27.03), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Math.001": ("ShaderNodeMath", (-317.42, 74.09), None, (("Value", "Attribute Statistic", "Mean"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-489.37, -104.34), None, (("Max", "Group Input", "Max Principal Direction"), ("Menu", "Group Input", "Direction"), ("Min", "Group Input", "Min Principal Direction"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-689.22, 231.93), None, (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
        }