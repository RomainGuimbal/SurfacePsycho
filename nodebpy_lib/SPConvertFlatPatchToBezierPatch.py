import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareFlatPatchCP import SPPrepareFlatPatchCP
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPOrientBackMatrix import SPOrientBackMatrix


class SPConvertFlatPatchToBezierPatch(CustomGeometryGroup):
    _name = "SP - Convert Flat Patch to Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_convert_flat_patch_to_bezier_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_degree = tree.inputs.integer("U Degree", 1, min_value=1, max_value=1000)
        v_degree = tree.inputs.integer("V Degree", 1, min_value=1, max_value=1000)
        orient = tree.inputs.boolean("Orient", False)
        uv_rotation = tree.inputs.float("UV Rotation", 0.0, min_value=-math.tau, max_value=math.tau, subtype="ANGLE")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_flatpatch_cp = SPPrepareFlatPatchCP(Geometry=geometry, Orient=orient).props(width=239.14)
        transform_geometry = g.TransformGeometry(geometry=sp_prepare_flatpatch_cp.o.cp_flat, rotation=g.CombineXYZ(z=uv_rotation).props(hide_inputs=["X", "Y"])).props(hide_inputs=["Mode", "Translation", "Scale", "Transform"])
        attribute_statistic = g.AttributeStatistic.point.vector(transform_geometry, attribute=g.Position())
        with g.Frame("Grid"):
            transform_geometry_1 = (SPGridMesh(**{"U Count": (u_degree + 1).props(hide=True), "V Count": (v_degree + 1).props(hide=True), "Min U": attribute_statistic.o.min.x, "Max U": attribute_statistic.o.max.x, "Min V": attribute_statistic.o.min.y, "Max V": attribute_statistic.o.max.y}) >> g.TransformGeometry(rotation=g.CombineXYZ(z=(0.0 - uv_rotation).props(hide=True)).props(hide_inputs=["X", "Y"]))).props(hide_inputs=["Mode", "Translation", "Scale", "Transform"])
            sp_orient_back_matrix = SPOrientBackMatrix(Input=transform_geometry_1, Orient=orient, Transform=sp_prepare_flatpatch_cp.o.transform).props(width=180.0)
        reroute = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
        with g.Frame("Trim"):
            store_named_attribute = g.StoreNamedAttribute.point.boolean(reroute, name="Trim Contour", value=True).props(width=129.93)
            combine_transform = g.CombineTransform((0.0, 0.0, 0.0) - attribute_statistic.o.min).props(hide_inputs=["Rotation", "Scale"])
            combine_transform_1 = g.CombineTransform(scale=(1.0, 1.0, 1.0) / attribute_statistic.o.range).props(hide_inputs=["Translation", "Rotation"])
            transform_geometry_2 = g.TransformGeometry(geometry=store_named_attribute, transform=g.MultiplyMatrices(matrix=combine_transform_1, matrix_001=combine_transform), mode="Matrix").props(width=140.0)
        (
            SPPassTrough(Geom=g.JoinGeometry((sp_orient_back_matrix, transform_geometry_2)), All=reroute).props(width=236.83)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (-43.16, -271.27), None, (("Attribute", "Position.001", "Position"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (314.29, -310.16), "Frame", (("Translation", "Vector Math", "Vector"), )),
            "Combine Transform.001": ("FunctionNodeCombineTransform", (316.5, -218.72), "Frame", (("Scale", "Vector Math.001", "Vector"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-587.94, -330.11), None, (("Z", "Group Input", "UV Rotation"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (487.88, -186.5), "Frame.001", (("Z", "Math.001", "Value"), )),
            "Frame": ("NodeFrame", (426.18, -220.73), None, ()),
            "Frame.001": ("NodeFrame", (441.53, 516.53), None, ()),
            "Group Input": ("NodeGroupInput", (-899.48, 37.32), None, ()),
            "Group Output": ("NodeGroupOutput", (2091.24, 75.55), None, (("Geometry", "Group.028", "Geom"), )),
            "Group.003": ("GeometryNodeGroup", (-621.1, -125.48), None, (("Geometry", "Group Input", "Geometry"), ("Orient", "Group Input", "Orient"), )),
            "Group.009": ("GeometryNodeGroup", (767.78, -212.72), "Frame.001", (("Input", "Transform Geometry.001", "Geometry"), ("Orient", "Group Input", "Orient"), ("Transform", "Group.003", "Transform"), )),
            "Group.028": ("GeometryNodeGroup", (1766.97, 99.85), None, (("All", "Reroute.001", "Output"), ("Geom", "Join Geometry", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (31.44, -39.95), "Frame.001", (("Value", "Group Input", "U Degree"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.24, -76.75), "Frame.001", (("Value", "Group Input", "V Degree"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1585.01, 74.22), None, (("Geometry", "Group.009", "Output"), ("Geometry", "Transform Geometry.002", "Geometry"), )),
            "Math.001": ("ShaderNodeMath", (494.52, -282.93), "Frame.001", (("Value#1", "Group Input", "UV Rotation"), )),
            "Multiply Matrices": ("FunctionNodeMatrixMultiply", (528.1, -241.67), "Frame", (("Matrix", "Combine Transform.001", "Transform"), ("Matrix#1", "Combine Transform", "Transform"), )),
            "Position.001": ("GeometryNodeInputPosition", (-218.53, -525.16), None, ()),
            "Reroute.001": ("NodeReroute", (743.21, -16.55), None, (("Input", "Transform Geometry", "Geometry"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (270.71, -41.86), "Frame.001", (("Max U", "Separate XYZ", "X"), ("Max V", "Separate XYZ", "Y"), ("Min U", "Separate XYZ.001", "X"), ("Min V", "Separate XYZ.001", "Y"), ("U Count", "Integer Math", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (31.22, -248.23), "Frame.001", (("Vector", "Attribute Statistic.001", "Max"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (33.87, -119.22), "Frame.001", (("Vector", "Attribute Statistic.001", "Min"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (538.98, -36.2), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Transform Geometry": ("GeometryNodeTransform", (-279.6, -209.29), None, (("Geometry", "Group.003", "CP Flat"), ("Rotation", "Combine XYZ", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (492.2, -89.5), "Frame.001", (("Geometry", "SP - Grid Mesh", "Mesh"), ("Rotation", "Combine XYZ.001", "Vector"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (712.16, -140.26), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), ("Transform", "Multiply Matrices", "Matrix"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.82, -346.37), "Frame", (("Vector#1", "Attribute Statistic.001", "Min"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (30.26, -141.16), "Frame", (("Vector#1", "Attribute Statistic.001", "Range"), )),
        }