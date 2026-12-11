from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ProjectPositionOnPlaneTORENAME(CustomGeometryGroup):
    _name = "Project position on plane TO RENAME"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.project_position_on_plane", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object = tree.inputs.object("Object")
        axis = tree.inputs.integer("Axis", 0, min_value=0, max_value=2)
        vector = tree.outputs.vector("Vector", subtype="XYZ")

        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        vector_math = g.Position().o.position.project_point(object_info.o.transform.invert()) * g.IndexSwitch.vector(axis, ((0.0, 1.0, 1.0), (1.0, 0.0, 1.0), (1.0, 1.0, 0.0)))
        vector_math.transform(object_info.o.transform) >> vector

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-571.22, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (561.22, 0.0), None, (("Vector", "Transform Point", "Vector"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (-0.59, -61.91), None, (("Index", "Group Input", "Axis"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (-195.68, -73.3), None, (("Matrix", "Object Info", "Transform"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-371.22, 54.79), None, (("Object", "Group Input", "Object"), )),
            "Position.001": ("GeometryNodeInputPosition", (-194.61, -9.18), None, ()),
            "Project Point": ("FunctionNodeProjectPoint", (4.06, 62.44), None, (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Position.001", "Position"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (371.22, 73.3), None, (("Transform", "Object Info", "Transform"), ("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (182.4, 65.37), None, (("Vector", "Project Point", "Vector"), ("Vector#1", "Index Switch", "Output"), )),
        }