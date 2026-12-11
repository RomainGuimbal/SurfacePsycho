from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPMeshContour import SPMeshContour
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPSelectPatchRange(CustomGeometryGroup):
    _name = "SP - Select Patch Range"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_select_patch_range", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        direction = tree.inputs.menu("Direction", "U", expanded=True, optional_label=True)
        min_row = tree.inputs.integer("Min row", 0, min_value=0, max_value=30)
        max_row = tree.inputs.integer("Max Row", 1, min_value=0, max_value=30)
        viewer = tree.inputs.boolean("Viewer", False)
        geometry_1 = tree.outputs.geometry("Geometry")
        output = tree.outputs.boolean("Output", default_attribute="Rows")

        compare = min_row > max_row
        reroute = g.Reroute(input=geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").o.attribute).o.inverted}).props(width=226.92)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_retrieve_grid_size.o.u_count}).props(width=136.88)
        reroute_2 = g.Reroute(input=compare.switch.integer(min_row, max_row)).props(width=19.0)
        reroute_3 = g.Reroute(input=compare.switch.integer(max_row, min_row)).props(width=19.0)
        boolean_math = (sp_grid_coordinates.o.index_v >= reroute_2) & (sp_grid_coordinates.o.index_v <= reroute_3)
        boolean_math_1 = (sp_grid_coordinates.o.index_u >= reroute_2) & (sp_grid_coordinates.o.index_u <= reroute_3)
        menu_switch = g.MenuSwitch.boolean(direction, {"U": boolean_math_1, "V": boolean_math})
        with g.Frame("viewer"):
            reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
            attribute_statistic = g.AttributeStatistic.point.vector(reroute_4, attribute=g.Position()).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Max", "Standard Deviation", "Variance"])
            set_position = g.SetPosition(geometry=reroute_4, offset=g.Normal(True).o.normal * (attribute_statistic.o.range.length() / 50.0))
            separate_geometry = g.SeparateGeometry.edge(set_position, g.EvaluateOnDomain.point.float(menu_switch.o.output).o.value.face.evaluate())
            capture = g.CaptureAttribute.point(geometry=separate_geometry.o.selection)
            result = capture.items.boolean(g.Compare.integer.equal(g.VertexNeighbors().o.face_count, 1), "Result")
            store_named_attribute = (capture.o.geometry >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.EdgeNeighbors(), 1)) >> g.StoreNamedAttribute.point.float(selection=result.output, name="Endpoints", value=1.0)).props(width=140.0)
            mesh_to_curve = (
                SPMeshContour(**{"Contour Control Points": store_named_attribute}, Resolution=10, **{"Auto Close": True}).props(width=193.47)
                >> g.MeshToCurve()
            )
        (
            (g.IsViewport().o.is_viewport & viewer).switch.geometry(reroute_1, g.JoinGeometry((reroute_1, mesh_to_curve)).props(hide=True))
            >> geometry_1
        )

        menu_switch >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (212.63, -216.28), "Frame", (("Attribute", "Position", "Position"), ("Geometry", "Reroute.004", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (773.53, -131.03), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (756.5, 293.6), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (3586.39, 145.43), None, (("Boolean", "Is Viewport", "Is Viewport"), ("Boolean#1", "Group Input", "Viewer"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1395.35, -88.65), "Frame", (("Geometry", "Separate Geometry.002", "Selection"), ("Result", "Compare.006", "Result"), )),
            "Compare": ("FunctionNodeCompare", (591.89, -85.21), None, (("A", "Group", "Index V"), ("B", "Reroute.001", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (586.16, -250.68), None, (("A", "Group", "Index V"), ("B", "Reroute", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (574.85, 339.43), None, (("A", "Group", "Index U"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (569.12, 173.95), None, (("A", "Group", "Index U"), ("B", "Reroute", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (-281.07, 230.01), None, (("A", "Group Input", "Min row"), ("B", "Group Input", "Max Row"), )),
            "Compare.005": ("FunctionNodeCompare", (1190.81, -227.48), "Frame", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.006": ("FunctionNodeCompare", (1132.13, -420.6), "Frame", (("A", "Vertex Neighbors", "Face Count"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1002.3, -313.96), "Frame", ()),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (831.04, -241.96), "Frame", (("Value", "Menu Switch", "Output"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (1002.73, -162.37), "Frame", (("Value", "Evaluate on Domain.001", "Value"), )),
            "Frame": ("NodeFrame", (1218.71, -185.26), None, ()),
            "Group": ("GeometryNodeGroup", (236.65, -126.09), None, (("U Count", "Group.001", "U Count"), )),
            "Group Input": ("NodeGroupInput", (-505.96, 30.13), None, ()),
            "Group Output": ("NodeGroupOutput", (4048.11, -89.05), None, (("Geometry", "Switch.002", "Output"), ("Output", "Menu Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-67.3, -276.95), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group.003": ("GeometryNodeGroup", (1955.22, -80.32), "Frame", (("Contour Control Points", "Store Named Attribute", "Geometry"), )),
            "Is Viewport": ("GeometryNodeIsViewport", (3345.17, 89.84), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3555.51, -80.6), None, (("Geometry", "Mesh to Curve", "Curve"), ("Geometry", "Reroute.003", "Output"), )),
            "Math": ("ShaderNodeMath", (545.79, -218.15), "Frame", (("Value", "Vector Math.001", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1018.36, -28.47), None, (("Menu", "Group Input", "Direction"), ("U", "Boolean Math.001", "Boolean"), ("V", "Boolean Math", "Boolean"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (2167.11, -72.4), "Frame", (("Mesh", "Group.003", "Meshed 2D Contour"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-480.12, -261.77), None, ()),
            "Normal": ("GeometryNodeInputNormal", (515.37, -112.58), "Frame", ()),
            "Position": ("GeometryNodeInputPosition", (30.26, -298.97), "Frame", ()),
            "Reroute": ("NodeReroute", (223.23, 121.4), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (259.04, 286.05), None, (("Input", "Switch", "Output"), )),
            "Reroute.002": ("NodeReroute", (1223.16, 5.92), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (3402.14, -41.81), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (126.88, -55.06), "Frame", (("Input", "Reroute.002", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-289.84, -250.96), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1593.75, -150.98), "Frame", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Compare.005", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (1196.29, -39.57), "Frame", (("Geometry", "Set Position", "Geometry"), ("Selection", "Evaluate on Domain.002", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (883.19, -36.13), "Frame", (("Geometry", "Reroute.004", "Output"), ("Offset", "Vector Math", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1778.51, -123.4), "Frame", (("Geometry", "Separate Geometry.001", "Selection"), ("Selection", "Capture Attribute", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (-25.46, 343.86), None, (("False", "Group Input", "Min row"), ("Switch", "Compare.004", "Result"), ("True", "Group Input", "Max Row"), )),
            "Switch.001": ("GeometryNodeSwitch", (-22.81, 178.62), None, (("False", "Group Input", "Max Row"), ("Switch", "Compare.004", "Result"), ("True", "Group Input", "Min row"), )),
            "Switch.002": ("GeometryNodeSwitch", (3797.47, 65.64), None, (("False", "Reroute.003", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Join Geometry", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (709.85, -82.06), "Frame", (("Scale", "Math", "Value"), ("Vector", "Normal", "Normal"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (374.15, -237.44), "Frame", (("Vector", "Attribute Statistic", "Range"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (961.85, -479.6), "Frame", ()),
        }