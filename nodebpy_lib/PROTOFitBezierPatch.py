import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitBezierPatchIntern import SPFitBezierPatchIntern


class PROTOFitBezierPatch(CustomGeometryGroup):
    _name = "PROTO Fit Bezier Patch"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_fit_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        cp_count_u = tree.inputs.integer("CP Count U", 4, min_value=2, max_value=200)
        cp_count_v = tree.inputs.integer("CP Count V", 4, min_value=2, max_value=200)
        uv_rotation = tree.inputs.float("UV Rotation", 0.0, min_value=-math.tau, max_value=math.tau, subtype="ANGLE")
        geometry_1 = tree.outputs.geometry("Geometry")
        trim_contour = tree.outputs.geometry("Trim Contour")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Parametrization"):
            rotate_vector = g.UVUnwrap(margin=0.0, fill_holes=False).o.uv.rotate(g.CombineXYZ(z=uv_rotation))
            attribute_statistic = g.AttributeStatistic.point.vector(separate_geometry.o.inverted, attribute=rotate_vector)
            map_range = rotate_vector.map_range(attribute_statistic.o.min, attribute_statistic.o.max, clamp=False)
            sample_index = g.SampleIndex.point.vector(separate_geometry.o.inverted, map_range, g.Index())
        sp_fit_bezier_patch_intern = SPFitBezierPatchIntern(Geometry=separate_geometry.o.inverted, **{"U Parameter": sample_index.o.value.x, "V Parameter": sample_index.o.value.y}, _named_links=[("Input", cp_count_u), ("Input", cp_count_v)]).props(width=254.36)
        store_named_attribute = ((g.SetPosition(geometry=separate_geometry.o.inverted, position=sample_index) >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1)) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
        join_geometry = g.JoinGeometry((sp_fit_bezier_patch_intern, store_named_attribute))

        join_geometry >> geometry_1
        store_named_attribute >> trim_contour

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (433.5, -55.87), "Frame", (("Attribute", "Rotate Vector", "Vector"), ("Geometry", "Separate Geometry.001", "Inverted"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (33.03, -266.87), "Frame", (("Z", "Group Input", "UV Rotation"), )),
            "Compare": ("FunctionNodeCompare", (2675.17, 580.53), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (2465.47, 508.98), None, ()),
            "Frame": ("NodeFrame", (1200.18, 494.92), None, ()),
            "Group Input": ("NodeGroupInput", (986.93, -90.66), None, ()),
            "Group Output": ("NodeGroupOutput", (3921.3, -0.88), None, (("Geometry", "Join Geometry", "Geometry"), ("Trim Contour", "Store Named Attribute.001", "Geometry"), )),
            "Group.029": ("GeometryNodeGroup", (2457.84, 15.12), None, (("Geometry", "Separate Geometry.001", "Inverted"), ("Input", "Group Input", "CP Count U"), ("Input#1", "Group Input", "CP Count V"), ("U Parameter", "Separate XYZ", "X"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Index": ("GeometryNodeInputIndex", (801.23, -387.04), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3663.22, 24.42), None, (("Geometry", "Group.029", "Geometry"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Map Range": ("ShaderNodeMapRange", (626.74, -59.47), "Frame", (("From Max#1", "Attribute Statistic", "Max"), ("From Min#1", "Attribute Statistic", "Min"), ("Vector", "Rotate Vector", "Vector"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (987.86, -237.43), None, ()),
            "Rotate Vector": ("FunctionNodeRotateVector", (249.44, -139.2), "Frame", (("Rotation", "Combine XYZ", "Vector"), ("Vector", "UV Unwrap", "UV"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (818.41, -174.27), "Frame", (("Geometry", "Separate Geometry.001", "Inverted"), ("Index", "Index", "Index"), ("Value", "Map Range", "Vector"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (2892.11, 488.31), None, (("Geometry", "Set Position", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1257.58, 8.17), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (975.71, -198.25), "Frame", (("Vector", "Sample Index", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (2460.04, 416.22), None, (("Geometry", "Separate Geometry.001", "Inverted"), ("Position", "Sample Index", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3067.46, 483.3), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3226.4, 488.66), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "UV Unwrap": ("GeometryNodeUVUnwrap", (29.93, -74.19), "Frame", ()),
        }