from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCircleArcCVSFromInfo(CustomGeometryGroup):
    _name = "SP - Circle Arc CV's from Info"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        arc_cvs = tree.inputs.geometry("Arc CVs")
        arc_info = tree.inputs.bundle("Arc Info")
        arc_cvs_1 = tree.outputs.geometry("Arc CVs")

        reroute = g.Reroute(input=g.Reroute(input=arc_cvs).props(width=19.0).o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(arc_info)
        separate_bundle.items.vector("Center")
        separate_bundle.items.vector("Normal")
        separate_bundle.items.float("Radius")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis")
        start_angle = separate_bundle.items.float("Start Angle")
        end_angle = separate_bundle.items.float("End Angle")
        separate_bundle.items.float("Angle Range")
        reroute_1 = g.Reroute(input=start_angle.output).props(width=19.0)
        reroute_2 = g.Reroute(input=end_angle.output).props(width=19.0)
        index_switch = g.IndexSwitch.float(g.Index().props(hide=True), (reroute_1, g.Mix.float(0.5, reroute_1, reroute_2).props(width=100.0, hide=True).o.result_float, reroute_2))
        rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=index_switch).o.vector.euler_to_rotation())
        transform_point = rotate_vector.transform(scaled_basis.output)
        set_position = g.SetPosition(geometry=reroute, position=transform_point, offset=g.SampleIndex.point.vector(reroute, g.Position()).o.value - transform_point.point.at())

        set_position >> arc_cvs_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-100.9, 170.6), None, ()),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (-272.92, -0.16), None, (("Z", "Index Switch.002", "Output"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (-98.65, 38.84), None, (("Euler", "Combine XYZ.003", "Vector"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (445.74, 166.66), None, (("Value", "Transform Point", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-1190.97, 176.99), None, ()),
            "Group Output": ("NodeGroupOutput", (1206.18, 0.0), None, (("Arc CVs", "Set Position", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-626.95, -62.73), None, ()),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (-452.64, -17.59), None, (("0", "Reroute.003", "Output"), ("1", "Mix", "Result"), ("2", "Reroute.004", "Output"), ("Index", "Index", "Index"), )),
            "Mix": ("ShaderNodeMix", (-577.33, -132.99), None, (("A", "Reroute.003", "Output"), ("B", "Reroute.004", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (-206.01, -321.59), None, ()),
            "Reroute.003": ("NodeReroute", (-617.44, -111.67), None, (("Input", "Separate Bundle", "Start Angle"), )),
            "Reroute.004": ("NodeReroute", (-617.68, -177.2), None, (("Input", "Separate Bundle", "End Angle"), )),
            "Reroute.008": ("NodeReroute", (-206.06, 232.31), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.011": ("NodeReroute", (-945.83, 229.59), None, (("Input", "Group Input", "Arc CVs"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (96.78, 118.31), None, (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (9.56, -188.02), None, (("Geometry", "Reroute.008", "Output"), ("Value", "Position", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-926.1, 201.1), None, (("Bundle", "Group Input", "Arc Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (975.98, 275.35), None, (("Geometry", "Reroute.008", "Output"), ("Offset", "Vector Math", "Vector"), ("Position", "Transform Point", "Vector"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (271.28, 225.5), None, (("Transform", "Separate Bundle", "Scaled Basis"), ("Vector", "Rotate Vector", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (620.97, 111.91), None, (("Vector", "Sample Index", "Value"), ("Vector#1", "Evaluate at Index", "Value"), )),
        }