from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.InstancesPassThrough import InstancesPassThrough
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPIsAlreadyMeshed import SPIsAlreadyMeshed


class SPPassTrough(CustomGeometryGroup):
    _name = "SP - Pass Trough"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_pass_trough", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom = tree.inputs.geometry("Geom")
        all = tree.inputs.geometry("All")
        material = tree.inputs.boolean("Material", True, structure_type="SINGLE", force_non_field=True)
        instances = tree.inputs.boolean("Instances", True, structure_type="SINGLE", force_non_field=True)
        meshed_sp_shapes = tree.inputs.boolean("Meshed SP shapes", True, structure_type="SINGLE", force_non_field=True)
        skip_condition = tree.inputs.boolean("Skip Condition", False, structure_type="SINGLE", force_non_field=True)
        geom_1 = tree.outputs.geometry("Geom")

        boolean_math = SPIsAlreadyMeshed(**{"Object Geometry": all}).props(width=215.63).o.value & meshed_sp_shapes
        material_pass_through = MaterialPassThrough(**{"Geom To paint": geom, "Painted Geom": all}, Enable=material).props(width=236.83)
        instances_pass_through = InstancesPassThrough(Geom=material_pass_through, All=all, Enable=instances).props(width=236.83)
        (
            boolean_math.switch.geometry(skip_condition.switch.geometry(instances_pass_through, all), all)
            >> geom_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (574.54, -203.67), None, (("Boolean", "Group.001", "Value"), ("Boolean#1", "Group Input", "Meshed SP shapes"), )),
            "Group Input": ("NodeGroupInput", (-188.9, -4.34), None, ()),
            "Group Output": ("NodeGroupOutput", (1100.1, 9.47), None, (("Geom", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (224.27, -201.12), None, (("Object Geometry", "Group Input", "All"), )),
            "Group.028": ("GeometryNodeGroup", (49.68, 213.37), None, (("Enable", "Group Input", "Material"), ("Geom To paint", "Group Input", "Geom"), ("Painted Geom", "Group Input", "All"), )),
            "Group.030": ("GeometryNodeGroup", (353.72, 148.11), None, (("All", "Group Input", "All"), ("Enable", "Group Input", "Instances"), ("Geom", "Group.028", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (889.72, -46.03), None, (("False", "Switch.001", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input", "All"), )),
            "Switch.001": ("GeometryNodeSwitch", (652.49, 38.18), None, (("False", "Group.030", "Output"), ("Switch", "Group Input", "Skip Condition"), ("True", "Group Input", "All"), )),
        }