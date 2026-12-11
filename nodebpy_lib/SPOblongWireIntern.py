from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPOblongWireIntern(CustomGeometryGroup):
    _name = "SP - Oblong Wire [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        radius = tree.inputs.float("Radius", 1.0, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        point_1 = tree.inputs.vector("Point 1", (0.0, 0.0), dimensions=2, subtype="TRANSLATION")
        point_2 = tree.inputs.vector("Point 2", (0.0, 0.0), dimensions=2, subtype="TRANSLATION")
        geometry = tree.outputs.geometry("Geometry")

        combine_xyz = g.CombineXYZ(radius)
        index = g.Index()
        boolean_math = g.Compare.integer.equal(index, 1).props(hide=True).o.result | g.Compare.integer.equal(index, 4).props(hide=True)
        combine_xyz_1 = g.CombineXYZ(0.0 - radius)
        reroute = g.Reroute(input=combine_xyz_1.o.vector).props(width=19.0)
        combine_xyz_2 = g.CombineXYZ(y=point_1.distance(point_2))
        reroute_1 = g.Reroute(input=combine_xyz_1.o.vector + combine_xyz_2).props(width=19.0)
        index_switch = g.IndexSwitch.vector(g.Index(), (combine_xyz.o.vector + combine_xyz_2, g.CombineXYZ(y=radius).o.vector + combine_xyz_2, reroute_1, reroute, g.CombineXYZ(y=0.0 - radius), combine_xyz))
        linear_gizmo = g.LinearGizmo(value=(radius,), position=g.Mix.vector(0.5, reroute, reroute_1).props(hide=True).o.result_vector, direction=(-1.0, 0.0, 0.0), draw_style="BOX")
        (
            (((g.JoinGeometry((g.SetPosition(geometry=g.MeshCircle(6), position=index_switch), linear_gizmo)) >> g.TransformGeometry(translation=point_1, rotation=g.AlignRotationToVector(vector=point_2 - point_1, axis="Y", pivot_axis="Z"))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=boolean_math, name="Type", value=2)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=~boolean_math)).props(width=140.0)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (-460.11, -449.97), None, (("Vector", "Vector Math.010", "Vector"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1022.28, 128.95), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1229.9, 96.17), None, (("Boolean", "Boolean Math", "Boolean"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-774.07, 229.38), None, (("Y", "Math.001", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (-774.07, 360.21), None, (("X", "Group Input", "Radius"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (-774.07, 98.55), None, (("X", "Math", "Value"), )),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (-915.83, -286.68), None, (("Y", "Vector Math.003", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (-922.54, -158.78), None, (("Y", "Group Input", "Radius"), )),
            "Compare": ("FunctionNodeCompare", (832.64, 58.14), None, (("A", "Index.001", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (833.53, 2.09), None, (("A", "Index.001", "Index"), )),
            "Group Input": ("NodeGroupInput", (-1563.62, 330.66), None, ()),
            "Group Output": ("NodeGroupOutput", (1631.26, 374.28), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-433.72, 432.55), None, ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (-65.82, 247.72), None, (("0", "Vector Math.007", "Vector"), ("1", "Vector Math.008", "Vector"), ("2", "Reroute.001", "Output"), ("3", "Reroute", "Output"), ("4", "Combine XYZ", "Vector"), ("5", "Combine XYZ.001", "Vector"), ("Index", "Index", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (611.86, 32.58), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (480.98, 225.93), None, (("Geometry", "Linear Gizmo", "Transform"), ("Geometry", "Set Position", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (39.74, -358.27), None, (("Position", "Mix", "Result#1"), ("Value", "Group Input", "Radius"), )),
            "Math": ("ShaderNodeMath", (-954.64, 116.02), None, (("Value#1", "Group Input", "Radius"), )),
            "Math.001": ("ShaderNodeMath", (-955.16, 299.7), None, (("Value#1", "Group Input", "Radius"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (-60.59, 393.41), None, ()),
            "Mix": ("ShaderNodeMix", (46.54, -297.37), None, (("A#1", "Reroute", "Output"), ("B#1", "Reroute.001", "Output"), )),
            "Reroute": ("NodeReroute", (-203.29, 83.16), None, (("Input", "Combine XYZ.002", "Vector"), )),
            "Reroute.001": ("NodeReroute", (-208.3, 35.59), None, (("Input", "Vector Math.009", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (252.9, 399.28), None, (("Geometry", "Mesh Circle", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1389.06, 446.23), None, (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Boolean Math.001", "Boolean"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (1199.56, 430.0), None, (("Geometry", "Transform Geometry", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Transform Geometry": ("GeometryNodeTransform", (845.25, 425.13), None, (("Geometry", "Join Geometry", "Geometry"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Translation", "Group Input", "Point 1"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-1164.39, -232.27), None, (("Vector", "Group Input", "Point 1"), ("Vector#1", "Group Input", "Point 2"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (-507.11, -199.32), None, (("Vector", "Combine XYZ.001", "Vector"), ("Vector#1", "Combine XYZ.003", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (-505.65, -70.26), None, (("Vector", "Combine XYZ.004", "Vector"), ("Vector#1", "Combine XYZ.003", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (-510.86, 64.73), None, (("Vector", "Combine XYZ.002", "Vector"), ("Vector#1", "Combine XYZ.003", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (-1173.43, -397.11), None, (("Vector", "Group Input", "Point 2"), ("Vector#1", "Group Input", "Point 1"), )),
        }