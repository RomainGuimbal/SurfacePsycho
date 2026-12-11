from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDEvaluateBezierPatchLoopOLDUV import OLDEvaluateBezierPatchLoopOLDUV
from nodebpy_lib.SPEvaluateBezierPatchFast import SPEvaluateBezierPatchFast
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class PROTOAnyOrderPatchMeshingOLDTRIMHhh(CustomGeometryGroup):
    _name = "PROTO Any Order Patch Meshing OLD TRIM hhh"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.proto_any_order_patch_meshing_old_trim_002", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 16, min_value=2)
        resolution_v = tree.inputs.integer("Resolution V", 16, min_value=2)
        control_polygon = tree.inputs.boolean("Control Polygon", False)
        flip_normals = tree.inputs.boolean("Flip Normals", False)
        material = tree.inputs.material("Material")
        use_trim = tree.inputs.boolean("Use Trim", True)
        trim_contour = tree.inputs.object("Trim Contour")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": geometry}).props(width=226.92)
        sp_evaluate_bezier_patch_fast = SPEvaluateBezierPatchFast(Input=geometry, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=224.88)
        with g.Frame("Meshing"):
            sp_grid_mesh = SPGridMesh(**{"U Count": (resolution_u + 1).props(hide=True), "V Count": (resolution_v + 1).props(hide=True)}).props(hide=True)
            object_info = g.ObjectInfo(trim_contour)
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), epsilon=0.000001, operation="NOT_EQUAL", data_type="VECTOR", mode="ELEMENT")
            boolean_math = use_trim & compare
            separate_components = g.SeparateComponents(object_info.o.geometry).props(width=140.0)
            old_evaluate_bezier_patch_loop_old_uv = OLDEvaluateBezierPatchLoopOLDUV(**{"Control Grid": geometry, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "UV Space Geometry": boolean_math.switch.geometry(sp_grid_mesh, separate_components.o.mesh)}).props(width=224.88)
            remove_named_attribute = ((g.RemoveNamedAttribute(geometry=old_evaluate_bezier_patch_loop_old_uv, name="CP_planar").props(width=170.0) >> g.RemoveNamedAttribute(name="planar_offset")).props(width=170.0) >> g.RemoveNamedAttribute(name="planar_orient")).props(width=170.0)
            _switch = boolean_math.switch.vector((0.0, 0.0, 0.0), g.SampleIndex.point.vector(separate_components.o.mesh, g.Position(), g.Index()))
            switch_1 = boolean_math.switch.geometry(old_evaluate_bezier_patch_loop_old_uv, remove_named_attribute)
        reroute = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
        reroute_1 = g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0)
        boolean_math_1 = g.Compare.integer.greater_than(g.Math.maximum(reroute, reroute_1), 13).o.result | g.Compare.integer.greater_than(g.Math.minimum(reroute, reroute_1), 6)
        switch_2 = (boolean_math_1 | boolean_math).switch.geometry(sp_evaluate_bezier_patch_fast, switch_1)
        with g.Frame("Normals"):
            set_shade_smooth = (
                g.Reroute(input=switch_2).props(width=19.0)
                >> g.FlipFaces(selection=flip_normals)
                >> g.SetShadeSmooth.face(shade_smooth=g.SampleIndex.point.boolean(geometry, g.IsFaceSmooth()))
            )
        with g.Frame("Store attribute (global values)"):
            index = g.Index()
            index_1 = g.Index()
            named_attribute = g.NamedAttribute.vector("CP_untrimmed").props(width=149.02)
            reroute_2 = g.Reroute(input=geometry).props(width=19.0)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            sample_index = (
                g.Reroute(input=reroute_3.o.output).props(width=19.0)
                >> g.SampleIndex.point.boolean(value=named_attribute.o.exists)
            )
            object_info_1 = g.ObjectInfo(g.SelfObject().props(hide=True))
            switch_3 = g.Compare.integer.equal(index, 1).o.result.switch.integer(true=sp_retrieve_grid_size.o.v_count)
            switch_4 = g.Compare.integer.equal(index, 0).o.result.switch.integer(true=sp_retrieve_grid_size.o.u_count)
            vector_math = (g.Position().o.position * object_info_1.o.scale).rotate(object_info_1.o.rotation) + object_info_1.o.location
            store_named_attribute = (set_shade_smooth >> g.StoreNamedAttribute.point.vector(name="CP_any_order_surf", value=g.SampleIndex.point.vector(reroute_2, vector_math, index_1))).props(width=214.06)
            store_named_attribute_1 = g.StoreNamedAttribute.point.vector(store_named_attribute, name="CP_untrimmed", value=g.SampleIndex.point.vector(reroute_3, named_attribute.o.attribute, index_1)).props(width=214.06)
            store_named_attribute_2 = (sample_index.o.value.switch.geometry(store_named_attribute, store_named_attribute_1).props(mute=True) >> g.StoreNamedAttribute.point.integer(name="CP_count", value=g.Math(value=switch_4, value_001=switch_3).props(hide=True))).props(width=214.06)
        with g.Frame("View Control polygon"):
            store_named_attribute_3 = (control_polygon.switch.geometry(true=g.DeleteGeometry.only_faces(geometry, domain="FACE")) >> g.StoreNamedAttribute.point.boolean(name="Control Poly", value=True)).props(width=140.0)
            join_geometry = g.JoinGeometry((store_named_attribute_2, store_named_attribute_3))
        join_geometry >> g.SetMaterial(material=material) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1692.47, 70.49), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1001.0, -136.52), "Frame.005", (("Boolean", "Group Input.001", "Use Trim"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1691.0, -62.17), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (1435.92, -601.21), "Frame.004", (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (1437.04, -451.17), "Frame.004", (("A", "Index", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (1480.66, 154.18), None, (("A", "Math.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (1479.79, 0.94), None, (("A", "Math.002", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (555.03, -318.78), "Frame.005", (("A", "Object Info", "Scale"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (217.91, -64.73), "Frame.007", (("Geometry", "Group Input.003", "Geometry"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (235.57, -259.44), "Frame.006", (("Mesh", "Reroute.003", "Output"), ("Selection", "Group Input.002", "Flip Normals"), )),
            "Frame.004": ("NodeFrame", (2046.71, -658.55), None, ()),
            "Frame.005": ("NodeFrame", (-479.12, -674.44), None, ()),
            "Frame.006": ("NodeFrame", (2360.65, -196.91), None, ()),
            "Frame.007": ("NodeFrame", (3209.29, -315.49), None, ()),
            "Group Input.007": ("NodeGroupInput", (565.98, -183.93), "Frame.004", ()),
            "Group Output": ("NodeGroupOutput", (4522.91, -560.01), None, (("Geometry", "Set Material", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (364.95, -369.07), None, (("Mesh Grid", "Group Input.001", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1013.89, -323.95), "Frame.005", (("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Group.007": ("GeometryNodeGroup", (1631.32, -305.36), None, (("Input", "Group Input.001", "Geometry"), ("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Group.009": ("GeometryNodeGroup", (1579.74, -35.84), "Frame.005", (("Control Grid", "Group Input.001", "Geometry"), ("U Count", "Group.001", "U Count"), ("UV Space Geometry", "Switch.005", "Output"), ("V Count", "Group.001", "V Count"), )),
            "Index": ("GeometryNodeInputIndex", (1247.5, -597.56), "Frame.004", ()),
            "Index.001": ("GeometryNodeInputIndex", (931.48, -699.73), "Frame.005", ()),
            "Index.002": ("GeometryNodeInputIndex", (557.33, -438.09), "Frame.004", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (839.0, -276.46), "Frame.005", (("Value", "Group Input.001", "Resolution U"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (829.73, -316.19), "Frame.005", (("Value", "Group Input.001", "Resolution V"), )),
            "Is Shade Smooth": ("GeometryNodeInputShadeSmooth", (30.22, -74.96), "Frame.006", ()),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (794.6, -83.01), "Frame.007", (("Geometry", "Store Named Attribute", "Geometry"), ("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Math": ("ShaderNodeMath", (1760.61, -582.64), "Frame.004", (("Value", "Switch.003", "Output"), ("Value#1", "Switch.002", "Output"), )),
            "Math.001": ("ShaderNodeMath", (1308.59, 177.63), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.002": ("ShaderNodeMath", (1311.17, 16.31), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (551.14, -570.84), "Frame.004", ()),
            "Object Info": ("GeometryNodeObjectInfo", (327.03, -373.92), "Frame.005", (("Object", "Group Input.001", "Trim Contour"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (32.57, -407.74), "Frame.004", (("Object", "Self Object.001", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (925.25, -641.34), "Frame.005", ()),
            "Position.001": ("GeometryNodeInputPosition", (31.46, -329.07), "Frame.004", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (1846.82, -198.65), "Frame.005", (("Geometry", "Group.009", "Geometry"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (1846.82, -297.2), "Frame.005", (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Remove Named Attribute.002": ("GeometryNodeRemoveAttribute", (1846.82, -395.74), "Frame.005", (("Geometry", "Remove Named Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (723.84, -471.17), "Frame.004", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (733.85, -242.58), "Frame.004", (("Input", "Group Input.007", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (729.79, -578.68), "Frame.004", (("Input", "Reroute", "Output"), )),
            "Reroute.003": ("NodeReroute", (40.28, -311.35), "Frame.006", (("Input", "Switch.004", "Output"), )),
            "Reroute.004": ("NodeReroute", (1022.84, -174.05), None, (("Input", "Group.001", "U Count"), )),
            "Reroute.005": ("NodeReroute", (1028.67, -192.18), None, (("Input", "Group.001", "V Count"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (396.67, -276.34), "Frame.004", (("Rotation", "Object Info.001", "Rotation"), ("Vector", "Vector Math", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (235.35, -36.23), "Frame.006", (("Geometry", "Group Input.002", "Geometry"), ("Value", "Is Shade Smooth", "Smooth"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1116.28, -513.76), "Frame.005", (("Geometry", "Separate Components", "Mesh"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (769.27, -170.83), "Frame.004", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.002", "Index"), ("Value", "Vector Math.004", "Vector"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (771.05, -386.36), "Frame.004", (("Geometry", "Reroute", "Output"), ("Index", "Index.002", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (771.05, -593.03), "Frame.004", (("Geometry", "Reroute.002", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Self Object.001": ("GeometryNodeSelfObject", (30.28, -606.67), "Frame.004", ()),
            "Separate Components": ("GeometryNodeSeparateComponents", (930.08, -470.7), "Frame.005", (("Geometry", "Object Info", "Geometry"), )),
            "Set Material": ("GeometryNodeSetMaterial", (4197.69, -492.13), None, (("Geometry", "Join Geometry.002", "Geometry"), ("Material", "Group Input.008", "Material"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (416.1, -246.05), "Frame.006", (("Mesh", "Flip Faces", "Mesh"), ("Shade Smooth", "Sample Index", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (600.55, -36.04), "Frame.007", (("Geometry", "Switch", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (943.48, -36.21), "Frame.004", (("Geometry", "Set Shade Smooth", "Mesh"), ("Value", "Sample Index.004", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (940.1, -253.82), "Frame.004", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Sample Index.005", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (1689.51, -193.34), "Frame.004", (("Geometry", "Switch.001", "Output"), ("Value", "Math", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (416.41, -55.58), "Frame.007", (("Switch", "Group Input.003", "Control Polygon"), ("True", "Delete Geometry", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1370.05, -213.19), "Frame.004", (("False", "Store Named Attribute.002", "Geometry"), ("Switch", "Sample Index.007", "Value"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (1593.32, -609.1), "Frame.004", (("Switch", "Compare", "Result"), ("True", "Group.001", "V Count"), )),
            "Switch.003": ("GeometryNodeSwitch", (1602.89, -451.38), "Frame.004", (("Switch", "Compare.001", "Result"), ("True", "Group.001", "U Count"), )),
            "Switch.004": ("GeometryNodeSwitch", (1982.5, -359.09), None, (("False", "Group.007", "Geometry"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Switch.007", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (1337.51, -239.34), "Frame.005", (("False", "Group.002", "Mesh"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Separate Components", "Mesh"), )),
            "Switch.006": ("GeometryNodeSwitch", (1343.26, -392.03), "Frame.005", (("Switch", "Boolean Math.001", "Boolean"), ("True", "Sample Index.001", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (2048.91, -79.66), "Frame.005", (("False", "Group.009", "Geometry"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Remove Named Attribute.002", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (209.49, -281.87), "Frame.004", (("Vector", "Position.001", "Position"), ("Vector#1", "Object Info.001", "Scale"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (566.37, -279.05), "Frame.004", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Object Info.001", "Location"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (29.99, -80.29),
                "parent": "Frame.005",
                "links": [
                    ("Geometry", "Group.001", "Mesh Grid"),
                    ("Geometry", "Group.007", "Input"),
                    ("Geometry", "Group.009", "Control Grid"),
                    ("Resolution U", "Integer Math", "Value"),
                    ("Resolution V", "Integer Math.001", "Value"),
                    ("Trim Contour", "Object Info", "Object"),
                    ("Use Trim", "Boolean Math.001", "Boolean"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (31.7, -160.82),
                "parent": "Frame.006",
                "links": [
                    ("Flip Normals", "Flip Faces", "Selection"),
                    ("Geometry", "Sample Index", "Geometry"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (30.17, -78.6),
                "parent": "Frame.007",
                "links": [
                    ("Control Polygon", "Switch", "Switch"),
                    ("Geometry", "Delete Geometry", "Geometry"),
                ],
            },
            {
                "name": "Group Input.008",
                "location": (4008.22, -571.98),
                "parent": None,
                "links": [
                    ("Material", "Set Material", "Material"),
                ],
            },
        ]