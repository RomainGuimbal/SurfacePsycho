import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCylinderMeshing import SPCylinderMeshing
from nodebpy_lib.SPInterpolateCurveOrFlatPatch import SPInterpolateCurveOrFlatPatch


class PROTO3toepz(CustomGeometryGroup):
    _name = "PROTO 3toepz"
    _tree_properties = {"default_group_node_width": 120, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        tilt = tree.inputs.float("Tilt", 0.0, min_value=-math.pi, max_value=math.pi, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((-math.pi, 0.0, 0.0), (-math.pi, 1.0, 0.0), (math.pi, 1.0, 0.0), (math.pi, 0.0, 0.0)))
        integer = g.Integer(64).props(label="Count")
        with g.Frame():
            math_1 = (g.Index().o.index / (integer.o.integer - 1).props(width=128.05, hide=True)).props(label="t", width=100.0, hide=True)
        math_2 = tilt - math.pi / 4
        math_3 = math_1 * math.pi
        mesh_line = g.MeshLine(count=integer, offset=(0.0, 0.0, 0.0)).props(hide=True)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Radius"):
            sp_cylinder_meshing = SPCylinderMeshing(**{"Control Geom": separate_geometry.o.inverted}).props(width=371.89)
            sample_index = g.SampleIndex.point.float(separate_geometry.o.inverted, sp_cylinder_meshing.o.radius_length)
            sample_index_1 = g.SampleIndex.point.float(separate_geometry.o.inverted, sp_cylinder_meshing.o.radius_length, 1)
        math_4 = sample_index.o.value / sample_index_1
        math_5 = math_4 * (1.5707936 - math_2).tan()
        with g.Frame():
            math_6 = math_1 * math.pi
            math_7 = (math_5 * (math_6 + g.Value().props(label="Phase")).props(hide=True).sin().props(hide=True)).props(hide=True)
            combine_xyz = g.CombineXYZ(x=math_6, y=math_7)
        store_named_attribute = (
            g.MeshLine(4)
            >> g.SetPosition(position=index_switch)
            >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)
        )
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(g.SetPosition(geometry=mesh_line, position=combine_xyz), name="Degree", value=3).props(width=140.0)
        math_8 = (math_4 * math_2.tan() * (math_3 + g.Value().props(label="Phase")).props(hide=True).sin().props(hide=True)).props(hide=True)
        store_named_attribute_2 = g.StoreNamedAttribute.point.integer(g.SetPosition(geometry=mesh_line, position=g.CombineXYZ(x=math_3 + -3.14159, y=math_8)), name="Degree", value=3).props(width=140.0)
        store_named_attribute_3 = (
            g.JoinGeometry((SPInterpolateCurveOrFlatPatch(Geometry=store_named_attribute_2).props(width=183.17), SPInterpolateCurveOrFlatPatch(Geometry=store_named_attribute_1).props(width=183.17)))
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1))
            >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
        )
        join_geometry = g.JoinGeometry((g.Switch.geometry(True, separate_geometry.o.selection, store_named_attribute), store_named_attribute_3))
        join_geometry_1 = g.JoinGeometry((separate_geometry.o.inverted, g.MergeByDistance(join_geometry)))

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (697.74, -50.21), "Frame.001", (("X", "Math.011", "Value"), ("Y", "Math.010", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (697.77, -50.15), "Frame.002", (("X", "Math.017", "Value"), ("Y", "Math.013", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (2665.53, -301.78), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Frame": ("NodeFrame", (-1273.76, -84.79), None, ()),
            "Frame.001": ("NodeFrame", (589.24, -833.29), None, ()),
            "Frame.002": ("NodeFrame", (588.18, -503.47), None, ()),
            "Frame.010": ("NodeFrame", (174.71, -609.35), None, ()),
            "Group Input": ("NodeGroupInput", (-1868.18, 11.06), None, ()),
            "Group Output": ("NodeGroupOutput", (4048.3, 38.24), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.05, -157.25), "Frame", (("Control Geom", "Separate Geometry", "Inverted"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (735.95, 678.22), None, (("Index", "Index.002", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (493.84, 594.42), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (36.0, -30.07), "Frame.010", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.17, -99.98), "Frame.010", (("Value", "Integer.001", "Integer"), )),
            "Integer.001": ("FunctionNodeInputInt", (-19.95, -413.33), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3872.95, 34.01), None, (("Geometry", "Merge by Distance", "Geometry"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3398.48, -109.13), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Geometry", "Switch", "Output"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2298.95, -736.14), None, (("Geometry", "SP - Interpolate Curve or FlatPatch", "Geometry"), ("Geometry", "SP - Interpolate Curve or FlatPatch.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-520.49, -596.04), None, (("Value", "Math.006", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-301.68, -495.48), None, (("Value", "Math.002", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-535.79, -355.88), None, (("Value", "Sample Index", "Value"), ("Value#1", "Sample Index.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-553.42, -769.68), None, (("Value", "Math.005", "Value"), )),
            "Math.004": ("ShaderNodeMath", (-309.76, -732.4), None, (("Value", "Math.002", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.005": ("ShaderNodeMath", (-743.09, -761.17), None, (("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (-1238.64, -647.24), None, (("Value", "Group Input", "Tilt"), )),
            "Math.007": ("ShaderNodeMath", (274.43, -188.04), "Frame.001", (("Value", "Math.015", "Value"), )),
            "Math.009": ("ShaderNodeMath", (274.46, -187.98), "Frame.002", (("Value", "Math.016", "Value"), )),
            "Math.010": ("ShaderNodeMath", (507.12, -136.03), "Frame.001", (("Value", "Math.004", "Value"), ("Value#1", "Math.007", "Value"), )),
            "Math.011": ("ShaderNodeMath", (30.2, -30.05), "Frame.001", (("Value", "Math.012", "Value"), )),
            "Math.012": ("ShaderNodeMath", (218.95, -74.93), "Frame.010", (("Value", "Index.005", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Math.013": ("ShaderNodeMath", (507.15, -135.97), "Frame.002", (("Value", "Math.001", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.014": ("ShaderNodeMath", (30.23, -29.99), "Frame.002", (("Value", "Math.012", "Value"), )),
            "Math.015": ("ShaderNodeMath", (262.24, -149.66), "Frame.001", (("Value", "Math.011", "Value"), ("Value#1", "Value", "Value"), )),
            "Math.016": ("ShaderNodeMath", (262.27, -149.6), "Frame.002", (("Value", "Math.014", "Value"), ("Value#1", "Value.001", "Value"), )),
            "Math.017": ("ShaderNodeMath", (971.73, -269.6), None, (("Value", "Math.014", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (3592.61, -74.74), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (745.27, 956.54), None, ()),
            "Mesh Line.003": ("GeometryNodeMeshLine", (1389.76, -450.34), None, (("Count", "Integer.001", "Integer"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1930.42, -245.28), None, ()),
            "SP - Interpolate Curve or FlatPatch": ("GeometryNodeGroup", (1962.23, -851.6), None, (("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "SP - Interpolate Curve or FlatPatch.001": ("GeometryNodeGroup", (1962.23, -431.01), None, (("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (500.4, -56.27), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Group.001", "radius_length"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (488.45, -268.12), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Group.001", "radius_length"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-1471.08, 73.41), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1052.07, 474.07), None, (("Geometry", "Mesh Line.001", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (1560.33, -848.09), None, (("Geometry", "Mesh Line.003", "Mesh"), ("Position", "Combine XYZ.003", "Vector"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (1566.14, -427.49), None, (("Geometry", "Mesh Line.003", "Mesh"), ("Position", "Combine XYZ.004", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2959.56, -273.47), None, (("Geometry", "Join Geometry.002", "Geometry"), ("Value", "Compare.001", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3146.08, -252.26), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1230.17, 417.04), None, (("Geometry", "Set Position.001", "Geometry"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1428.28, 401.87), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (1760.45, -840.67), None, (("Geometry", "Set Position.003", "Geometry"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1766.26, -420.08), None, (("Geometry", "Set Position.004", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (1643.85, 369.01), None, (("False", "Separate Geometry", "Selection"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Value": ("ShaderNodeValue", (63.64, -222.26), "Frame.001", ()),
            "Value.001": ("ShaderNodeValue", (63.67, -222.21), "Frame.002", ()),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (2500.1, -367.58), None, ()),
        }