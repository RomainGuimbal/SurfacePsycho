from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ThinRodMomentOfInertia import ThinRodMomentOfInertia


class SetMass(CustomGeometryGroup):
    _name = "Set Mass"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        mass = tree.inputs.float("Mass", 1.0, min_value=0.0, structure_type="FIELD", subtype="MASS")
        with tree.inputs.panel("Moment of Inertia", default_closed=True):
            moment_of_inertia = tree.inputs.boolean("Moment of Inertia", False, structure_type="SINGLE", is_panel_toggle=True, force_non_field=True)
            moment_of_inertia_mode = tree.inputs.menu("Moment of Inertia Mode", "Custom", optional_label=True)
            moment_of_inertia_1 = tree.inputs.vector("Moment of Inertia", (1.0, 1.0, 1.0), optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Simple Rod Model for Moments of Inertia"):
            _named_attribute = g.NamedAttribute.float("mass")
        menu_switch = g.MenuSwitch.vector(moment_of_inertia_mode, {"Custom": moment_of_inertia_1, "Thin Rod": ThinRodMomentOfInertia(Mass=g.NamedAttribute.float("mass").o.attribute)})
        store_named_attribute = g.StoreNamedAttribute.point.float(geometry, name="mass", value=mass).props(width=140.0)
        store_named_attribute_1 = g.StoreNamedAttribute.point.vector(store_named_attribute, name="moment_of_inertia", value=menu_switch.o.output).props(width=140.0)
        (
            moment_of_inertia.switch.geometry(store_named_attribute, store_named_attribute_1)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-470.12, -283.73), None, ()),
            "Group": ("GeometryNodeGroup", (840.0, -200.0), None, (("Mass", "Named Attribute.001", "Attribute"), )),
            "Group Input": ("NodeGroupInput", (820.0, 60.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1560.0, 140.0), None, (("Geometry", "Switch", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1020.0, -80.0), None, (("Custom", "Group Input.001", "Moment of Inertia#1"), ("Menu", "Group Input.001", "Moment of Inertia Mode"), ("Thin Rod", "Group", "Moment of Inertia"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.12, -36.27), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (660.0, -220.0), None, ()),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1020.0, 120.0), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Group Input", "Mass"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (1200.0, 20.0), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Value", "Menu Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1380.0, 140.0), None, (("False", "Store Named Attribute.001", "Geometry"), ("Switch", "Group Input.002", "Moment of Inertia"), ("True", "Store Named Attribute.003", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (820.0, -100.0),
                "parent": None,
                "links": [
                    ("Moment of Inertia", "Menu Switch", "Custom"),
                    ("Moment of Inertia Mode", "Menu Switch", "Menu"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (1380.0, 200.0),
                "parent": None,
                "links": [
                    ("Moment of Inertia", "Switch", "Switch"),
                ],
            },
        ]