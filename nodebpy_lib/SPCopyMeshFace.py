import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCopyMeshFace(CustomGeometryGroup):
    _name = "SP - Copy Mesh Face"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_copy_mesh_face", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        coplanar_neighbors = tree.inputs.boolean("Coplanar Neighbors", False)
        max_deviation = tree.inputs.float("Max Deviation", 0.08726646, min_value=0.0, max_value=math.pi, subtype="ANGLE")
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        reroute = g.Reroute(input=object_info.o.geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=max_deviation).props(width=19.0)
        sample_nearest = g.SampleNearest.face(object_info.o.geometry, g.Vector((0.0, 0.0, 0.0)))
        sample_index = g.SampleIndex.face.vector(object_info.o.geometry, g.Normal(True).o.normal, sample_nearest)
        with g.Frame("neighbors island"):
            mesh_island = g.MeshIsland()
            capture = g.CaptureAttribute.face(geometry=object_info.o.geometry)
            result = capture.items.boolean(g.Compare.integer.equal(sample_nearest, g.Index()), "Result")
            vector_math = sample_index.o.value.dot(g.SampleIndex.face.vector(reroute, g.Normal(True).o.normal, g.Index()))
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.face(selection=g.Compare.float.equal(vector_math.acos(), 0.0, reroute_1))
            )
            reroute_2 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.integer(separate_geometry.o.selection, mesh_island.o.island_count).props(hide=True)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(sample_index_1).props(hide=True))
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            compare = g.Compare.integer.equal(for_each.index, mesh_island.o.island_index)
            switch = (g.AttributeStatistic.face.float(reroute_2, compare, result.output).o.sum > 0.5).switch.geometry(true=g.SeparateGeometry.point(reroute_2, compare).o.selection)
            switch >> geometry_2.input
            separate_geometry_1 = g.SeparateGeometry.edge(geometry_2.output, g.Compare.integer.equal(g.EdgeNeighbors(), 1))
        (
            (coplanar_neighbors.switch.geometry(g.SeparateGeometry.face(reroute, g.Compare.integer.equal(g.Index(), sample_nearest)).o.selection, separate_geometry_1.o.selection) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1694.59, -423.77), "Frame.001", (("Attribute", "Capture Attribute", "Result"), ("Geometry", "Reroute.002", "Output"), ("Selection", "Compare.005", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (467.8, -561.64), "Frame.001", (("Geometry", "Object Info", "Geometry"), ("Result", "Compare.003", "Result"), )),
            "Compare": ("FunctionNodeCompare", (74.76, -37.91), None, (("A", "Index", "Index"), ("B", "Sample Nearest", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (837.67, -62.2), "Frame.001", (("A", "Math.001", "Value"), ("Epsilon", "Reroute.003", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (248.02, -623.27), "Frame.001", (("A", "Sample Nearest", "Index"), ("B", "Index.002", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (2355.96, -159.17), "Frame.001", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.005": ("FunctionNodeCompare", (1479.64, -486.51), "Frame.001", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island", "Island Index"), )),
            "Compare.006": ("FunctionNodeCompare", (1873.46, -488.35), "Frame.001", (("A", "Attribute Statistic", "Sum"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (2183.65, -189.09), "Frame.001", ()),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (1305.14, -466.24), "Frame.001", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2254.38, -453.53), "Frame.001", (("Geometry", "Switch.001", "Output"), )),
            "Frame.001": ("NodeFrame", (297.0, -176.26), None, ()),
            "Group Input": ("NodeGroupInput", (-688.41, 247.06), None, ()),
            "Group Output": ("NodeGroupOutput", (3545.84, 265.35), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-100.0, -151.52), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (92.33, -284.42), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (29.95, -699.7), "Frame.001", ()),
            "Math.001": ("ShaderNodeMath", (651.43, -99.23), "Frame.001", (("Value", "Vector Math.001", "Value"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (829.44, -530.33), "Frame.001", ()),
            "Normal": ("GeometryNodeInputNormal", (221.5, 304.44), None, ()),
            "Normal.001": ("GeometryNodeInputNormal", (91.61, -220.34), "Frame.001", ()),
            "Object Info": ("GeometryNodeObjectInfo", (-481.87, 467.06), None, (("Object", "Group Input", "Object"), )),
            "Points": ("GeometryNodePoints", (1131.6, -563.46), "Frame.001", (("Count", "Sample Index.001", "Value"), )),
            "Reroute.001": ("NodeReroute", (93.12, 21.52), None, (("Input", "Object Info", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (1527.82, -769.33), "Frame.001", (("Input", "Separate Geometry.002", "Selection"), )),
            "Reroute.003": ("NodeReroute", (929.23, -22.88), None, (("Input", "Group Input", "Max Deviation"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (469.6, 417.77), None, (("Geometry", "Object Info", "Geometry"), ("Index", "Sample Nearest", "Index"), ("Value", "Normal", "Normal"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1128.7, -514.51), "Frame.001", (("Geometry", "Separate Geometry.002", "Selection"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (276.71, -104.54), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.001", "Index"), ("Value", "Normal.001", "Normal"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (-371.44, -14.25), None, (("Geometry", "Object Info", "Geometry"), ("Sample Position", "Vector", "Vector"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (316.69, 85.05), None, (("Geometry", "Reroute.001", "Output"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (2623.96, -35.99), "Frame.001", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Selection", "Compare.004", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (1061.08, -155.3), "Frame.001", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (1813.59, -680.1), "Frame.001", (("Geometry", "Reroute.002", "Output"), ("Selection", "Compare.005", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3343.45, 291.5), None, (("Geometry", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (3125.28, 237.84), None, (("False", "Separate Geometry", "Selection"), ("Switch", "Group Input", "Coplanar Neighbors"), ("True", "Separate Geometry.001", "Selection"), )),
            "Switch.001": ("GeometryNodeSwitch", (2076.35, -516.8), "Frame.001", (("Switch", "Compare.006", "Result"), ("True", "Separate Geometry.003", "Selection"), )),
            "Vector": ("FunctionNodeInputVector", (-566.37, -92.64), None, ()),
            "Vector Math.001": ("ShaderNodeVectorMath", (477.76, -96.31), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
        }