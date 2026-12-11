from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDoubleSpikeViewer(CustomGeometryGroup):
    _name = "SP - Double Spike Viewer"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_vector_viewer", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points")
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 1.0), subtype="XYZ")
        scale = tree.inputs.float("Scale", 0.5, min_value=0.0, max_value=1_000_000.0, subtype="FACTOR")
        color = tree.inputs.color("Color", (0.14143044, 0.12271097, 1.0, 1.0), optional_label=True)
        instances = tree.outputs.geometry("Instances")

        reroute = g.Reroute(input=scale).props(width=19.0)
        mix = g.Mix.float(0.5, 1.0, reroute)
        set_curve_radius = (
            g.CurveLine(start=(0.0, 0.0, -0.5), end=(0.0, 0.0, 0.5))
            >> g.ResampleCurve(count=3)
            >> g.SetCurveRadius(radius=g.IndexSwitch.float(g.Index(), (0.0, 0.005, 0.0)))
        )
        set_grease_pencil_color = ((g.GeometryToInstance(set_curve_radius) >> g.CurvesToGreasePencil()).props(width=160.0) >> g.SetGreasePencilColor(color=color)).props(width=170.0)
        (
            points
            >> g.InstanceOnPoints(instance=set_grease_pencil_color, rotation=g.AlignRotationToVector(vector=vector), scale=g.CombineXYZ(x=mix.o.result_float, y=mix.o.result_float, z=reroute))
            >> instances
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (-90.84, -336.14), None, (("Vector", "Group Input", "Vector"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (604.5, -322.33), None, (("X", "Mix", "Result"), ("Y", "Mix", "Result"), ("Z", "Reroute", "Output"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (-438.7, 253.27), None, ()),
            "Curves to Grease Pencil": ("GeometryNodeCurvesToGreasePencil", (288.3, 174.64), None, (("Curves", "Geometry to Instance", "Instances"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (101.63, 180.5), None, (("Geometry", "Set Curve Radius", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-319.66, -180.63), None, ()),
            "Group Output": ("NodeGroupOutput", (1004.91, -177.14), None, (("Instances", "Instance on Points", "Instances"), )),
            "Index": ("GeometryNodeInputIndex", (-426.76, -18.28), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-267.22, 71.2), None, (("Index", "Index", "Index"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (814.91, -91.51), None, (("Instance", "Set Grease Pencil Color", "Grease Pencil"), ("Points", "Group Input", "Points"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Combine XYZ", "Vector"), )),
            "Mix": ("ShaderNodeMix", (378.74, -192.55), None, (("B", "Reroute", "Output"), )),
            "Reroute": ("NodeReroute", (271.93, -399.63), None, (("Input", "Group Input", "Scale"), )),
            "Resample Curve": ("GeometryNodeResampleCurve", (-256.98, 208.11), None, (("Curve", "Curve Line", "Curve"), )),
            "Set Curve Radius": ("GeometryNodeSetCurveRadius", (-78.64, 186.55), None, (("Curve", "Resample Curve", "Curve"), ("Radius", "Index Switch", "Output"), )),
            "Set Grease Pencil Color": ("GeometryNodeSetGreasePencilColor", (462.76, 166.86), None, (("Color", "Group Input", "Color"), ("Grease Pencil", "Curves to Grease Pencil", "Grease Pencil"), )),
        }