import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSphereInfo import SPSphereInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPSphereToNURBS(CustomGeometryGroup):
    _name = "SP - Sphere to NURBS"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to split into two parts")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Mesh"):
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": 8}).props(width=160.0)
            with g.Frame():
                integer_math = g.IntegerMath(value=sp_grid_coordinates.o.index_v > 1, value_001=sp_grid_coordinates.o.index_v > 2)
                index_switch = g.IndexSwitch.float(integer_math, (-1.0, 0.0, 1.0))
            with g.Frame():
                boolean_math = g.Compare.integer.equal(sp_grid_coordinates.o.index_v, 0).o.result | g.Compare.integer.equal(sp_grid_coordinates.o.index_v, 4)
            integer_math_1 = (sp_grid_coordinates.o.index_u % 4).props(width=127.95)
            with g.Frame():
                integer_math_2 = ((sp_grid_coordinates.o.index_u - 2) % 8).props(width=127.95) // 5
                switch = (boolean_math | g.Compare.integer.equal(integer_math_1, 2)).props(hide=True).switch.integer(((integer_math_2 + integer_math_2).props(width=127.95) - 1).props(width=127.95))
            with g.Frame():
                integer_math_3 = sp_grid_coordinates.o.index_u // 5
                switch_1 = (g.Compare.integer.equal(integer_math_1, 0).o.result | boolean_math).props(hide=True).switch.integer((1 - (integer_math_3 + integer_math_3).props(width=127.95)).props(width=127.95))
            set_position = (SPGridMesh(**{"U Count": 8, "V Count": 5}).props(width=160.0) >> g.SetPosition(position=g.CombineXYZ(x=switch, y=switch_1, z=index_switch))).props(width=160.04)
        with g.Frame("Attr"):
            with g.Frame():
                index = g.Index()
                compare = index < 2
                compare_1 = index < 1
                store_named_attribute = (((set_position >> g.StoreNamedAttribute.point.integer(selection=compare, name="Degrees", value=2)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=compare, name="IsClamped", value=(~compare_1).props(hide=True))).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=compare, name="IsPeriodic", value=compare_1)).props(width=140.0)
            with g.Frame("Knot"):
                with g.Frame("Periodic Bezier-like NURBS"):
                    index_1 = g.Index()
                    compare_2 = index_1 < 6
                    index_2 = g.Index()
                    _math_1 = index_2.o.index + -1.01
                    store_named_attribute_1 = ((store_named_attribute >> g.StoreNamedAttribute.point.float(selection=compare_2, name="Knot U", value=(index_2.o.index - 1) / 4.0 * math.tau)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_2, name="Multiplicity U", value=g.IndexSwitch.integer(index_1, (1, 2, 2, 2, 2, 2)))).props(width=140.0)
                with g.Frame("Bezier"):
                    index_3 = g.Index()
                    compare_3 = index_3 < 3
                    store_named_attribute_2 = ((store_named_attribute_1 >> g.StoreNamedAttribute.point.float(selection=compare_3, name="Knot V", value=g.IndexSwitch.float(index_3, (-math.pi / 2, 0.0, 1.5708)))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=compare_3, name="Multiplicity V", value=g.IndexSwitch.integer(index_3, (3, 2, 3)))).props(width=140.0)
            with g.Frame("Weight"):
                sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": 8}).props(width=160.0)
                compare_4 = g.Compare.integer.not_equal(sp_grid_coordinates_1.o.index_u % 2, sp_grid_coordinates_1.o.index_v % 2)
                boolean_math_1 = g.Compare.integer.equal(sp_grid_coordinates_1.o.index_u % 2, 1).o.result & sp_grid_coordinates_1.o.index_v % 2
                integer_math_4 = g.IntegerMath(value=compare_4, value_001=g.IntegerMath(value=boolean_math_1, value_001=boolean_math_1))
                store_named_attribute_3 = (store_named_attribute_2 >> g.StoreNamedAttribute.point.float(name="Weight", value=g.IndexSwitch.float(integer_math_4, (1.0, 0.7071068, 0.5)))).props(width=140.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Basis"):
            sp_sphere_info = SPSphereInfo(CP=separate_geometry.o.inverted).props(width=160.0)
            combine_transform = g.CombineTransform(translation=sp_sphere_info.o.basis.translation, rotation=sp_sphere_info.o.basis.rotation, scale=sp_sphere_info.o.radius)
        transform_geometry = (store_named_attribute_3 >> g.TransformGeometry(transform=combine_transform, mode="Matrix")).props(width=140.0)
        join_geometry = g.JoinGeometry((transform_geometry, separate_geometry.o.selection))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (197.32, -98.73), "Frame.003", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (379.95, -392.98), "Frame.011", (("Boolean", "Compare.008", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (823.35, -199.96), "Frame.002", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (553.19, -196.01), "Frame.001", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (607.58, -397.58), "Frame.010", (("Boolean", "Compare", "Result"), ("Boolean#1", "Integer Math.013", "Value"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (432.63, -73.25), "Frame.006", (("Rotation", "Separate Transform", "Rotation"), ("Scale", "Group.003", "Radius"), ("Translation", "Separate Transform", "Translation"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1706.25, -449.93), "Frame.004", (("X", "Switch.002", "Output"), ("Y", "Switch.001", "Output"), ("Z", "Index Switch", "Output"), )),
            "Compare": ("FunctionNodeCompare", (447.36, -332.86), "Frame.010", (("A", "Integer Math.011", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (35.95, -30.27), "Frame", (("A", "Group.006", "Index V"), )),
            "Compare.002": ("FunctionNodeCompare", (30.07, -206.16), "Frame", (("A", "Group.006", "Index V"), )),
            "Compare.003": ("FunctionNodeCompare", (648.57, -167.48), "Frame.002", (("A", "Integer Math.002", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (361.83, -168.79), "Frame.001", (("A", "Integer Math.002", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (29.93, -30.31), "Frame.003", (("A", "Group.006", "Index V"), )),
            "Compare.006": ("FunctionNodeCompare", (30.85, -189.5), "Frame.003", (("A", "Group.006", "Index V"), )),
            "Compare.007": ("FunctionNodeCompare", (201.82, -250.33), "Frame.011", (("A", "Index", "Index"), )),
            "Compare.008": ("FunctionNodeCompare", (207.98, -410.4), "Frame.011", (("A", "Index", "Index"), )),
            "Compare.010": ("FunctionNodeCompare", (563.44, -92.81), "Frame.010", (("A", "Integer Math.007", "Value"), ("B", "Integer Math.010", "Value"), )),
            "Compare.012": ("FunctionNodeCompare", (585.64, -227.78), "Frame.009", (("A", "Index.001", "Index"), )),
            "Compare.013": ("FunctionNodeCompare", (223.98, -242.18), "Frame.008", (("A", "Index.003", "Index"), )),
            "Frame": ("NodeFrame", (1016.47, -752.33), "Frame.004", ()),
            "Frame.001": ("NodeFrame", (707.29, -394.98), "Frame.004", ()),
            "Frame.002": ("NodeFrame", (373.76, -36.04), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (256.76, -595.62), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-2545.41, 1319.86), None, ()),
            "Frame.005": ("NodeFrame", (-410.29, 1361.04), None, ()),
            "Frame.006": ("NodeFrame", (805.24, -795.67), None, ()),
            "Frame.007": ("NodeFrame", (30.18, -654.32), "Frame.005", ()),
            "Frame.008": ("NodeFrame", (1090.59, -51.27), "Frame.007", ()),
            "Frame.009": ("NodeFrame", (30.18, -36.04), "Frame.007", ()),
            "Frame.010": ("NodeFrame", (369.0, -1417.65), "Frame.005", ()),
            "Frame.011": ("NodeFrame", (359.47, -36.04), "Frame.005", ()),
            "Group Input": ("NodeGroupInput", (-2860.38, -1191.97), None, ()),
            "Group Output": ("NodeGroupOutput", (2295.44, -1119.81), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (30.39, -116.68), "Frame.006", (("CP", "Separate Geometry", "Inverted"), )),
            "Group.004": ("GeometryNodeGroup", (1702.87, -172.93), "Frame.004", ()),
            "Group.006": ("GeometryNodeGroup", (30.09, -429.2), "Frame.004", ()),
            "Group.007": ("GeometryNodeGroup", (30.43, -283.7), "Frame.010", ()),
            "Index": ("GeometryNodeInputIndex", (30.35, -407.05), "Frame.011", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (424.74, -48.16), "Frame", (("Index", "Integer Math", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1041.43, -259.16), "Frame.010", (("Index", "Integer Math.014", "Value"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (227.82, -402.04), "Frame.008", (("Index", "Index.003", "Index"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (586.37, -386.98), "Frame.009", (("Index", "Index.001", "Index"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (217.03, -36.18), "Frame.008", (("Index", "Index.003", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (380.47, -307.57), "Frame.009", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.2, -89.93), "Frame.009", ()),
            "Index.003": ("GeometryNodeInputIndex", (29.96, -440.8), "Frame.008", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (231.21, -77.65), "Frame", (("Value", "Compare.001", "Result"), ("Value#1", "Compare.002", "Result"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.2, -58.57), "Frame.002", (("Value", "Group.006", "Index U"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (446.48, -412.24), "Frame.004", (("Value", "Group.006", "Index U"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (656.29, -30.32), "Frame.002", (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (503.75, -32.28), "Frame.002", (("Value", "Integer Math.006", "Value"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (192.54, -61.93), "Frame.002", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (328.73, -58.66), "Frame.002", (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (378.22, -35.9), "Frame.010", (("Value", "Group.007", "Index U"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (389.25, -29.95), "Frame.001", (("Value#1", "Integer Math.009", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (201.2, -54.76), "Frame.001", (("Value", "Integer Math.012", "Value"), ("Value#1", "Integer Math.012", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (376.04, -170.68), "Frame.010", (("Value", "Group.007", "Index V"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (282.0, -335.3), "Frame.010", (("Value", "Group.007", "Index U"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (30.3, -80.89), "Frame.001", (("Value", "Group.006", "Index U"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (360.69, -524.01), "Frame.010", (("Value", "Group.007", "Index V"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (852.06, -236.11), "Frame.010", (("Value", "Compare.010", "Result"), ("Value#1", "Integer Math.015", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (790.77, -396.55), "Frame.010", (("Value", "Boolean Math.005", "Boolean"), ("Value#1", "Boolean Math.005", "Boolean"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (195.29, -65.46), "Frame.009", (("Value", "Index.002", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1932.06, -1123.45), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Math": ("ShaderNodeMath", (191.34, -223.71), "Frame.009", (("Value", "Index.002", "Index"), )),
            "Math.002": ("ShaderNodeMath", (360.82, -63.78), "Frame.009", (("Value", "Integer Math.016", "Value"), )),
            "Math.003": ("ShaderNodeMath", (562.5, -62.77), "Frame.009", (("Value", "Math.002", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (176.42, -1271.26), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (398.89, -1146.82), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (248.52, -36.04), "Frame.006", (("Transform", "Group.003", "Basis"), )),
            "Set Position": ("GeometryNodeSetPosition", (1907.78, -321.72), "Frame.004", (("Geometry", "Group.004", "Mesh"), ("Position", "Combine XYZ", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (415.23, -50.4), "Frame.011", (("Geometry", "Set Position", "Geometry"), ("Selection", "Compare.007", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (581.53, -137.87), "Frame.011", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare.007", "Result"), ("Value", "Boolean Math.001", "Boolean"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (755.88, -291.44), "Frame.011", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Compare.007", "Result"), ("Value", "Compare.008", "Result"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (866.37, -55.89), "Frame.009", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Selection", "Compare.012", "Result"), ("Value", "Math.003", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (432.83, -70.92), "Frame.008", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Selection", "Compare.013", "Result"), ("Value", "Index Switch.004", "Output"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (866.37, -245.95), "Frame.009", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Compare.012", "Result"), ("Value", "Index Switch.003", "Output"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (432.83, -260.39), "Frame.008", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Selection", "Compare.013", "Result"), ("Value", "Index Switch.002", "Output"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (1321.36, -225.63), "Frame.010", (("Geometry", "Store Named Attribute.007", "Geometry"), ("Value", "Index Switch.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (738.99, -91.9), "Frame.001", (("False", "Integer Math.008", "Value"), ("Switch", "Boolean Math.003", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (1078.0, -49.81), "Frame.002", (("False", "Integer Math.003", "Value"), ("Switch", "Boolean Math.002", "Boolean"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1611.43, -787.08), None, (("Geometry", "Store Named Attribute.008", "Geometry"), ("Transform", "Combine Transform", "Transform"), )),
        }