from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCompareMesh(CustomGeometryGroup):
    _name = "SP - Compare Mesh"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        method = tree.inputs.menu("Method", "Index", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        tolerence = tree.inputs.float("Tolerence", 0.0001, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        relative = tree.inputs.boolean("Relative", False, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 1.0, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        object_info = g.ObjectInfo(object)
        compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
        reroute = g.Reroute(input=g.RealizeInstances(geometry).o.geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=tolerence).props(width=19.0)
        math_1 = reroute_3.o.output * 100.0
        switch = relative.switch.geometry(object_info.o.geometry, g.ObjectInfo(object=object, transform_space="RELATIVE").o.geometry)
        sample_index = g.SampleIndex.point.integer(reroute, g.SampleNearest.point(switch), index).props(hide=True)
        sample_index_1 = g.SampleIndex.point.vector(switch, g.Position(), g.MenuSwitch.integer(method, {"Index": index, "Nearest": sample_index}).o.output).props(hide=True)
        vector_math = sample_index_1.o.value.distance(g.Position())
        capture = g.CaptureAttribute.point(geometry=reroute_1)
        output = capture.items.float(vector_math, "Output")
        result = capture.items.boolean(vector_math > g.Reroute(input=tolerence).props(width=19.0), "Result")
        color_ramp = g.ColorRamp(output.output.map_range(reroute_3, math_1, interpolation_type="SMOOTHSTEP"), items=((0.0, (0.01635661, 0.5015782, 0.04566519, 1.0)), (0.5325302, (0.01705282, 0.029778067, 0.3156255, 1.0)), (1.0, (0.0015929948, 0.0, 0.023010597, 1.0))))
        reroute_4 = g.Reroute(input=output.output.map_range(reroute_3, math_1, 1.0, 10.0, clamp=False) / 1000.0 * scale).props(width=19.0)
        set_curve_radius = (
            capture.o.geometry
            >> g.SetPosition(offset=g.VectorMath.multiply(g.Normal().o.normal, reroute_4).props(hide=True).o.vector)
            >> g.InstanceOnPoints(selection=result.output, instance=g.CurveLine(end=(0.0, 0.0, 0.0)).props(hide=True))
            >> g.RealizeInstances()
            >> g.SetCurveRadius(radius=reroute_4)
        )
        set_grease_pencil_color = ((g.GeometryToInstance(set_curve_radius) >> g.CurvesToGreasePencil()).props(width=160.0) >> g.SetGreasePencilColor(color=color_ramp.o.color)).props(width=170.0)
        (
            compare.o.result.switch.geometry(g.JoinGeometry((reroute_2, set_grease_pencil_color)), reroute_2)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (995.05, -113.18), None, (("Geometry", "Reroute.001", "Output"), ("Output", "Vector Math", "Value"), ("Result", "Compare", "Result"), )),
            "Color Ramp": ("ShaderNodeValToRGB", (1886.22, -504.4), None, (("Factor", "Map Range", "Result"), )),
            "Compare": ("FunctionNodeCompare", (783.92, -156.89), None, (("A", "Vector Math", "Value"), ("B", "Reroute.004", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (3310.75, 122.44), None, (("A", "Object Info", "Scale"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (1678.11, -264.18), None, ()),
            "Curves to Grease Pencil": ("GeometryNodeCurvesToGreasePencil", (2643.92, -203.42), None, (("Curves", "Geometry to Instance", "Instances"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (2421.05, -206.2), None, (("Geometry", "Set Curve Radius.001", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-821.62, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (3575.41, 45.32), None, (("Geometry", "Switch.001", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-173.77, -304.8), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1882.98, -129.21), None, (("Instance", "Curve Line", "Curve"), ("Points", "Set Position", "Geometry"), ("Selection", "Capture Attribute", "Result"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3117.56, -161.23), None, (("Geometry", "Reroute", "Output"), ("Geometry", "Set Grease Pencil Color", "Grease Pencil"), )),
            "Map Range": ("ShaderNodeMapRange", (1025.77, -539.76), None, (("From Max", "Math.004", "Value"), ("From Min", "Reroute.003", "Output"), ("Value", "Capture Attribute", "Output"), )),
            "Map Range.001": ("ShaderNodeMapRange", (1024.03, -292.79), None, (("From Max", "Math.004", "Value"), ("From Min", "Reroute.003", "Output"), ("Value", "Capture Attribute", "Output"), )),
            "Math": ("ShaderNodeMath", (1336.14, -303.13), None, (("Value", "Math.005", "Value"), ("Value#1", "Group Input", "Scale"), )),
            "Math.004": ("ShaderNodeMath", (721.34, -603.89), None, (("Value", "Reroute.003", "Output"), )),
            "Math.005": ("ShaderNodeMath", (1176.81, -299.34), None, (("Value", "Map Range.001", "Result"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (235.95, -261.76), None, (("Index", "Index", "Index"), ("Menu", "Group Input", "Method"), ("Nearest", "Sample Index", "Value"), )),
            "Normal": ("GeometryNodeInputNormal", (1321.32, -189.87), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-633.8, -289.29), None, (("Object", "Group Input", "Object"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (-638.2, -510.25), None, (("Object", "Group Input", "Object"), )),
            "Position": ("GeometryNodeInputPosition", (244.73, -135.11), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (238.06, -192.6), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (2087.53, -141.95), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (-613.93, 28.14), None, (("Geometry", "Group Input", "Geometry"), )),
            "Reroute": ("NodeReroute", (2984.7, -36.7), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (906.62, -37.01), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (-378.45, -41.81), None, (("Input", "Realize Instances.001", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (621.21, -523.23), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.004": ("NodeReroute", (615.25, -86.21), None, (("Input", "Group Input", "Tolerence"), )),
            "Reroute.005": ("NodeReroute", (1502.97, -304.44), None, (("Input", "Math", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (40.31, -388.92), None, (("Geometry", "Reroute.002", "Output"), ("Index", "Index", "Index"), ("Value", "Sample Nearest", "Index"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (429.74, -152.85), None, (("Geometry", "Switch", "Output"), ("Index", "Menu Switch", "Output"), ("Value", "Position", "Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (-169.69, -387.76), None, (("Geometry", "Switch", "Output"), )),
            "Set Curve Radius.001": ("GeometryNodeSetCurveRadius", (2260.54, -207.99), None, (("Curve", "Realize Instances", "Geometry"), ("Radius", "Reroute.005", "Output"), )),
            "Set Grease Pencil Color": ("GeometryNodeSetGreasePencilColor", (2857.98, -180.0), None, (("Color", "Color Ramp", "Color"), ("Grease Pencil", "Curves to Grease Pencil", "Grease Pencil"), )),
            "Set Position": ("GeometryNodeSetPosition", (1669.13, -103.09), None, (("Geometry", "Capture Attribute", "Geometry"), ("Offset", "Vector Math.002", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (-380.35, -357.89), None, (("False", "Object Info", "Geometry"), ("Switch", "Group Input", "Relative"), ("True", "Object Info.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (3307.11, 83.71), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Reroute", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (607.92, -117.15), None, (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Position.001", "Position"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1509.17, -211.53), None, (("Vector", "Normal", "Normal"), ("Vector#1", "Reroute.005", "Output"), )),
        }