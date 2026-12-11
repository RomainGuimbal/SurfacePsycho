import bpy
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurvatureColoring import SPCurvatureColoring


class SPCurvatureColorAttributes(CustomGeometryGroup):
    _name = "SP - Curvature Color Attributes"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_curvature_color_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        bundle = tree.inputs.bundle("Bundle")
        data = tree.inputs.menu("Data", "Principal Direction", optional_label=True, structure_type="SINGLE", force_non_field=True)
        color_scale = tree.inputs.menu("Color Scale", "Heat Map", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")
        output = tree.outputs.color("Output", (0.8, 0.8, 0.8, 1.0))

        sp_curvature_coloring = SPCurvatureColoring(Bundle=bundle, Data=data, **{"Color Scale": color_scale}, Scale=scale).props(width=215.38)
        separate_bundle = g.SeparateBundle(bundle)
        separate_bundle.items.vector("Normal")
        max_principal_direction = separate_bundle.items.vector("Max Principal Direction")
        separate_bundle.items.vector("Min Principal Direction")
        separate_bundle.items.float("Max Curvature")
        separate_bundle.items.float("Min Curvature")
        first_derivative_u = separate_bundle.items.vector("First Derivative U")
        first_derivative_v = separate_bundle.items.vector("First Derivative V")
        separate_bundle.items.float("Mean Curvature")
        separate_bundle.items.float("Gaussian Curvature")
        (
            ((((((((g.StoreNamedAttribute.point.color(geometry, name="SP_curvature_color", value=sp_curvature_coloring.o.cpu_color).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="SP_curvature_value", value=sp_curvature_coloring.o[1])).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="SP_curvature_color_scale", value=sp_curvature_coloring.o[2])).props(width=140.0) >> g.StoreNamedAttribute.point.vector(name="SP_curvature_max_dir", value=max_principal_direction.output)).props(width=140.0) >> g.StoreNamedAttribute.point.vector(name="SP_curvature_du", value=first_derivative_u.output)).props(width=140.0) >> g.StoreNamedAttribute.point.vector(name="SP_curvature_dv", value=first_derivative_v.output)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="SP_curvature_max", value=sp_curvature_coloring.o.min_curvature)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="SP_curvature_min", value=sp_curvature_coloring.o.max_curvature)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="SP_curvature_is_principal", value=g.SampleIndex.point.float(geometry, sp_curvature_coloring.o.principal).props(hide=True))).props(width=181.44)
            >> g.SetMaterial(material=bpy.data.materials.get("SP_Curvature"))
            >> geometry_1
        )

        sp_curvature_coloring >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-588.71, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1962.23, -334.14), None, (("Geometry", "Set Material.002", "Geometry"), ("Output", "Group.021", "CPU Color"), )),
            "Group.021": ("GeometryNodeGroup", (-216.66, -151.34), None, (("Bundle", "Group Input", "Bundle"), ("Color Scale", "Group Input", "Color Scale"), ("Data", "Group Input", "Data"), ("Scale", "Group Input", "Scale"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1235.88, -211.35), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Group.021", "Principal"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-170.91, 179.24), None, (("Bundle", "Group Input", "Bundle"), )),
            "Set Material.002": ("GeometryNodeSetMaterial", (1686.32, -213.66), None, (("Geometry", "Store Named Attribute.011", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (28.19, 371.06), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Group.021", "CPU Color"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (190.49, 321.72), None, (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Group.021", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (378.36, 277.4), None, (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Group.021", "Output#1"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (562.71, 198.37), None, (("Geometry", "Store Named Attribute.005", "Geometry"), ("Value", "Separate Bundle", "Max Principal Direction"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (715.31, 156.53), None, (("Geometry", "Store Named Attribute.006", "Geometry"), ("Value", "Separate Bundle", "First Derivative U"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (895.78, 106.95), None, (("Geometry", "Store Named Attribute.007", "Geometry"), ("Value", "Separate Bundle", "First Derivative V"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (1067.29, 47.19), None, (("Geometry", "Store Named Attribute.008", "Geometry"), ("Value", "Group.021", "Min Curvature"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (1245.63, 1.91), None, (("Geometry", "Store Named Attribute.009", "Geometry"), ("Value", "Group.021", "Max Curvature"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (1428.64, -101.86), None, (("Geometry", "Store Named Attribute.010", "Geometry"), ("Value", "Sample Index", "Value"), )),
        }