import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCylinderMeshing import SPCylinderMeshing
from nodebpy_lib.SPInterpolateCurveOrFlatPatch import SPInterpolateCurveOrFlatPatch
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSteinmetzCurve import SPSteinmetzCurve


class PROTOCylinderCylinderIntersection(CustomGeometryGroup):
    _name = "PROTO Cylinder-Cylinder Intersection"
    _tree_properties = {"default_group_node_width": 240, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        tilt = tree.inputs.float("Tilt", 0.0, min_value=-math.pi, max_value=math.pi, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        object = tree.inputs.object("Object", optional_label=True)
        _flip = tree.inputs.boolean("Flip", False, structure_type="SINGLE", force_non_field=True)
        switch = tree.inputs.boolean("Switch", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        integer_math = g.Integer(64).o.integer.divide_ceiling(2)
        integer_math_1 = (integer_math + integer_math).props(hide=True)
        with g.Frame("Target Radius"):
            sample_index = g.SampleIndex.point.float(g.ObjectInfo(object).o.geometry, g.NamedAttribute.float("radius_length").o.attribute)
        reroute = g.Reroute(input=sample_index.o.value).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Radius"):
            sp_cylinder_meshing = SPCylinderMeshing(**{"Control Geom": separate_geometry.o.inverted}).props(width=371.89)
            sample_index_1 = g.SampleIndex.point.float(separate_geometry.o.inverted, sp_cylinder_meshing.o.radius_length)
            sample_index_2 = g.SampleIndex.point.float(separate_geometry.o.inverted, sp_cylinder_meshing.o.radius_length, 1)
        reroute_1 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=sample_index_2.o.value).props(width=19.0).o.output).props(width=19.0)
        value = g.Value(0.000001)
        boolean_math = g.Compare.float.equal(reroute_1, reroute, value).o.result & g.Compare.integer.equal(g.Index().o.index % integer_math, integer_math // 2)
        sp_steinmetz_curve = SPSteinmetzCurve(Tilt=math.pi - tilt, R1=reroute_1, R2=reroute, Resolution=integer_math_1, Tolerence=value).props(width=240.0)
        math_1 = (sp_steinmetz_curve.o.sol_1 / reroute_2).props(hide=True)
        math_2 = (sp_steinmetz_curve.o.zero_1 / reroute_2).props(hide=True)
        with g.Frame("Rest of Contour"):
            with g.Frame("New contour"):
                reroute_3 = g.Reroute(input=math_2).props(width=19.0)
                index_switch = g.IndexSwitch.vector(g.Index(), (g.CombineXYZ(y=reroute_3, x=-math.pi), (-math.pi, 1.0, 0.0), (math.pi, 1.0, 0.0), g.CombineXYZ(y=reroute_3, x=math.pi)))
                store_named_attribute = (
                    g.MeshLine(4)
                    >> g.SetPosition(position=index_switch)
                    >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)
                )
                delete_geometry = g.DeleteGeometry.edge(g.Switch.geometry(True, separate_geometry.o.selection, store_named_attribute), g.Compare.integer.equal(g.Index(), 3))
            reroute_4 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            domain_size = g.DomainSize(reroute_4).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal(domain_size.o.point_count, 0)
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            with g.Frame():
                domain_size_1 = g.DomainSize(reroute_5).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                field_to_list = g.FieldToList(count=domain_size_1.o.point_count, items={"Position": g.SampleIndex.point.vector(reroute_5, g.Position(), g.Index())})
                compare_1 = g.Compare(a=field_to_list, b=(-3.14159, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
                compare_2 = g.Compare(a=field_to_list, b=(3.14159, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
                compare_3 = g.Compare.integer.equal(field_to_list.o.position.filter(compare_1.o.result | compare_2).list_length(), 2)
            boolean_math_1 = compare.o.result | compare_3
            _set_position = (
                g.Reroute(input=reroute_4.o.output).props(width=19.0)
                >> g.SetPosition()
            )
            _switch_1 = g.Switch.geometry()
            _switch_2 = compare.o.result.switch.geometry(true=delete_geometry)
        math_3 = (sp_steinmetz_curve.o.sol_2 / reroute_2).props(hide=True)
        _math_4 = (sp_steinmetz_curve.o.zero_2 / reroute_2).props(hide=True)
        switch_3 = sp_steinmetz_curve.o._2_separate_curves.switch.integer(integer_math_1, integer_math)
        with g.Frame("Intersection segment"):
            reroute_6 = g.Reroute(input=sp_steinmetz_curve.o.t).props(width=19.0)
            mesh_line = g.MeshLine(count=switch_3 + 1, offset=(0.0, 0.0, 0.0)).props(hide=True)
            set_position_1 = g.SetPosition(geometry=mesh_line, position=g.CombineXYZ(x=reroute_6, y=g.Reroute(input=math_1).props(width=19.0)))
            join_geometry = g.JoinGeometry((set_position_1, g.SetPosition(geometry=mesh_line, position=g.CombineXYZ(x=reroute_6, y=math_3))))
            store_named_attribute_1 = (
                (switch.switch.geometry(set_position_1, join_geometry) >> g.StoreNamedAttribute.point.integer(name="Degree", value=3)).props(width=140.0)
                >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=boolean_math)
            )
            store_named_attribute_2 = (
                SPInterpolateCurveOrFlatPatch(Geometry=store_named_attribute_1, Parametrization="Chord-length").props(width=222.51)
                >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
            )
        store_named_attribute_3 = (
            g.JoinGeometry((delete_geometry, store_named_attribute_2))
            >> g.MergeByDistance()
            >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
        )
        join_geometry_1 = g.JoinGeometry((separate_geometry.o.inverted, store_named_attribute_3))
        _sp_pass_trough = SPPassTrough(Geom=join_geometry_1, All=geometry, **{"Skip Condition": ~boolean_math_1}).props(width=160.0, mute=True)

        join_geometry_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1933.77, -152.6), "Frame.010", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (914.43, -236.44), "Frame.006", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (3759.85, 184.55), None, (("Boolean", "Boolean Math", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1125.63, -1152.62), None, (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (76.5, -453.48), "Frame.009", (("Y", "Reroute", "Output"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (76.72, -583.41), "Frame.009", (("Y", "Reroute", "Output"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (178.7, -228.22), "Frame.008", (("X", "Reroute.004", "Output"), ("Y", "Reroute.002", "Output"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (169.91, -391.0), "Frame.008", (("X", "Reroute.004", "Output"), ("Y", "Math.017", "Value"), )),
            "Compare": ("FunctionNodeCompare", (902.86, -385.95), "Frame.009", (("A", "Index.001", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (1410.9, -36.09), "Frame.010", (("A", "Domain Size", "Point Count"), )),
            "Compare.003": ("FunctionNodeCompare", (737.98, -115.04), "Frame.006", (("A", "Field to List", "Position"), )),
            "Compare.004": ("FunctionNodeCompare", (740.19, -377.83), "Frame.006", (("A", "Field to List", "Position"), )),
            "Compare.005": ("FunctionNodeCompare", (1439.25, -30.42), "Frame.006", (("A", "List Length", "Length"), )),
            "Compare.006": ("FunctionNodeCompare", (-380.75, -951.69), None, (("A", "Reroute.005", "Output"), ("B", "Reroute.007", "Output"), ("Epsilon", "Value", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (809.46, -1245.99), None, (("A", "Integer Math.002", "Value"), ("B", "Integer Math.001", "Value"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1162.07, -205.85), "Frame.009", (("Geometry", "Switch", "Output"), ("Selection", "Compare", "Result"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1241.92, -65.37), "Frame.010", (("Geometry", "Reroute.010", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (226.93, -85.83), "Frame.006", (("Geometry", "Reroute.006", "Output"), )),
            "Field to List": ("GeometryNodeFieldToList", (482.67, -114.2), "Frame.006", (("Count", "Domain Size.001", "Point Count"), ("Position", "Sample Index.003", "Value"), )),
            "Filter List": ("GeometryNodeFilterList", (1085.79, -92.67), "Frame.006", (("List", "Field to List", "Position"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Frame": ("NodeFrame", (-1862.47, -81.61), None, ()),
            "Frame.004": ("NodeFrame", (-1693.06, -586.67), None, ()),
            "Frame.006": ("NodeFrame", (286.87, -267.92), "Frame.010", ()),
            "Frame.008": ("NodeFrame", (401.82, -560.61), None, ()),
            "Frame.009": ("NodeFrame", (649.95, -1280.76), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (-186.82, 1567.62), None, ()),
            "Group": ("GeometryNodeGroup", (-717.12, -364.08), None, (("R1", "Reroute.005", "Output"), ("R2", "Reroute.007", "Output"), ("Resolution", "Integer Math.003", "Value"), ("Tilt", "Math.024", "Value"), ("Tolerence", "Value", "Value"), )),
            "Group Input": ("NodeGroupInput", (-2530.54, 11.06), None, ()),
            "Group Output": ("NodeGroupOutput", (4265.35, -35.81), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.29, -157.06), "Frame", (("Control Geom", "Separate Geometry", "Inverted"), )),
            "Index": ("GeometryNodeInputIndex", (32.64, -451.44), "Frame.006", ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (298.49, -342.53), "Frame.009", (("0", "Combine XYZ", "Vector"), ("3", "Combine XYZ.001", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (724.8, -434.24), "Frame.009", ()),
            "Index.002": ("GeometryNodeInputIndex", (78.97, -393.91), "Frame.009", ()),
            "Index.003": ("GeometryNodeInputIndex", (260.53, -1214.65), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (30.07, -36.09), "Frame.008", (("Value", "Switch.001", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (469.65, -1403.83), None, (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (479.32, -1253.75), None, (("Value", "Index.003", "Index"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-970.75, -935.39), None, (("Value", "Integer Math.004", "Value"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-1158.23, -994.41), None, (("Value", "Integer.001", "Integer"), )),
            "Integer.001": ("FunctionNodeInputInt", (-1398.55, -1072.03), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3369.97, -97.82), None, (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Store Named Attribute.006", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2306.48, -664.34), None, (("Geometry", "Delete Geometry", "Geometry"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (688.24, -336.13), "Frame.008", (("Geometry", "Set Position.004", "Geometry"), ("Geometry", "Set Position.005", "Geometry"), )),
            "List Length": ("GeometryNodeListLength", (1263.65, -75.38), "Frame.006", (("List", "Filter List", "Selection"), )),
            "Math.015": ("ShaderNodeMath", (-317.67, -595.21), None, (("Value", "Group", "Sol 1"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.016": ("ShaderNodeMath", (-317.67, -634.52), None, (("Value", "Group", "Zero 1"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.017": ("ShaderNodeMath", (-316.8, -675.65), None, (("Value", "Group", "Sol 2"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.018": ("ShaderNodeMath", (-316.8, -714.97), None, (("Value", "Group", "Zero 2"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.024": ("ShaderNodeMath", (-993.66, -394.5), None, (("Value#1", "Group Input", "Tilt"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2500.6, -629.94), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (303.25, -55.89), "Frame.009", ()),
            "Mesh Line.002": ("GeometryNodeMeshLine", (197.49, -73.95), "Frame.008", (("Count", "Integer Math", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-2521.97, -245.28), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.02, -267.17), "Frame.004", ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.86, -51.06), "Frame.004", (("Object", "Group Input", "Object"), )),
            "Position": ("GeometryNodeInputPosition", (30.27, -389.03), "Frame.006", ()),
            "Reroute": ("NodeReroute", (35.21, -604.95), "Frame.009", (("Input", "Math.016", "Value"), )),
            "Reroute.001": ("NodeReroute", (-856.91, -678.67), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.002": ("NodeReroute", (116.06, -309.4), "Frame.008", (("Input", "Math.015", "Value"), )),
            "Reroute.003": ("NodeReroute", (-386.68, -692.07), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (68.43, -288.57), "Frame.008", (("Input", "Group", "t"), )),
            "Reroute.005": ("NodeReroute", (-804.92, -561.43), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.006": ("NodeReroute", (277.64, -535.61), "Frame.010", (("Input", "Reroute.010", "Output"), )),
            "Reroute.007": ("NodeReroute", (-945.56, -677.17), None, (("Input", "Sample Index.002", "Value"), )),
            "Reroute.010": ("NodeReroute", (35.21, -150.98), "Frame.010", (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.012": ("NodeReroute", (189.46, -1018.93), "Frame.010", (("Input", "Reroute.010", "Output"), )),
            "SP - Interpolate Curve or FlatPatch": ("GeometryNodeGroup", (1263.7, -139.15), "Frame.008", (("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (4033.13, -154.52), None, (("All", "Group Input", "Geometry"), ("Geom", "Join Geometry", "Geometry"), ("Skip Condition", "Boolean Math.002", "Boolean"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (500.64, -56.09), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Group.001", "radius_length"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (490.3, -267.94), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Group.001", "radius_length"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (197.31, -55.83), "Frame.004", (("Geometry", "Object Info", "Geometry"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (229.8, -212.38), "Frame.006", (("Geometry", "Reroute.006", "Output"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-2267.31, 73.41), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (495.75, -93.92), "Frame.009", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1481.41, -982.78), "Frame.010", (("Geometry", "Reroute.012", "Output"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (455.76, -61.03), "Frame.008", (("Geometry", "Mesh Line.002", "Mesh"), ("Position", "Combine XYZ.004", "Vector"), )),
            "Set Position.005": ("GeometryNodeSetPosition", (452.93, -281.17), "Frame.008", (("Geometry", "Mesh Line.002", "Mesh"), ("Position", "Combine XYZ.005", "Vector"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1514.37, -113.04), "Frame.008", (("Geometry", "SP - Interpolate Curve or FlatPatch", "Geometry"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (704.52, -169.42), "Frame.009", (("Geometry", "Set Position.001", "Geometry"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (890.17, -117.87), "Frame.008", (("Geometry", "Switch.004", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1060.53, -135.25), "Frame.008", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Boolean Math.003", "Boolean"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (2699.01, -516.44), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (920.08, -202.29), "Frame.009", (("False", "Separate Geometry", "Selection"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (-374.6, -794.89), None, (("False", "Integer Math.003", "Value"), ("Switch", "Group", "2 Separate Curves"), ("True", "Integer Math.004", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (2332.12, -1167.92), "Frame.010", (("Switch", "Compare.002", "Result"), ("True", "Delete Geometry", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (2454.81, -948.82), "Frame.010", ()),
            "Switch.004": ("GeometryNodeSwitch", (718.27, -147.19), "Frame.008", (("False", "Set Position.004", "Geometry"), ("Switch", "Group Input", "Switch"), ("True", "Join Geometry.002", "Geometry"), )),
            "Value": ("ShaderNodeValue", (-1032.13, -733.8), None, ()),
        }