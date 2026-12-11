from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.wire_font.ULetterWire import ULetterWire
from nodebpy_lib.utils.wire_font.VLetterWire import VLetterWire


class SPUAndVLettersOnGrid(CustomGeometryGroup):
    _name = "SP - U and V Letters on Grid"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid", description="Geometry to compute the bounding box of. Instances have to be realized before the full bounding box can be computed")
        u_count = tree.inputs.integer("U Count", 0, description="Which element to retrieve a value from on the geometry")
        scale = tree.inputs.float("Scale", 0.2, min_value=-10_000.0, max_value=10_000.0)
        position_along = tree.inputs.float("Position Along", 0.5)
        padding = tree.inputs.float("Padding", -0.1)
        geometry = tree.outputs.geometry("Geometry")

        bounding_box = g.BoundingBox(grid)
        position = g.Position()
        reroute = g.Reroute(input=position_along).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(grid, position)
        math_1 = bounding_box.o.min.distance(bounding_box.o.max) * scale
        reroute_1 = g.Reroute(input=math_1).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=padding).props(width=19.0).o.output * math_1).props(width=19.0)
        vector_math = (g.SampleIndex.point.vector(grid, position, 1).o.value - sample_index).props(hide=True)
        vector_math_1 = (g.SampleIndex.point.vector(grid, position, u_count).o.value - sample_index).props(hide=True)
        vector_math_2 = vector_math.normalize().props(hide=True)
        vector_math_3 = (sample_index.o.value + (vector_math_2 * reroute_2 + vector_math_1 * reroute)).props(hide=True)
        vector_math_4 = vector_math_1.normalize().props(hide=True)
        axes_to_rotation = g.AxesToRotation(primary_axis=vector_math, secondary_axis=vector_math_2.cross(vector_math_4).props(hide=True), primary="X", secondary="Z")
        transform_geometry = (VLetterWire().props(width=160.0) >> g.TransformGeometry(translation=vector_math_3, rotation=axes_to_rotation, scale=reroute_1)).props(width=140.0)
        vector_math_5 = (sample_index.o.value + (vector_math * reroute + vector_math_4 * reroute_2)).props(hide=True)
        transform_geometry_1 = (ULetterWire().props(width=160.0) >> g.TransformGeometry(translation=vector_math_5, rotation=axes_to_rotation, scale=reroute_1)).props(width=140.0)
        join_geometry = g.JoinGeometry((transform_geometry, transform_geometry_1))

        join_geometry >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Axes to Rotation": ("FunctionNodeAxesToRotation", (336.33, 429.39), None, (("Primary Axis", "Vector Math.001", "Vector"), ("Secondary Axis", "Vector Math.003", "Vector"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (-1355.9, -414.76), None, (("Geometry", "Group Input", "Grid"), )),
            "Group": ("GeometryNodeGroup", (271.75, -31.84), None, ()),
            "Group Input": ("NodeGroupInput", (-1691.85, -25.18), None, ()),
            "Group Output": ("NodeGroupOutput", (1198.86, -206.4), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (271.75, -246.17), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (971.01, -189.77), None, (("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-995.41, -395.73), None, (("Value", "Vector Math", "Value"), ("Value#1", "Group Input", "Scale"), )),
            "Math.001": ("ShaderNodeMath", (-766.19, -256.84), None, (("Value", "Reroute.005", "Output"), ("Value#1", "Math", "Value"), )),
            "Position.002": ("GeometryNodeInputPosition", (-1431.76, 526.12), None, ()),
            "Reroute": ("NodeReroute", (541.06, -409.49), None, (("Input", "Math", "Value"), )),
            "Reroute.001": ("NodeReroute", (-608.54, -183.86), None, (("Input", "Math.001", "Value"), )),
            "Reroute.002": ("NodeReroute", (-614.25, -150.73), None, (("Input", "Group Input", "Position Along"), )),
            "Reroute.005": ("NodeReroute", (-879.91, -170.73), None, (("Input", "Group Input", "Padding"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1232.49, 271.64), None, (("Geometry", "Group Input", "Grid"), ("Index", "Group Input", "U Count"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1240.23, 705.67), None, (("Geometry", "Group Input", "Grid"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-1240.23, 495.35), None, (("Geometry", "Group Input", "Grid"), ("Value", "Position.002", "Position"), )),
            "Transform Geometry": ("GeometryNodeTransform", (615.71, 8.05), None, (("Geometry", "Group", "Geometry"), ("Rotation", "Axes to Rotation", "Rotation"), ("Scale", "Reroute", "Output"), ("Translation", "Vector Math.004", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (611.7, -224.48), None, (("Geometry", "Group.002", "Geometry"), ("Rotation", "Axes to Rotation", "Rotation"), ("Scale", "Reroute", "Output"), ("Translation", "Vector Math.007", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-1183.13, -430.52), None, (("Vector", "Bounding Box", "Min"), ("Vector#1", "Bounding Box", "Max"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-1060.0, 546.97), None, (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-1059.43, 511.9), None, (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-705.07, 531.31), None, (("Vector", "Vector Math.006", "Vector"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (16.89, 312.71), None, (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Vector Math.012", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (-443.73, -81.24), None, (("Scale", "Reroute.001", "Output"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (-887.45, 547.81), None, (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (16.89, -99.24), None, (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Vector Math.009", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (-439.11, -228.35), None, (("Scale", "Reroute.002", "Output"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (-224.87, -119.41), None, (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Vector Math.008", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (-461.79, 234.43), None, (("Scale", "Reroute.002", "Output"), ("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (-457.17, 87.31), None, (("Scale", "Reroute.001", "Output"), ("Vector", "Vector Math.013", "Vector"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (-286.39, 212.63), None, (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Vector Math.011", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (-886.33, 512.07), None, (("Vector", "Vector Math.002", "Vector"), )),
        }