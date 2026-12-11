from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierExactNormals import SPBezierExactNormals
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough


class SPSetBezierPatchNormals(CustomGeometryGroup):
    _name = "SP - Set Bezier Patch Normals"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_set_bezier_patch_normals", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        control_grid = tree.inputs.geometry("Control Grid")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        uv_mesh = tree.inputs.geometry("UV Mesh")
        flip = tree.inputs.boolean("Flip", False, structure_type="SINGLE", force_non_field=True)
        exact = tree.inputs.boolean("Exact", False)
        output = tree.outputs.geometry("Output")

        sp_smooth_shading_pass_through = SPSmoothShadingPassThrough(New=g.FlipFaces(mesh=mesh, selection=flip), Reference=control_grid).props(width=264.1)
        sp_bezier_exact_normals = SPBezierExactNormals(**{"Control Grid": control_grid, "U Count": u_count, "V Count": v_count, "UV Mesh": uv_mesh, "Flip Normal": flip}).props(width=180.0, warning_propagation="NONE")
        with g.Frame():
            boolean_math = exact & g.SampleIndex.point.boolean(control_grid, g.NamedAttribute.float("Weight").o.exists)
            _warning = g.Warning.warning(boolean_math, "Weights are NOT supported on normals").props(width=310.84)
        reroute = g.Reroute(input=sp_smooth_shading_pass_through.o.new).props(width=19.0)
        (
            exact.switch.geometry(reroute, g.SetMeshNormal.free(reroute, sp_bezier_exact_normals).props(hide=True)).props(width=100.0, hide=True)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (467.78, -30.43), "Frame.004", (("Boolean", "Group Input", "Exact"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (-33.6, 63.09), None, (("Mesh", "Group Input", "Mesh"), ("Selection", "Group Input", "Flip"), )),
            "Frame.004": ("NodeFrame", (-202.76, -373.76), None, ()),
            "Group": ("GeometryNodeGroup", (178.41, 72.43), None, (("New", "Flip Faces", "Mesh"), ("Reference", "Group Input", "Control Grid"), )),
            "Group Input": ("NodeGroupInput", (-439.65, 25.18), None, ()),
            "Group Output": ("NodeGroupOutput", (906.31, 9.23), None, (("Output", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (172.25, -141.13), None, (("Control Grid", "Group Input", "Control Grid"), ("Flip Normal", "Group Input", "Flip"), ("U Count", "Group Input", "U Count"), ("UV Mesh", "Group Input", "UV Mesh"), ("V Count", "Group Input", "V Count"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.14, -118.08), "Frame.004", ()),
            "Reroute.012": ("NodeReroute", (501.72, -42.11), None, (("Input", "Group", "New"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (227.31, -37.07), "Frame.004", (("Geometry", "Group Input", "Control Grid"), ("Value", "Named Attribute", "Exists"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (531.03, -81.56), None, (("Custom Normal", "Group.002", "Normal"), ("Mesh", "Reroute.012", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (699.94, -37.7), None, (("False", "Reroute.012", "Output"), ("Switch", "Group Input", "Exact"), ("True", "Set Mesh Normal", "Mesh"), )),
            "Warning.001": ("GeometryNodeWarning", (652.68, -71.45), "Frame.004", (("Show", "Boolean Math", "Boolean"), )),
        }