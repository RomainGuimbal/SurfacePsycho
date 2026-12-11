from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPMeanPlane import SPMeanPlane


class SPInsetWire(CustomGeometryGroup):
    _name = "SP - Inset Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_inset_wire", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        selection = tree.inputs.boolean("Selection", True)
        thickness = tree.inputs.float("Thickness", 0.01, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        offset_even = tree.inputs.boolean("Offset Even", True, structure_type="SINGLE", force_non_field=True)
        depth = tree.inputs.float("Depth", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        geometry_1 = tree.outputs.geometry("Geometry")

        capture = g.CaptureAttribute.point(geometry=geometry)
        output = capture.items.boolean(selection, "Output")
        capture_1 = g.CaptureAttribute.edge(geometry=capture.o.geometry)
        output_1 = capture_1.items.boolean(output.output, "Output")
        with g.Frame():
            boolean_math = g.FaceGroupBoundaries(output_1.output).props(width=150.0).o.boundary_edges | (g.EdgeNeighbors() < 2)
            index = g.Index()
            reroute = g.Reroute(input=capture_1.o.geometry).props(width=19.0)
            capture_2 = g.CaptureAttribute.point(geometry=reroute)
            index_1 = capture_2.items.integer(g.Index(), "Index")
            reroute_1 = g.Reroute(input=index_1.output).props(width=19.0)
            reroute_2 = g.Reroute(input=output.output).props(width=19.0)
            boolean_math_1 = reroute_2.o.output & g.EvaluateOnDomain.point.boolean(g.EvaluateOnDomain.edge.float(boolean_math))
            reroute_3 = g.Reroute(input=g.Reroute(input=capture_2.o.geometry).props(width=19.0).o.output).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            separate_geometry = g.SeparateGeometry.point(capture_2.o.geometry, boolean_math_1)
            reroute_5 = g.Reroute(input=(separate_geometry >> g.SeparateGeometry.edge(selection=g.EdgeNeighbors() < 2)).o.selection).props(width=19.0)
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(reroute_5))
            capture_3 = g.CaptureAttribute.point(geometry=curve_to_mesh)
            index_2 = capture_3.items.integer(index, "Index")
            capture_4 = g.CaptureAttribute.point(geometry=g.JoinGeometry((capture_3.o.geometry, separate_geometry.o.inverted)))
            capture_4.items.integer(index, "Index")
            reroute_6 = g.Reroute(input=index_2.output).props(width=19.0)
            sample_index = (
                capture_4.o.geometry
                >> g.SortElements.point(sort_weight=reroute_1)
                >> g.SampleIndex.point.integer(value=reroute_6, index=reroute_1)
            )
        with g.Frame("Normal of faces (or contour)"):
            separate_geometry_1 = g.SeparateGeometry.face(reroute, reroute_2)
            domain_size = g.DomainSize(separate_geometry_1.o.selection).props(hide_outputs=["Point Count", "Edge Count", "Face Corner Count"])
            with g.Frame():
                curve_to_mesh_1 = g.CurveToMesh(g.MeshToCurve(separate_geometry_1.o.selection).props(hide=True)).props(hide=True)
                sp_mean_plane = SPMeanPlane(Geometry=curve_to_mesh_1).props(width=335.46)
            with g.Frame("same with create face for debug"):
                sample_index_1 = (
                    g.MeshCircle.n_gon(g.DomainSize(separate_geometry_1.o.selection).o.point_count)
                    >> g.SetPosition(position=g.SampleIndex.point.vector(curve_to_mesh_1, g.Position(), g.Index()))
                    >> g.SampleIndex.point.vector(value=g.Normal(True).o.normal)
                )
            switch = g.Compare.integer.equal(domain_size.o.face_count, 0).props(hide=True).o.result.switch.vector(g.Normal(True).o.normal, g.Switch.vector(false=sp_mean_plane.o.normal, true=sample_index_1)).props(label="if no face")
            _vector_math = switch.normalize()
        with g.Frame():
            reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sample_index_2 = g.SampleIndex.point.integer(g.SortElements.point(capture_3.o.geometry, sort_weight=reroute_7), reroute_6, reroute_7)
            corners_of_vertex = g.CornersOfVertex(sample_index_2)
            _compare = corners_of_vertex.o.total > 1
            _evaluate_at_index = g.EvaluateAtIndex.point.vector((0.0, 0.0, 0.0), g.FaceOfCorner(corners_of_vertex.o.corner_index).o.face_index).props(hide=True)
        reroute_8 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        with g.Frame("Interior Bisector"):
            index_3 = g.Index()
            position = g.Position()
            domain_size_1 = g.DomainSize(reroute_5).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_mean_plane_1 = SPMeanPlane(Geometry=reroute_8).props(width=266.03)
            reroute_9 = g.Reroute(input=sp_mean_plane_1.o.normal).props(width=19.0)
            vector_math_1 = position.o.position - reroute_9.o.output * (position.o.position - sp_mean_plane_1.o.offset).dot(reroute_9)
            vector_math_2 = vector_math_1.point.at((index_3.o.index - 1.0) % domain_size_1.o.point_count) - vector_math_1
            vector_math_3 = vector_math_1.point.at((index_3.o.index + 1.0) % domain_size_1.o.point_count) - vector_math_1
            vector_math_4 = vector_math_2.normalize()
            vector_math_5 = vector_math_3.normalize()
            with g.Frame("Invert if not toward interior"):
                vector_math_6 = vector_math_4.cross(vector_math_5)
                switch_1 = (vector_math_6.dot(reroute_9) > 0.0).switch.float(1.0, -1.0)
            with g.Frame("Even length"):
                reroute_10 = g.Reroute(input=thickness).props(width=19.0)
                math_1 = reroute_10.o.output / (vector_math_6.length().atan2(vector_math_4.dot(vector_math_5)) / 2.0).sin()
                switch_2 = g.Reroute(input=offset_even).props(width=19.0).o.output.switch.float(reroute_10, math_1)
            vector_math_7 = (vector_math_4 + vector_math_5).normalize() * (switch_1 * switch_2)
        extrude_mesh = (reroute_3 >> g.ExtrudeMesh(selection=reroute_4, offset=g.Normal(True).o.normal * depth, individual=False)).props(width=166.27)
        (
            (extrude_mesh >> g.SetPosition(selection=(extrude_mesh.o.top & extrude_mesh.o.side).props(hide=True), offset=g.SampleIndex.point.vector(reroute_8, vector_math_7, sample_index)) >> g.StoreNamedAttribute.face.boolean(name="Top", value=extrude_mesh.o.top)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (895.56, -347.57), "Frame", (("Boolean", "Reroute.007", "Output"), ("Boolean#1", "Evaluate on Domain", "Value"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2008.34, -362.5), None, (("Boolean", "Extrude Mesh", "Top"), ("Boolean#1", "Extrude Mesh", "Side"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (379.58, -463.56), "Frame", (("Boolean", "Face Group Boundaries", "Boundary Edges"), ("Boolean#1", "Compare.005", "Result"), )),
            "Capture Attribute.004": ("GeometryNodeCaptureAttribute", (898.86, -201.87), "Frame", (("Geometry", "Reroute.006", "Output"), ("Index", "Index.008", "Index"), )),
            "Capture Attribute.005": ("GeometryNodeCaptureAttribute", (2014.66, -450.7), "Frame", (("Geometry", "Curve to Mesh.002", "Mesh"), ("Index", "Index.009", "Index"), )),
            "Capture Attribute.007": ("GeometryNodeCaptureAttribute", (2071.85, -118.8), "Frame", (("Geometry", "Join Geometry", "Geometry"), ("Index", "Index.009", "Index"), )),
            "Capture Attribute.008": ("GeometryNodeCaptureAttribute", (-3921.43, 73.29), None, (("Geometry", "Group Input", "Geometry"), ("Output", "Group Input", "Selection"), )),
            "Capture Attribute.010": ("GeometryNodeCaptureAttribute", (-3703.65, 79.81), None, (("Geometry", "Capture Attribute.008", "Geometry"), ("Output", "Capture Attribute.008", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (593.2, -154.06), "Frame.007", (("A", "Corners of Vertex", "Total"), )),
            "Compare.002": ("FunctionNodeCompare", (1227.22, -410.49), "Frame", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.003": ("FunctionNodeCompare", (1650.58, -298.83), "Frame.001", (("A", "Domain Size.001", "Face Count"), )),
            "Compare.004": ("FunctionNodeCompare", (427.44, -39.9), "Frame.006", (("A", "Vector Math.013", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (191.11, -527.01), "Frame", (("A", "Edge Neighbors.001", "Face Count"), )),
            "Corners of Vertex": ("GeometryNodeCornersOfVertex", (423.9, -106.07), "Frame.007", (("Vertex Index", "Sample Index.006", "Value"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (1825.45, -465.36), "Frame", (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Curve to Mesh.003": ("GeometryNodeCurveToMesh", (30.89, -71.93), "Frame.002", (("Curve", "Mesh to Curve.003", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (415.55, -36.08), "Frame.001", (("Geometry", "Separate Geometry.002", "Selection"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (31.46, -116.9), "Frame.003", (("Geometry", "Separate Geometry.002", "Selection"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (169.51, -220.71), "Frame.005", (("Geometry", "Reroute.008", "Output"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1066.25, -444.61), "Frame", ()),
            "Edge Neighbors.001": ("GeometryNodeInputMeshEdgeNeighbors", (30.14, -561.13), "Frame", ()),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (753.78, -126.6), "Frame.007", (("Index", "Face of Corner", "Face Index"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (1435.4, -379.2), "Frame.005", (("Index", "Math.004", "Value"), ("Value", "Vector Math.010", "Vector"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (1445.4, -744.41), "Frame.005", (("Index", "Math.007", "Value"), ("Value", "Vector Math.010", "Vector"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (713.68, -455.54), "Frame", (("Value", "Evaluate on Domain.001", "Value"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (539.07, -464.12), "Frame", (("Value", "Boolean Math.002", "Boolean"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1780.0, -259.0), None, (("Mesh", "Reroute.010", "Output"), ("Offset", "Vector Math.007", "Vector"), ("Selection", "Reroute.011", "Output"), )),
            "Face Group Boundaries": ("GeometryNodeMeshFaceSetBoundaries", (186.53, -429.35), "Frame", (("Face Group ID", "Capture Attribute.010", "Output"), )),
            "Face of Corner": ("GeometryNodeFaceOfCorner", (595.56, -30.3), "Frame.007", (("Corner Index", "Corners of Vertex", "Corner Index"), )),
            "Frame": ("NodeFrame", (-3717.53, 84.25), None, ()),
            "Frame.001": ("NodeFrame", (-1740.71, 1483.45), None, ()),
            "Frame.002": ("NodeFrame", (393.35, -173.36), "Frame.001", ()),
            "Frame.003": ("NodeFrame", (311.29, -389.65), "Frame.001", ()),
            "Frame.004": ("NodeFrame", (2081.12, -1001.9), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (-1787.29, -751.32), None, ()),
            "Frame.006": ("NodeFrame", (2104.41, -674.88), "Frame.005", ()),
            "Frame.007": ("NodeFrame", (-1380.72, 554.29), None, ()),
            "Group Input": ("NodeGroupInput", (-4107.39, 61.17), None, ()),
            "Group Output": ("NodeGroupOutput", (2385.97, -467.7), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (192.06, -32.13), "Frame.002", (("Geometry", "Curve to Mesh.003", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (184.17, -56.17), "Frame.005", (("Geometry", "Reroute.014", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (35.65, -370.53), "Frame.003", ()),
            "Index.006": ("GeometryNodeInputIndex", (29.92, -632.7), "Frame.005", ()),
            "Index.008": ("GeometryNodeInputIndex", (719.97, -247.67), "Frame", ()),
            "Index.009": ("GeometryNodeInputIndex", (1800.27, -368.61), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1891.61, -167.09), "Frame", (("Geometry", "Capture Attribute.005", "Geometry"), ("Geometry", "Separate Geometry.001", "Inverted"), )),
            "Math": ("ShaderNodeMath", (396.81, -159.99), "Frame.004", (("Value", "Math.011", "Value"), )),
            "Math.004": ("ShaderNodeMath", (575.84, -447.06), "Frame.005", (("Value", "Math.005", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.005": ("ShaderNodeMath", (400.19, -546.59), "Frame.005", (("Value", "Index.006", "Index"), )),
            "Math.006": ("ShaderNodeMath", (420.01, -742.63), "Frame.005", (("Value", "Index.006", "Index"), )),
            "Math.007": ("ShaderNodeMath", (611.93, -774.41), "Frame.005", (("Value", "Math.006", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.008": ("ShaderNodeMath", (3148.22, -666.15), "Frame.005", (("Value", "Switch.001", "Output"), ("Value#1", "Switch", "Output"), )),
            "Math.009": ("ShaderNodeMath", (791.22, -179.14), "Frame.004", (("Value", "Reroute.003", "Output"), ("Value#1", "Math.010", "Value"), )),
            "Math.010": ("ShaderNodeMath", (573.05, -192.47), "Frame.004", (("Value", "Math", "Value"), )),
            "Math.011": ("ShaderNodeMath", (233.82, -147.94), "Frame.004", (("Value", "Vector Math.015", "Value"), ("Value#1", "Vector Math.016", "Value"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (223.12, -35.85), "Frame.003", (("Vertices", "Domain Size.002", "Point Count"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (1659.41, -459.03), "Frame", (("Mesh", "Reroute.008", "Output"), )),
            "Mesh to Curve.003": ("GeometryNodeMeshToCurve", (30.31, -34.22), "Frame.002", (("Mesh", "Separate Geometry.002", "Selection"), )),
            "Normal": ("GeometryNodeInputNormal", (1440.97, -349.27), "Frame.001", ()),
            "Normal.001": ("GeometryNodeInputNormal", (395.4, -383.29), "Frame.003", ()),
            "Normal.002": ("GeometryNodeInputNormal", (1338.27, -468.31), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (30.21, -305.93), "Frame.003", ()),
            "Position.002": ("GeometryNodeInputPosition", (604.3, -612.54), "Frame.005", ()),
            "Reroute": ("NodeReroute", (2465.02, -275.76), "Frame", (("Input", "Capture Attribute.005", "Index"), )),
            "Reroute.001": ("NodeReroute", (833.96, -135.85), "Frame.005", (("Input", "Group.003", "Normal"), )),
            "Reroute.002": ("NodeReroute", (601.23, -41.06), "Frame.004", (("Input", "Group Input.001", "Offset Even"), )),
            "Reroute.003": ("NodeReroute", (604.64, -69.01), "Frame.004", (("Input", "Group Input.001", "Thickness"), )),
            "Reroute.004": ("NodeReroute", (35.21, -392.23), "Frame.007", (("Input", "Reroute.005", "Output"), )),
            "Reroute.005": ("NodeReroute", (2234.42, -301.1), "Frame", (("Input", "Capture Attribute.004", "Index"), )),
            "Reroute.006": ("NodeReroute", (456.94, -63.0), "Frame", (("Input", "Capture Attribute.010", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (461.88, -114.91), "Frame", (("Input", "Capture Attribute.008", "Output"), )),
            "Reroute.008": ("NodeReroute", (1609.88, -521.55), "Frame", (("Input", "Separate Geometry.003", "Selection"), )),
            "Reroute.009": ("NodeReroute", (1134.57, -35.21), "Frame", (("Input", "Capture Attribute.004", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (2647.75, -42.89), "Frame", (("Input", "Reroute.009", "Output"), )),
            "Reroute.011": ("NodeReroute", (866.15, -146.15), "Frame", (("Input", "Reroute.007", "Output"), )),
            "Reroute.014": ("NodeReroute", (-1699.14, -723.4), None, (("Input", "Curve to Mesh.002", "Mesh"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (232.46, -174.4), "Frame.003", (("Geometry", "Curve to Mesh.003", "Mesh"), ("Index", "Index.003", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (228.96, -209.5), "Frame.007", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Reroute.004", "Output"), ("Value", "Reroute", "Output"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (647.39, -198.45), "Frame.003", (("Geometry", "Set Position.001", "Geometry"), ("Value", "Normal.001", "Normal"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1798.7, -546.91), None, (("Geometry", "Reroute.014", "Output"), ("Index", "Sample Index.009", "Value"), ("Value", "Vector Math.014", "Vector"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (2506.83, -115.78), "Frame", (("Geometry", "Sort Elements.001", "Geometry"), ("Index", "Reroute.005", "Output"), ("Value", "Reroute", "Output"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1167.07, -131.62), "Frame", (("Geometry", "Capture Attribute.004", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (30.33, -158.1), "Frame.001", (("Geometry", "Reroute.006", "Output"), ("Selection", "Reroute.007", "Output"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (1399.83, -323.74), "Frame", (("Geometry", "Separate Geometry.001", "Selection"), ("Selection", "Compare.002", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (2031.06, -454.0), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Offset", "Sample Index.008", "Value"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (403.64, -137.81), "Frame.003", (("Geometry", "Mesh Circle", "Mesh"), ("Position", "Sample Index.005", "Value"), )),
            "Sort Elements": ("GeometryNodeSortElements", (52.73, -125.11), "Frame.007", (("Geometry", "Capture Attribute.005", "Geometry"), ("Sort Weight", "Reroute.004", "Output"), )),
            "Sort Elements.001": ("GeometryNodeSortElements", (2319.79, -83.75), "Frame", (("Geometry", "Capture Attribute.007", "Geometry"), ("Sort Weight", "Reroute.005", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2209.66, -424.42), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Extrude Mesh", "Top"), )),
            "Switch": ("GeometryNodeSwitch", (997.95, -99.57), "Frame.004", (("False", "Reroute.003", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Math.009", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (594.09, -36.25), "Frame.006", (("Switch", "Compare.004", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (1653.14, -345.0), "Frame.001", (("False", "Normal", "Normal"), ("Switch", "Compare.003", "Result"), ("True", "Switch.003", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (1277.21, -390.26), "Frame.001", (("False", "Group.002", "Normal"), ("True", "Sample Index.007", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1838.75, -359.6), "Frame.001", (("Vector", "Switch.002", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1659.36, -472.81), "Frame.005", (("Vector", "Evaluate at Index.004", "Value"), ("Vector#1", "Vector Math.010", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1657.01, -610.35), "Frame.005", (("Vector", "Evaluate at Index.005", "Value"), ("Vector#1", "Vector Math.010", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (2001.71, -505.82), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1833.95, -474.74), "Frame.005", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1827.01, -596.04), "Frame.005", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (2179.25, -498.91), "Frame.005", (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1581.55, -446.31), None, (("Scale", "Group Input", "Depth"), ("Vector", "Normal.002", "Normal"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (1149.5, -87.87), "Frame.005", (("Scale", "Vector Math.009", "Value"), ("Vector", "Reroute.001", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (986.37, -189.88), "Frame.005", (("Vector", "Vector Math.011", "Vector"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1261.68, -587.44), "Frame.005", (("Vector", "Position.002", "Position"), ("Vector#1", "Vector Math.008", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (813.53, -303.0), "Frame.005", (("Vector", "Position.002", "Position"), ("Vector#1", "Group.003", "Offset"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (30.07, -127.48), "Frame.006", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (255.14, -64.61), "Frame.006", (("Vector", "Vector Math.012", "Vector"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (3318.19, -472.98), "Frame.005", (("Scale", "Math.008", "Value"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (33.02, -108.4), "Frame.004", (("Vector", "Vector Math.012", "Vector"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (30.05, -227.87), "Frame.004", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (1760.1, -988.75),
                "parent": "Frame.005",
                "links": [
                    ("Offset Even", "Reroute.002", "Input"),
                    ("Thickness", "Reroute.003", "Input"),
                ],
            },
        ]