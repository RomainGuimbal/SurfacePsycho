import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCylinderMeshing import SPCylinderMeshing
from nodebpy_lib.SPInterpolationHelixOrSine import SPInterpolationHelixOrSine


class PROTO2ggfdgs(CustomGeometryGroup):
    _name = "PROTO 2ggfdgs"
    _tree_properties = {"default_group_node_width": 130, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        tilt = tree.inputs.float("Tilt", 0.0, min_value=-math.pi, max_value=math.pi, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        index_switch = g.IndexSwitch.vector(g.Index(), ((-math.pi, 0.0, 0.0), (-math.pi, 1.0, 0.0), (math.pi, 1.0, 0.0), (math.pi, 0.0, 0.0)))
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Radius"):
            sp_cylinder_meshing = SPCylinderMeshing(**{"Control Geom": separate_geometry.o.inverted}).props(width=371.89)
            sample_index = g.SampleIndex.point.float(separate_geometry.o.inverted, sp_cylinder_meshing.o.radius_length)
            sample_index_1 = g.SampleIndex.point.float(separate_geometry.o.inverted, sp_cylinder_meshing.o.radius_length, 1)
        math_1 = sample_index.o.value / sample_index_1 * g.Reroute(input=tilt).props(width=19.0).o.output.tan()
        index_switch_1 = g.IndexSwitch.vector(g.Index(), ((0.0, 0.0, 0.0), g.CombineXYZ(y=math_1, x=math.pi / 2), (math.tau, 0.0, 0.0)))
        store_named_attribute = (
            g.MeshCircle(4)
            >> g.SetPosition(position=index_switch)
            >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)
        )
        delete_geometry = g.DeleteGeometry.edge(g.Switch.geometry(True, separate_geometry.o.selection, store_named_attribute), g.Compare.integer.equal(g.Index(), 3))
        store_named_attribute_1 = (
            SPInterpolationHelixOrSine(Input=g.SetPosition(geometry=g.MeshLine(3).props(hide=True), position=index_switch_1), Count=64).props(width=258.45)
            >> g.TransformGeometry(translation=g.CombineXYZ(-math.pi))
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints")
            >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)
        )
        merge_by_distance = g.MergeByDistance(g.JoinGeometry((delete_geometry, store_named_attribute_1)))
        join_geometry = g.JoinGeometry((separate_geometry.o.inverted, merge_by_distance))
        viewer = g.Viewer()
        viewer.items.geometry(merge_by_distance, "Geometry")

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (736.87, -653.22), None, ()),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (40.7, -611.09), None, (("Y", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (-254.07, 224.73), None, (("A", "Index.001", "Index"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (5.13, 395.66), None, (("Geometry", "Switch", "Output"), ("Selection", "Compare", "Result"), )),
            "Frame": ("NodeFrame", (-1273.76, -104.79), None, ()),
            "Group Input": ("NodeGroupInput", (-1868.18, 11.06), None, ()),
            "Group Output": ("NodeGroupOutput", (2491.94, 38.24), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (30.05, -137.25), "Frame", (("Control Geom", "Separate Geometry", "Inverted"), )),
            "Index": ("GeometryNodeInputIndex", (34.32, -530.25), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (247.97, -459.2), None, (("1", "Combine XYZ.001", "Vector"), ("Index", "Index", "Index"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (-1452.63, 678.22), None, (("Index", "Index.002", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (-469.74, 129.79), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (-1694.74, 594.42), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2316.59, 34.01), None, (("Geometry", "Merge by Distance", "Geometry"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1866.36, -188.75), None, (("Geometry", "Delete Geometry", "Geometry"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-520.49, -596.04), None, (("Value", "Reroute", "Output"), )),
            "Math.001": ("ShaderNodeMath", (-301.68, -495.48), None, (("Value", "Math.002", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-535.79, -355.88), None, (("Value", "Sample Index", "Value"), ("Value#1", "Sample Index.001", "Value"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2060.49, -154.36), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (-1435.63, 826.63), None, ()),
            "Mesh Line": ("GeometryNodeMeshLine", (262.7, -388.23), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1858.37, -334.8), None, ()),
            "Reroute": ("NodeReroute", (-1283.72, -706.58), None, (("Input", "Group Input", "Tilt"), )),
            "Reroute.006": ("GeometryNodeGroup", (679.11, -341.64), None, (("Input", "Set Position", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (500.4, -36.27), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Group.001", "radius_length"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (488.45, -248.12), "Frame", (("Geometry", "Separate Geometry", "Inverted"), ("Value", "Group.001", "radius_length"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-1471.08, 73.41), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (497.25, -356.57), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (-1136.52, 474.07), None, (("Geometry", "Mesh Circle", "Mesh"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1228.88, -409.04), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1415.39, -387.82), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (-958.41, 417.04), None, (("Geometry", "Set Position.001", "Geometry"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (-760.3, 401.87), None, (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (-544.74, 369.01), None, (("False", "Separate Geometry", "Selection"), ("True", "Store Named Attribute.003", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1019.15, -428.61), None, (("Geometry", "Reroute.006", "Segment"), ("Translation", "Combine XYZ", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (2221.65, -79.94), None, (("Geometry", "Merge by Distance", "Geometry"), )),
        }