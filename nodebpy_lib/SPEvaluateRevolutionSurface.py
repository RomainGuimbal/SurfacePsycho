from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPEvaluateRevolutionSurface(CustomGeometryGroup):
    _name = "SP - Evaluate Revolution Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_evaluate_revolution_surface", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        uv_mesh = tree.inputs.geometry("UV Mesh")
        flip_normals = tree.inputs.boolean("Flip Normals", False, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        with tree.inputs.panel("Axis"):
            origin = tree.inputs.vector("Origin", (0.0, 0.0, 0.0), hide_value=True, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
            direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.0), hide_value=True, structure_type="SINGLE", subtype="TRANSLATION", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=direction).props(width=19.0)
        reroute_1 = g.Reroute(input=origin).props(width=19.0)
        reroute_2 = g.Reroute(input=uv_mesh).props(width=19.0)
        value = g.SampleIndex.point.vector(uv_mesh, g.Position(), g.Index()).o.value
        reroute_3 = g.Reroute(input=value.x).props(width=19.0)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_cp, "Parameter Support": reroute_2}, Parameter=value.y, **{"[0,1] Range": False, "Segment Info": segment_info}).props(width=329.82)
        with g.Frame("normal"):
            reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame("du"):
                vector_math = (sp_segment_derivatives.o.position - reroute_4).props(hide=True)
                vector_math_1 = reroute_5.o.output.cross(vector_math).props(hide=True)
                compare = g.Compare(a=vector_math_1, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
                switch = compare.o.result.switch.vector(vector_math_1, reroute_5.o.output.cross(sp_segment_derivatives.o.velocity).props(hide=True)).props(mute=True)
                vector_rotate = g.VectorRotate(vector=switch, axis=reroute_5, angle=reroute_3)
            with g.Frame("dv"):
                vector_rotate_1 = g.VectorRotate(vector=sp_segment_derivatives.o.velocity, axis=reroute_5, angle=reroute_3)
            vector_math_2 = vector_rotate.o.vector.cross(vector_rotate_1).props(hide=True).normalize().props(hide=True)
        with g.Frame():
            reroute_6 = g.Reroute(input=flip_normals).props(width=19.0)
            reroute_7 = g.Reroute(input=vector_math_2).props(width=19.0)
            switch_1 = reroute_6.o.output.switch.vector(reroute_7, ((0.0, 0.0, 0.0) - reroute_7).props(hide=True))
            set_mesh_normal = (
                g.FlipFaces(mesh=reroute_2, selection=reroute_6)
                >> g.SetMeshNormal.free(custom_normal=switch_1)
            )
        _vector_math_3 = vector_math.dot(reroute_5)
        vector_rotate_2 = g.VectorRotate(vector=sp_segment_derivatives.o.position, center=reroute_1, axis=reroute, angle=reroute_3).props(label="Position")
        set_position = set_mesh_normal >> g.SetPosition(position=vector_rotate_2)
        _extrude_mesh = g.ExtrudeMesh.vertices(set_position, offset=vector_math_2, offset_scale=0.1)

        set_position >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (192.0, -147.86), "Frame.003", (("A", "Vector Math.004", "Vector"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (2107.5, -386.8), None, (("Mesh", "Set Position.001", "Geometry"), ("Offset", "Vector Math.003", "Vector"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (255.78, -77.76), "Frame.001", (("Mesh", "Reroute.009", "Output"), ("Selection", "Reroute.008", "Output"), )),
            "Frame": ("NodeFrame", (906.87, -316.74), None, ()),
            "Frame.001": ("NodeFrame", (1976.13, 90.53), None, ()),
            "Frame.002": ("NodeFrame", (421.42, -753.69), "Frame", ()),
            "Frame.003": ("NodeFrame", (86.31, -102.52), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-774.55, -1.97), None, ()),
            "Group Output": ("NodeGroupOutput", (2889.24, -2.39), None, (("Geometry", "Set Position.001", "Geometry"), )),
            "Index.002": ("GeometryNodeInputIndex", (-273.56, -687.41), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (-280.41, -621.59), None, ()),
            "Reroute": ("NodeReroute", (875.63, -137.72), None, (("Input", "Group Input", "Direction"), )),
            "Reroute.001": ("NodeReroute", (892.27, -123.73), None, (("Input", "Group Input", "Origin"), )),
            "Reroute.002": ("NodeReroute", (791.49, -572.73), None, (("Input", "Separate XYZ.001", "X"), )),
            "Reroute.004": ("NodeReroute", (53.6, -275.54), "Frame.001", (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.005": ("NodeReroute", (53.86, -41.06), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -52.12), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -173.21), "Frame.001", (("Input", "Group Input", "Flip Normals"), )),
            "Reroute.009": ("NodeReroute", (152.07, -46.09), None, (("Input", "Group Input", "UV Mesh"), )),
            "SP - Derivatives at Segment Parameters": ("GeometryNodeGroup", (322.05, -219.39), None, (("Control Geom", "Group Input", "Segment CP"), ("Parameter", "Separate XYZ.001", "Y"), ("Parameter Support", "Reroute.009", "Output"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-75.95, -517.59), None, (("Geometry", "Group Input", "UV Mesh"), ("Index", "Index.002", "Index"), ("Value", "Position.002", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (90.3, -526.47), None, (("Vector", "Sample Index.002", "Value"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (463.47, -30.43), "Frame.001", (("Custom Normal", "Switch", "Output"), ("Mesh", "Flip Faces", "Mesh"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (2643.53, -113.97), None, (("Geometry", "Set Mesh Normal", "Mesh"), ("Position", "Vector Rotate", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (257.25, -166.86), "Frame.001", (("False", "Reroute.004", "Output"), ("Switch", "Reroute.008", "Output"), ("True", "Vector Math.008", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (337.39, -219.38), "Frame.003", (("False", "Vector Math.004", "Vector"), ("Switch", "Compare", "Result"), ("True", "Vector Math.006", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (861.99, -452.29), "Frame", (("Vector", "Vector Rotate.002", "Vector"), ("Vector#1", "Vector Rotate.001", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1176.6, 110.13), None, (("Vector", "Vector Math.005", "Vector"), ("Vector#1", "Reroute.006", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (866.82, -492.33), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (30.16, -98.32), "Frame.003", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (29.93, -60.99), "Frame.003", (("Vector", "SP - Derivatives at Segment Parameters", "Position"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (56.64, -302.34), "Frame.003", (("Vector", "Reroute.006", "Output"), ("Vector#1", "SP - Derivatives at Segment Parameters", "Velocity"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (91.56, -300.29), "Frame.001", (("Vector#1", "Reroute.004", "Output"), )),
            "Vector Rotate": ("ShaderNodeVectorRotate", (1197.63, -127.92), None, (("Angle", "Reroute.002", "Output"), ("Axis", "Reroute", "Output"), ("Center", "Reroute.001", "Output"), ("Vector", "SP - Derivatives at Segment Parameters", "Position"), )),
            "Vector Rotate.001": ("ShaderNodeVectorRotate", (30.13, -35.81), "Frame.002", (("Angle", "Reroute.002", "Output"), ("Axis", "Reroute.006", "Output"), ("Vector", "SP - Derivatives at Segment Parameters", "Velocity"), )),
            "Vector Rotate.002": ("ShaderNodeVectorRotate", (528.87, -36.18), "Frame.003", (("Angle", "Reroute.002", "Output"), ("Axis", "Reroute.006", "Output"), ("Vector", "Switch.002", "Output"), )),
        }