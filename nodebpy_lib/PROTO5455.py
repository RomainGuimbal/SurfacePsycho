from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOPrepareKnot import PROTOPrepareKnot


class PROTO5455(CustomGeometryGroup):
    _name = "PROTO 5455"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.proto", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        _proto_prepare_knot = PROTOPrepareKnot(**{"Control Geometry": geometry}, Count=6, Degree=3, **{"Knot Name": "", "Multiplicity Name": ""}).props(width=275.85)
        compare = g.Index() < 6
        math_1 = (g.IndexSwitch.integer(g.Index(), (3, 1, 1, 1, 1, 3, 0, 0, 0)).o.output / 10.0).props(width=133.02)
        (
            (g.StoreNamedAttribute.point.float(geometry, compare, "Knot", g.MapRange.float(g.Index(), from_max=5.0).o.result).props(width=201.32) >> g.StoreNamedAttribute.point.float(selection=compare, name="Multiplicity", value=math_1)).props(width=201.32)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-425.39, 184.17), None, (("A", "Index.002", "Index"), )),
            "Group Input": ("NodeGroupInput", (-1105.55, 67.95), None, ()),
            "Group Output": ("NodeGroupOutput", (483.42, -16.05), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (-1098.61, -142.39), None, (("Control Geometry", "Group Input", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-351.36, -243.51), None, ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (-159.33, -225.63), None, (("Index", "Index", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (-772.32, -124.21), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (-595.18, 141.9), None, ()),
            "Map Range": ("ShaderNodeMapRange", (-559.96, -90.67), None, (("Value", "Index.001", "Index"), )),
            "Math": ("ShaderNodeMath", (8.24, -191.3), None, (("Value", "Index Switch.001", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (161.06, -41.03), None, (("Geometry", "Store Named Attribute.003", "Geometry"), ("Selection", "Compare", "Result"), ("Value", "Math", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (-207.63, 44.06), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), ("Value", "Map Range", "Result"), )),
        }