from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSetNURBSAttributes(CustomGeometryGroup):
    _name = "SP - Set NURBS Attributes"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_set_nurbs_cp_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp_grid = tree.inputs.geometry("CP Grid")
        degree_u = tree.inputs.integer("Degree U", 0, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 0, structure_type="SINGLE", force_non_field=True)
        clamped_u = tree.inputs.boolean("Clamped U", False, structure_type="SINGLE", force_non_field=True)
        clamped_v = tree.inputs.boolean("Clamped V", False, structure_type="SINGLE", force_non_field=True)
        cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
        cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
        cp_grid_1 = tree.outputs.geometry("CP Grid")

        index = g.Index()
        compare = g.Index() < 2
        (
            (((cp_grid >> g.StoreNamedAttribute.point.integer(selection=compare, name="Degrees", value=g.IndexSwitch.integer(index, (degree_u, degree_v)))).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=compare, name="IsClamped", value=g.IndexSwitch.boolean(index, (clamped_u, clamped_v)))).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=compare, name="IsPeriodic", value=g.IndexSwitch.boolean(index, (cyclic_u, cyclic_v)))).props(width=140.0)
            >> cp_grid_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-370.88, 55.71), None, (("A", "Index.001", "Index"), )),
            "Group Input": ("NodeGroupInput", (-765.49, -176.07), None, ()),
            "Group Output": ("NodeGroupOutput", (571.96, -153.18), None, (("CP Grid", "Store Named Attribute.001", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-361.01, -195.01), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (-136.37, -247.5), None, (("0", "Group Input", "Degree U"), ("1", "Group Input", "Degree V"), ("Index", "Index", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (66.95, -386.53), None, (("0", "Group Input", "Clamped U"), ("1", "Group Input", "Clamped V"), ("Index", "Index", "Index"), )),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (263.02, -531.32), None, (("0", "Group Input", "Cyclic U"), ("1", "Group Input", "Cyclic V"), ("Index", "Index", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (-553.66, -27.11), None, ()),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (78.27, -57.04), None, (("Geometry", "Store Named Attribute.002", "Geometry"), ("Selection", "Compare", "Result"), ("Value", "Index Switch.001", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (291.04, -57.04), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Compare", "Result"), ("Value", "Index Switch.002", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (-134.5, -57.04), None, (("Geometry", "Group Input", "CP Grid"), ("Selection", "Compare", "Result"), ("Value", "Index Switch", "Output"), )),
        }