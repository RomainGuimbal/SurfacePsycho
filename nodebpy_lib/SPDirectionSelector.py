from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDirectionSelector(CustomGeometryGroup):
    _name = "SP - Direction Selector"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        method = tree.inputs.menu("Method", "Toward Target", expanded=True, optional_label=True)
        object = tree.inputs.object("Object", description="Optional for along axis method")
        direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.49), min_value=-10_000.0, max_value=10_000.0)
        distance = tree.inputs.float("Distance", 1.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        factor = tree.inputs.float("Factor", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        output = tree.outputs.vector("Output")

        object_info = g.ObjectInfo(object)
        compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), epsilon=0.000001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
        switch = compare.o.result.switch.vector(g.RotateVector(rotation=object_info.o.rotation, vector=(0.0, 0.0, 1.0)), direction.normalize().props(hide=True))
        (
            g.MenuSwitch.vector(method, {"Toward Target": g.ObjectInfo(object=object, transform_space="RELATIVE").o.location * factor, "Along Axis": switch * distance})
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-236.65, -410.39), None, (("A", "Object Info", "Scale"), )),
            "Group Input": ("NodeGroupInput", (-987.26, 108.0), None, ()),
            "Group Output": ("NodeGroupOutput", (946.97, 79.63), None, (("Output", "Menu Switch", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (656.48, 95.97), None, (("Along Axis", "Vector Math", "Vector"), ("Menu", "Group Input", "Method"), ("Toward Target", "Vector Math.002", "Vector"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-560.73, -330.71), None, (("Object", "Group Input", "Object"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (-590.34, 182.22), None, (("Object", "Group Input", "Object"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (-263.06, -145.64), None, (("Rotation", "Object Info", "Rotation"), )),
            "Switch": ("GeometryNodeSwitch", (70.45, -142.57), None, (("False", "Rotate Vector", "Vector"), ("Switch", "Compare", "Result"), ("True", "Vector Math.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (309.14, -54.33), None, (("Scale", "Group Input", "Distance"), ("Vector", "Switch", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-260.94, -302.74), None, (("Vector", "Group Input", "Direction"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-259.57, 51.26), None, (("Scale", "Group Input", "Factor"), ("Vector", "Object Info.002", "Location"), )),
        }