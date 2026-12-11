from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPLocalToGlobalDirection(CustomGeometryGroup):
    _name = "SP - Local to Global Direction"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_local_to_global_direction", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        vector_1 = tree.outputs.vector("Vector")

        transform = g.ObjectInfo(g.SelfObject()).o.transform
        (
            vector.transform(g.CombineTransform(rotation=transform.rotation, scale=transform.scale))
            >> vector_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Transform": ("FunctionNodeCombineTransform", (208.97, -9.71), None, (("Rotation", "Separate Transform", "Rotation"), ("Scale", "Separate Transform", "Scale"), )),
            "Group Input": ("NodeGroupInput", (-214.79, 132.18), None, ()),
            "Group Output": ("NodeGroupOutput", (616.55, 126.65), None, (("Vector", "Transform Point", "Vector"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-204.75, -23.42), None, (("Object", "Self Object", "Self Object"), )),
            "Self Object": ("GeometryNodeSelfObject", (-362.58, -142.2), None, ()),
            "Separate Transform": ("FunctionNodeSeparateTransform", (30.3, -33.68), None, (("Transform", "Object Info", "Transform"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (434.4, 128.53), None, (("Transform", "Combine Transform", "Transform"), ("Vector", "Group Input", "Vector"), )),
        }