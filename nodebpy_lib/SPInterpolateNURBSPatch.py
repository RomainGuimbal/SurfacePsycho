from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateNURBSPatchNonUniform import SPInterpolateNURBSPatchNonUniform
from nodebpy_lib.SPInterpolateNURBSPatchUniform import SPInterpolateNURBSPatchUniform
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPInterpolateNURBSPatch(CustomGeometryGroup):
    _name = "SP - Interpolate NURBS Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_interpolation_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        geometry = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=geom_info).props(width=19.0)
        sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": reroute}).props(width=244.41)
        with g.Frame("Do sqrt(n) speed gain"):
            _sp_interpolate_nurbs_patch_uniform = SPInterpolateNURBSPatchUniform(**{"Geom Info": reroute, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=329.96)
        separate_bundle = g.SeparateBundle(geom_info)
        separate_bundle.items.geometry("Grid")
        separate_bundle.items.integer("Degree U")
        separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        v_count = separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        integer_math = u_count.output - 1
        integer_math_1 = v_count.output - 1
        with g.Frame("Because inverted inside T-T"):
            grid = g.Grid(vertices_x=integer_math_1 + 1, vertices_y=integer_math + 1)
            flip_faces = (
                grid
                >> g.SetPosition(position=grid.o.uv_map)
                >> g.SetShadeSmooth.face()
                >> g.FlipFaces()
            )
        switch = g.Switch.geometry(True, SPGridMesh(**{"U Count": u_count.output, "V Count": v_count.output}).props(width=181.95), flip_faces)
        (
            SPInterpolateNURBSPatchNonUniform(**{"Geom Info": reroute, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Mesh": g.Reroute(input=switch.o.output).props(width=19.0), "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}, Pivot=False).props(width=320.48)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Flip Faces": ("GeometryNodeFlipFaces", (635.09, -289.04), "Frame", (("Mesh", "Set Shade Smooth.001", "Mesh"), )),
            "Frame": ("NodeFrame", (362.65, 514.51), None, ()),
            "Frame.001": ("NodeFrame", (1720.59, -19.55), None, ()),
            "Grid.001": ("GeometryNodeMeshGrid", (249.39, -56.12), "Frame", (("Vertices X", "Integer Math.002", "Value"), ("Vertices Y", "Integer Math.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-540.85, -185.84), None, ()),
            "Group Output": ("NodeGroupOutput", (2209.97, -48.91), None, (("Geometry", "Group.004", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.29, -35.77), "Frame.001", (("Geom Info", "Reroute.009", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), )),
            "Group.003": ("GeometryNodeGroup", (632.76, 81.27), None, (("U Count", "Separate Bundle", "U Count"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.004": ("GeometryNodeGroup", (1712.95, 298.42), None, (("Geom Info", "Reroute.009", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), ("UV Mesh", "Reroute", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1227.45, -226.7), None, (("Geom Info", "Reroute.009", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (183.62, 396.92), None, (("Value", "Separate Bundle", "U Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (187.61, 253.08), None, (("Value", "Separate Bundle", "V Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (48.1, -234.04), "Frame", (("Value", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.02, -71.29), "Frame", (("Value", "Integer Math", "Value"), )),
            "Reroute": ("NodeReroute", (1413.12, 118.18), None, (("Input", "Switch", "Output"), )),
            "Reroute.009": ("NodeReroute", (1027.28, -188.0), None, (("Input", "Group Input", "Geom Info"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-188.47, 68.89), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (453.27, -61.89), "Frame", (("Geometry", "Grid.001", "Mesh"), ("Position", "Grid.001", "UV Map"), )),
            "Set Shade Smooth.001": ("GeometryNodeSetShadeSmooth", (640.55, -138.91), "Frame", (("Mesh", "Set Position", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (1233.38, 164.94), None, (("False", "Group.003", "Mesh"), ("True", "Flip Faces", "Mesh"), )),
        }