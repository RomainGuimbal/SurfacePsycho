from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPatchAttributesNames(CustomGeometryGroup):
    _name = "SP - Patch Attributes Names"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_patch_attributes_names", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_points = tree.outputs.vector("Control Points")
        degree_u = tree.outputs.integer("Degree U")
        degree_v = tree.outputs.integer("Degree V")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")
        weight = tree.outputs.float("Weight")
        weight_exists = tree.outputs.boolean("Weight Exists")
        knot_u = tree.outputs.float("Knot U")
        knot_v = tree.outputs.float("Knot V")
        multiplicity_u = tree.outputs.integer("Multiplicity U")
        multiplicity_v = tree.outputs.integer("Multiplicity V")
        is_periodic = tree.outputs.boolean("Is Periodic")
        flipped_normals = tree.outputs.boolean("Flipped Normals")

        named_attribute = g.NamedAttribute.vector("CP_NURBS_surf").props(width=255.38)
        named_attribute_1 = g.NamedAttribute.integer("CP_count").props(width=214.05)
        named_attribute_1.o.attribute.point.at() >> u_count
        named_attribute_1.o.attribute.point.at(1) >> v_count
        named_attribute_2 = g.NamedAttribute.float("Weight").props(width=100.0)
        named_attribute_3 = g.NamedAttribute.integer("Degrees").props(width=214.05)
        named_attribute_3.o.attribute.point.at() >> degree_u
        named_attribute_3.o.attribute.point.at(1) >> degree_v
        named_attribute_4 = g.NamedAttribute.float("Knot U").props(width=214.05)
        named_attribute_5 = g.NamedAttribute.float("Knot V").props(width=214.05)
        named_attribute_6 = g.NamedAttribute.integer("Multiplicity U").props(width=214.05)
        named_attribute_7 = g.NamedAttribute.integer("Multiplicity V").props(width=214.05)
        named_attribute_8 = g.NamedAttribute.boolean("IsPeriodic").props(width=214.05)
        named_attribute_9 = g.NamedAttribute.boolean("IsFlipped").props(width=214.05)
        switch = named_attribute.o.exists.switch.vector(g.NamedAttribute.vector("CP_any_order_surf").props(width=255.38).o.attribute, named_attribute.o.attribute)
        (
            switch.transform(g.ObjectInfo(g.SelfObject().props(width=129.53)).o.transform.invert())
            >> control_points
        )

        named_attribute_2 >> weight
        named_attribute_2.o.exists >> weight_exists
        named_attribute_4 >> knot_u
        named_attribute_5 >> knot_v
        named_attribute_6 >> multiplicity_u
        named_attribute_7 >> multiplicity_v
        named_attribute_8 >> is_periodic
        named_attribute_9 >> flipped_normals

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (77.34, -717.52), None, (("Value", "Named Attribute.003", "Attribute"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (73.46, -870.03), None, (("Value", "Named Attribute.003", "Attribute"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (83.02, -383.55), None, (("Value", "Named Attribute.005", "Attribute"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (84.77, -514.92), None, (("Value", "Named Attribute.005", "Attribute"), )),
            "Group Output": ("NodeGroupOutput", (477.21, -256.18), None, (("Control Points", "Transform Point", "Vector"), ("Degree U", "Evaluate at Index.002", "Value"), ("Degree V", "Evaluate at Index.003", "Value"), ("Flipped Normals", "Named Attribute.011", "Attribute"), ("Is Periodic", "Named Attribute.010", "Attribute"), ("Knot U", "Named Attribute.006", "Attribute"), ("Knot V", "Named Attribute.007", "Attribute"), ("Multiplicity U", "Named Attribute.008", "Attribute"), ("Multiplicity V", "Named Attribute.009", "Attribute"), ("U Count", "Evaluate at Index", "Value"), ("V Count", "Evaluate at Index.001", "Value"), ("Weight", "Named Attribute.004", "Attribute"), ("Weight Exists", "Named Attribute.004", "Exists"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (57.43, -201.72), None, (("Matrix", "Object Info.002", "Transform"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-255.55, -52.52), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-253.77, 83.4), None, ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (-176.74, -842.84), None, ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (112.67, -1033.96), None, ()),
            "Named Attribute.005": ("GeometryNodeInputNamedAttribute", (-171.06, -508.88), None, ()),
            "Named Attribute.006": ("GeometryNodeInputNamedAttribute", (0.68, -1165.23), None, ()),
            "Named Attribute.007": ("GeometryNodeInputNamedAttribute", (3.85, -1300.55), None, ()),
            "Named Attribute.008": ("GeometryNodeInputNamedAttribute", (10.43, -1432.22), None, ()),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (13.6, -1567.54), None, ()),
            "Named Attribute.010": ("GeometryNodeInputNamedAttribute", (23.67, -1715.02), None, ()),
            "Named Attribute.011": ("GeometryNodeInputNamedAttribute", (26.11, -1861.07), None, ()),
            "Object Info.002": ("GeometryNodeObjectInfo", (-114.66, -193.83), None, (("Object", "Self Object.001", "Self Object"), )),
            "Self Object.001": ("GeometryNodeSelfObject", (-269.42, -326.96), None, ()),
            "Switch": ("GeometryNodeSwitch", (55.12, 82.48), None, (("False", "Named Attribute", "Attribute"), ("Switch", "Named Attribute.001", "Exists"), ("True", "Named Attribute.001", "Attribute"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (253.88, -150.04), None, (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Switch", "Output"), )),
        }