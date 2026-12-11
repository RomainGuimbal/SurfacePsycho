import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.SPTorusCP import SPTorusCP
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.math_utils.SPAngleBetweenVectors import SPAngleBetweenVectors
from nodebpy_lib.utils.math_utils.SPPlanePlaneIntersection import SPPlanePlaneIntersection


class FilletTorii(CustomGeometryGroup):
    _name = "Fillet torii"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 120}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        component = tree.inputs.geometry("Component")
        result = tree.inputs.boolean("Result", False)
        value = tree.inputs.float("Value", 0.0)
        matrix = tree.inputs.matrix("Matrix")
        edge_index = tree.inputs.integer("Edge Index", 0, description="An edge connected to the face, chosen by the sort index")
        radius = tree.inputs.float("Radius", 0.5, hide_value=True, subtype="DISTANCE")
        edge_index_1 = tree.inputs.integer("Edge Index", 0, description="An edge connected to the face, chosen by the sort index")
        attribute = tree.inputs.float("Attribute", 0.0)
        angle = tree.inputs.float("Angle", 0.0, subtype="ANGLE")
        value_1 = tree.inputs.float("Value", 0.0)
        value_2 = tree.inputs.float("Value", 0.0)
        value_3 = tree.inputs.float("Value", 0.0)
        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        vector_1 = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True)
        geometry_001 = tree.outputs.geometry("Geometry.001", description="Result of joining generated geometries from each iteration")
        contours = tree.outputs.geometry("Contours", description="Result of joining generated geometries from each iteration")

        reroute = g.Reroute(input=attribute).props(width=19.0)
        with g.Frame("Cropped for fillet"):
            reroute_1 = g.Reroute(input=result).props(width=19.0)
            reroute_2 = g.Reroute(input=component).props(width=19.0)
            reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
            for_each = g.ForEachGeometryElementZone(geometry=reroute_2, selection=reroute_1)
            output = for_each.items.float((reroute_3.o.output / g.Reroute(input=value_1).props(width=19.0)).props(hide=True), "Output")
            output_002 = for_each.items.float((reroute_3.o.output / g.Reroute(input=value_2).props(width=19.0)).props(hide=True), "Output.002")
            output_001 = for_each.items.integer(edge_index, "Output.001")
            output_003 = for_each.items.integer(edge_index_1, "Output.003")
            geometry = for_each.generated_items.geometry(name="Geometry")
            mesh_line = g.MeshLine.end_points(2, g.CombineXYZ(y=output.output, x=-math.pi), g.CombineXYZ(y=output.output, x=math.pi)).props(width=156.37)
            mesh_line_1 = g.MeshLine.end_points(2, g.CombineXYZ(y=output_002.output, x=-math.pi), g.CombineXYZ(y=output_002.output, x=math.pi)).props(width=156.37)
            store_named_attribute = (
                g.GeometryToInstance(mesh_line_1)
                >> g.StoreNamedAttribute.instance.integer(name="Cylinder id", value=output_003.output)
                >> g.StoreNamedAttribute.instance.integer(name="Point id", value=for_each.index)
            )
            store_named_attribute_1 = (
                g.GeometryToInstance(mesh_line)
                >> g.StoreNamedAttribute.instance.integer(name="Cylinder id", value=output_001.output)
                >> g.StoreNamedAttribute.instance.integer(name="Point id", value=for_each.index)
            )
            g.JoinGeometry((store_named_attribute_1, store_named_attribute)) >> geometry.input
        with g.Frame():
            with g.Frame():
                reroute_4 = g.Reroute(input=vector).props(width=19.0)
                reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_6 = g.Reroute(input=vector_1).props(width=19.0)
                vector_math = reroute_6.o.output * reroute_5
                vector_math_1 = reroute_4.o.output.cross(reroute_6)
                vector_math_2 = reroute_4.o.output * reroute_5
                sp_plane_plane_intersection = SPPlanePlaneIntersection(_named_links=[("Point", vector_math_2), ("Normal", g.Reroute(input=reroute_4.o.output).props(width=19.0)), ("Point", vector_math), ("Normal", g.Reroute(input=reroute_6.o.output).props(width=19.0))]).props(width=261.06)
                reroute_7 = g.Reroute(input=vector_math_2).props(width=19.0)
                reroute_8 = g.Reroute(input=sp_plane_plane_intersection.o.line_point).props(width=19.0)
                vector_math_3 = reroute_8.o.output.distance(reroute_7)
                vector_math_4 = (g.Position().o.position + reroute_8).props(hide=True)
                vector_math_5 = reroute_8.o.output - reroute_7
                sp_angle_between_vectors = SPAngleBetweenVectors(_named_links=[("Vector", vector_math_5), ("Vector", reroute_8.o.output - vector_math)])
            with g.Frame():
                for_each_1 = g.ForEachGeometryElementZone(geometry=reroute_2, selection=reroute_1)
                position = for_each_1.items.vector(vector_math_4, "Position")
                output_1 = for_each_1.items.float(vector_math_3, "Output")
                for_each_1.items.float(angle, "Angle")
                for_each_1.items.float(value_3, "Value")
                for_each_1.items.float(value, "Value.001")
                for_each_1.items.matrix(matrix, "Matrix")
                vector_001 = for_each_1.items.vector(vector_math_1, "Vector.001")
                vector_2 = for_each_1.items.vector(vector_math_5, "Vector")
                angle_001 = for_each_1.items.float(sp_angle_between_vectors, "Angle.001")
                output_2 = for_each_1.generated_items.geometry(name="Output")
                sp_torus_cp = SPTorusCP(Center=position.output, **{"Major Radius": output_1.output, "Minor Radius": radius, "Main Axis": vector_001.output, "Origin Axis": vector_2.output})
                store_named_attribute_2 = ((SPGridMesh(**{"Max U": angle_001.output, "Min V": -math.pi, "Max V": math.pi}) >> g.DeleteGeometry.only_faces(domain="FACE") >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
                sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(g.JoinGeometry((sp_torus_cp, store_named_attribute_2))), Menu="Torus").props(width=185.0)
                sp_set_patch_instance_type >> output_2.input
        viewer = g.Viewer()
        viewer.items.geometry(geometry.output, "Geometry")

        geometry.output >> geometry_001
        output_2.output >> contours

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (626.77, -214.67), "Frame.017", (("Y", "For Each Geometry Element Input.001", "Output"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (627.79, -82.05), "Frame.017", (("Y", "For Each Geometry Element Input.001", "Output"), )),
            "Combine XYZ.010": ("ShaderNodeCombineXYZ", (618.89, -502.76), "Frame.017", (("Y", "For Each Geometry Element Input.001", "Output.002"), )),
            "Combine XYZ.011": ("ShaderNodeCombineXYZ", (619.91, -370.15), "Frame.017", (("Y", "For Each Geometry Element Input.001", "Output.002"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (423.75, -417.34), "Frame.024", (("Geometry", "SP - Grid Mesh", "Mesh"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (409.26, -138.6), "Frame.017", (("Geometry", "Reroute.045", "Output"), ("Output", "Math.011", "Value"), ("Output.001", "Group Input", "Edge Index"), ("Output.002", "Math.017", "Value"), ("Output.003", "Group Input", "Edge Index#1"), ("Selection", "Reroute.019", "Output"), )),
            "For Each Geometry Element Input.003": ("GeometryNodeForeachGeometryElementInput", (30.06, -50.06), "Frame.024", (("Angle", "Group Input", "Angle"), ("Angle.001", "SP - Tube Compound.002", "Angle"), ("Geometry", "Reroute.045", "Output"), ("Matrix", "Group Input", "Matrix"), ("Output", "Vector Math.020", "Value"), ("Position", "Vector Math.021", "Vector"), ("Selection", "Reroute.019", "Output"), ("Value", "Group Input", "Value#3"), ("Value.001", "Group Input", "Value"), ("Vector", "Vector Math.023", "Vector"), ("Vector.001", "Vector Math.024", "Vector"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1987.62, -236.76), "Frame.017", (("Geometry", "Join Geometry.010", "Geometry"), )),
            "For Each Geometry Element Output.003": ("GeometryNodeForeachGeometryElementOutput", (1511.58, -192.78), "Frame.024", (("Output", "SP - Set Patch Intance Type.001", "Geometry"), )),
            "Frame.017": ("NodeFrame", (-501.67, 405.56), None, ()),
            "Frame.019": ("NodeFrame", (30.18, -50.29), "Frame.025", ()),
            "Frame.024": ("NodeFrame", (1421.09, -30.18), "Frame.025", ()),
            "Frame.025": ("NodeFrame", (-1258.56, -276.35), None, ()),
            "Geometry to Instance.003": ("GeometryNodeGeometryToInstance", (1151.09, -154.08), "Frame.017", (("Geometry", "Mesh Line.002", "Mesh"), )),
            "Geometry to Instance.005": ("GeometryNodeGeometryToInstance", (1085.79, -390.75), "Frame.017", (("Geometry", "Mesh Line.004", "Mesh"), )),
            "Geometry to Instance.006": ("GeometryNodeGeometryToInstance", (1117.95, -245.27), "Frame.024", (("Geometry", "Join Geometry.012", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (304.45, -150.92), "Frame.024", (("Center", "For Each Geometry Element Input.003", "Position"), ("Main Axis", "For Each Geometry Element Input.003", "Vector.001"), ("Major Radius", "For Each Geometry Element Input.003", "Output"), ("Minor Radius", "Group Input", "Radius"), ("Origin Axis", "For Each Geometry Element Input.003", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-1840.72, 17.97), None, ()),
            "Group Output": ("NodeGroupOutput", (1964.59, 0.0), None, (("Contours", "For Each Geometry Element Output.003", "Output"), ("Geometry.001", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Group.001": ("GeometryNodeGroup", (598.66, -240.55), "Frame.019", (("Normal", "Reroute.056", "Output"), ("Normal#1", "Reroute.065", "Output"), ("Point", "Vector Math.027", "Vector"), ("Point#1", "Vector Math.022", "Vector"), )),
            "Join Geometry.010": ("GeometryNodeJoinGeometry", (1821.88, -309.05), "Frame.017", (("Geometry", "Store Named Attribute.017", "Geometry"), ("Geometry", "Store Named Attribute.018", "Geometry"), )),
            "Join Geometry.012": ("GeometryNodeJoinGeometry", (955.84, -258.34), "Frame.024", (("Geometry", "Group", "Geometry"), ("Geometry", "Store Named Attribute.007", "Geometry"), )),
            "Math.011": ("ShaderNodeMath", (138.92, -237.71), "Frame.017", (("Value", "Reroute.040", "Output"), ("Value#1", "Reroute.042", "Output"), )),
            "Math.017": ("ShaderNodeMath", (135.92, -280.42), "Frame.017", (("Value", "Reroute.040", "Output"), ("Value#1", "Reroute.044", "Output"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (849.19, -35.93), "Frame.017", (("Offset", "Combine XYZ", "Vector"), ("Start Location", "Combine XYZ.002", "Vector"), )),
            "Mesh Line.004": ("GeometryNodeMeshLine", (841.31, -324.03), "Frame.017", (("Offset", "Combine XYZ.010", "Vector"), ("Start Location", "Combine XYZ.011", "Vector"), )),
            "Position.003": ("GeometryNodeInputPosition", (820.48, -30.38), "Frame.019", ()),
            "Reroute.019": ("NodeReroute", (190.89, -461.42), "Frame.017", (("Input", "Group Input", "Result"), )),
            "Reroute.040": ("NodeReroute", (63.13, -235.83), "Frame.017", (("Input", "Reroute.048", "Output"), )),
            "Reroute.042": ("NodeReroute", (40.36, -265.93), "Frame.017", (("Input", "Group Input", "Value#1"), )),
            "Reroute.044": ("NodeReroute", (35.21, -277.86), "Frame.017", (("Input", "Group Input", "Value#2"), )),
            "Reroute.045": ("NodeReroute", (198.27, -440.62), "Frame.017", (("Input", "Group Input", "Component"), )),
            "Reroute.046": ("NodeReroute", (60.12, -215.39), "Frame.019", (("Input", "Group Input", "Vector"), )),
            "Reroute.048": ("NodeReroute", (-1022.1, -183.25), None, (("Input", "Group Input", "Attribute"), )),
            "Reroute.056": ("NodeReroute", (514.51, -246.11), "Frame.019", (("Input", "Reroute.046", "Output"), )),
            "Reroute.062": ("NodeReroute", (292.65, -465.11), "Frame.019", (("Input", "Reroute.048", "Output"), )),
            "Reroute.063": ("NodeReroute", (35.21, -257.25), "Frame.019", (("Input", "Group Input", "Vector#1"), )),
            "Reroute.064": ("NodeReroute", (946.07, -396.0), "Frame.019", (("Input", "Vector Math.027", "Vector"), )),
            "Reroute.065": ("NodeReroute", (503.74, -287.84), "Frame.019", (("Input", "Reroute.063", "Output"), )),
            "Reroute.066": ("NodeReroute", (882.86, -291.07), "Frame.019", (("Input", "Group.001", "Line Point"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (257.19, -409.15), "Frame.024", (("Max U", "For Each Geometry Element Input.003", "Angle.001"), )),
            "SP - Set Patch Intance Type.001": ("GeometryNodeGroup", (1297.26, -212.89), "Frame.024", (("Geometry", "Geometry to Instance.006", "Instances"), )),
            "SP - Tube Compound.002": ("GeometryNodeGroup", (1179.97, -423.54), "Frame.019", (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (586.93, -417.34), "Frame.024", (("Geometry", "Delete Geometry.001", "Geometry"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (750.11, -417.34), "Frame.024", (("Geometry", "Store Named Attribute.003", "Geometry"), )),
            "Store Named Attribute.015": ("GeometryNodeStoreNamedAttribute", (1407.2, -114.66), "Frame.017", (("Geometry", "Geometry to Instance.003", "Instances"), ("Value", "For Each Geometry Element Input.001", "Output.001"), )),
            "Store Named Attribute.016": ("GeometryNodeStoreNamedAttribute", (1358.34, -411.63), "Frame.017", (("Geometry", "Geometry to Instance.005", "Instances"), ("Value", "For Each Geometry Element Input.001", "Output.003"), )),
            "Store Named Attribute.017": ("GeometryNodeStoreNamedAttribute", (1548.46, -411.63), "Frame.017", (("Geometry", "Store Named Attribute.016", "Geometry"), ("Value", "For Each Geometry Element Input.001", "Index"), )),
            "Store Named Attribute.018": ("GeometryNodeStoreNamedAttribute", (1600.4, -115.52), "Frame.017", (("Geometry", "Store Named Attribute.015", "Geometry"), ("Value", "For Each Geometry Element Input.001", "Index"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (1003.22, -223.06), "Frame.019", (("Vector", "Reroute.066", "Output"), ("Vector#1", "Reroute.064", "Output"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (1007.85, -74.48), "Frame.019", (("Vector", "Position.003", "Position"), ("Vector#1", "Reroute.066", "Output"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (353.42, -470.36), "Frame.019", (("Scale", "Reroute.062", "Output"), ("Vector", "Reroute.063", "Output"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (1002.92, -355.94), "Frame.019", (("Vector", "Reroute.066", "Output"), ("Vector#1", "Reroute.064", "Output"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (490.15, -57.87), "Frame.019", (("Vector", "Reroute.046", "Output"), ("Vector#1", "Reroute.063", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (1001.74, -490.25), "Frame.019", (("Vector", "Reroute.066", "Output"), ("Vector#1", "Vector Math.022", "Vector"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (352.79, -338.7), "Frame.019", (("Scale", "Reroute.062", "Output"), ("Vector", "Reroute.046", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1647.24, 243.53), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
        }