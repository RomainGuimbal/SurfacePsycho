from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.utils.math_utils.SPSimpson38Rule import SPSimpson38Rule


class SPSegmentLengthSimpson(CustomGeometryGroup):
    _name = "SP - Segment Length [Simpson]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_segment_length_simpson_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        interval_count = tree.inputs.integer("Interval Count", 0)
        control_geom = tree.inputs.geometry("Control Geom")
        segment_info = tree.inputs.bundle("Segment Info")
        length = tree.outputs.float("Length")
        sample_count = tree.outputs.integer("Sample Count")

        integer_math = interval_count * 3
        integer_math_1 = integer_math + 1
        mesh_line = g.MeshLine(count=integer_math_1, offset=(0.0, 0.0, 0.0)).props(hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": control_geom, "Parameter Support": mesh_line}, Parameter=(g.Index().o.index / integer_math).props(hide=True), **{"Segment Info": segment_info}).props(width=180.0)
        sp_simpson_3_8_rule = SPSimpson38Rule(Function=sp_segment_derivatives.o.velocity.length().props(hide=True), **{"Interval Count": interval_count, "Sample spacing": (1.0 / interval_count).props(hide=True)}).props(width=231.44)
        sample_index = g.SampleIndex.point.float(mesh_line, sp_simpson_3_8_rule)

        sample_index >> length
        integer_math_1 >> sample_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-881.77, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (948.16, 51.67), None, (("Length", "Sample Index.003", "Value"), ("Sample Count", "Integer Math.003", "Value"), )),
            "Index.002": ("GeometryNodeInputIndex", (-343.52, 1.06), None, ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-662.22, 111.4), None, (("Value", "Group Input", "Interval Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-497.4, 96.94), None, (("Value", "Integer Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-168.26, -122.42), None, (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Math.003": ("ShaderNodeMath", (30.84, -219.85), None, (("Value#1", "Group Input", "Interval Count"), )),
            "Mesh Line.003": ("GeometryNodeMeshLine", (-221.82, 103.5), None, (("Count", "Integer Math.003", "Value"), )),
            "Reroute.002": ("GeometryNodeGroup", (453.48, 35.37), None, (("Function", "Vector Math.001", "Value"), ("Interval Count", "Group Input", "Interval Count"), ("Sample spacing", "Math.003", "Value"), )),
            "SP - Segment Derivatives": ("GeometryNodeGroup", (16.54, 82.03), None, (("Control Geom", "Group Input", "Control Geom"), ("Parameter", "Math.002", "Value"), ("Parameter Support", "Mesh Line.003", "Mesh"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (724.38, 219.85), None, (("Geometry", "Mesh Line.003", "Mesh"), ("Value", "Reroute.002", "Integral"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (268.03, 58.55), None, (("Vector", "SP - Segment Derivatives", "Velocity"), )),
        }