from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.utils.SPMergeToWireAndPreserveAttribute import SPMergeToWireAndPreserveAttribute


class SPMultiSplitCurve(CustomGeometryGroup):
    _name = "SP - Multi Split Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_multi_split_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        number_of_cuts = tree.inputs.integer("Number of Cuts", 3, min_value=0)
        range_min = tree.inputs.float("Range Min", 0.0, min_value=0.0, max_value=1.0)
        range_max = tree.inputs.float("Range Max", 1.0, min_value=0.0, max_value=1.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        compare = g.Compare.float.equal(range_min, 0.0, 0.0)
        compare_1 = g.Compare.float.equal(range_max, 1.0, 0.0)
        integer_math = g.IntegerMath(value=g.IntegerMath(value=number_of_cuts, value_001=compare).props(width=121.26, hide=True), value_001=compare_1).props(width=121.26, hide=True)
        integer_math_1 = (integer_math.o.value - 1).props(width=121.26, hide=True)
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True)
        sp_crop_or_extend_curve = SPCropOrExtendCurve(Geometry=curve_to_mesh, **{"End 1": (1.0 - range_min).props(hide=True), "End 2": range_max})
        repeat_zone = g.RepeatZone(integer_math_1 - 1)
        repeat_zone.output.node.inspection_index = 1
        to_split = repeat_zone.items.geometry(sp_crop_or_extend_curve, "To Split")
        done = repeat_zone.items.geometry(name="Done")
        math_1 = 1.0 / (integer_math_1 - repeat_zone.iteration)
        sp_crop_or_extend_curve_1 = SPCropOrExtendCurve(Geometry=to_split.current, **{"End 1": 0.0, "End 2": math_1}).props(width=263.14)
        join_geometry = g.JoinGeometry((SPCropOrExtendCurve(Geometry=to_split.current, **{"End 2": math_1}).props(width=265.21), done.current))
        sp_crop_or_extend_curve_1 >> to_split.next
        join_geometry >> done.next
        switch = compare_1.o.result.switch.geometry(SPCropOrExtendCurve(Geometry=curve_to_mesh, **{"End 1": 0.0, "End 2": range_max}))
        switch_1 = compare.o.result.switch.geometry(SPCropOrExtendCurve(Geometry=curve_to_mesh, **{"End 2": range_min}))
        split_to_instances = (
            (g.JoinGeometry((g.Reroute(input=switch_1).props(width=19.0), to_split.result, done.result, g.Reroute(input=switch).props(width=19.0))) >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints", value=True)).props(width=140.0)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        curve_to_mesh_1 = (
            SPMergeToWireAndPreserveAttribute(**{"Wire Fragments": split_to_instances}, Distance=0.000001)
            >> g.MeshToCurve()
            >> g.CurveToMesh()
        )
        switch_2 = g.Compare.integer.equal(number_of_cuts, 0).o.result.switch.geometry(curve_to_mesh_1, geometry)
        SPPassTrough(Geom=switch_2, All=geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (3481.74, 164.44), None, (("A", "Group Input", "Number of Cuts"), )),
            "Compare.002": ("FunctionNodeCompare", (2571.14, -195.13), None, (("A", "Vertex Neighbors.002", "Vertex Count"), )),
            "Compare.003": ("FunctionNodeCompare", (-901.13, -374.14), None, (("A", "Group Input", "Range Min"), )),
            "Compare.004": ("FunctionNodeCompare", (-906.17, -561.98), None, (("A", "Group Input", "Range Max"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-885.07, 124.37), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (3479.7, -7.93), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-1258.4, -20.3), None, ()),
            "Group Output": ("NodeGroupOutput", (4393.74, -7.2), None, (("Geometry", "Group.027", "Geom"), )),
            "Group.002": ("GeometryNodeGroup", (1274.44, -72.97), None, (("End 2", "Math", "Value"), ("Geometry", "Repeat Input", "To Split"), )),
            "Group.003": ("GeometryNodeGroup", (1274.09, 122.34), None, (("End 2", "Math", "Value"), ("Geometry", "Repeat Input", "To Split"), )),
            "Group.010": ("GeometryNodeGroup", (17.83, -14.23), None, (("End 1", "Math.002", "Value"), ("End 2", "Group Input", "Range Max"), ("Geometry", "Curve to Mesh", "Mesh"), )),
            "Group.011": ("GeometryNodeGroup", (-137.75, 456.94), None, (("End 2", "Group Input", "Range Min"), ("Geometry", "Curve to Mesh", "Mesh"), )),
            "Group.012": ("GeometryNodeGroup", (-85.21, -487.26), None, (("End 2", "Group Input", "Range Max"), ("Geometry", "Curve to Mesh", "Mesh"), )),
            "Group.027": ("GeometryNodeGroup", (4000.01, -3.11), None, (("All", "Group Input", "Geometry"), ("Geom", "Switch", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (773.06, -258.15), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Repeat Input", "Iteration"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (215.37, -190.16), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (48.9, -347.71), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (48.61, -273.73), None, (("Value", "Group Input", "Number of Cuts"), ("Value#1", "Compare.003", "Result"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (46.29, -309.96), None, (("Value", "Integer Math.003", "Value"), ("Value#1", "Compare.004", "Result"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1773.37, -107.03), None, (("Geometry", "Group.002", "Geometry"), ("Geometry", "Repeat Input", "Done"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2463.93, -13.79), None, (("Geometry", "Repeat Output", "Done"), ("Geometry", "Repeat Output", "To Split"), ("Geometry", "Reroute", "Output"), ("Geometry", "Reroute.001", "Output"), )),
            "Math": ("ShaderNodeMath", (955.38, -239.89), None, (("Value#1", "Integer Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-274.17, -96.86), None, (("Value#1", "Group Input", "Range Min"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (2783.61, -305.3), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-883.97, 184.95), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (3317.26, -48.97), None, (("Mesh", "SP - Merge to Wire and Preserve Attribute", "Geometry"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (476.58, -104.62), None, (("Iterations", "Integer Math.001", "Value"), ("To Split", "Group.010", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1984.94, -54.85), None, (("Done", "Join Geometry", "Geometry"), ("To Split", "Group.003", "Geometry"), )),
            "Reroute": ("NodeReroute", (1852.76, -656.47), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (2137.6, 434.73), None, (("Input", "Switch.002", "Output"), )),
            "SP - Merge to Wire and Preserve Attribute": ("GeometryNodeGroup", (3155.48, -162.11), None, (("Wire Fragments", "Split to Instances", "Instances"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (2959.41, -148.48), None, (("Geometry", "Store Named Attribute.002", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (2778.52, -65.19), None, (("Geometry", "Join Geometry.002", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (3739.88, -18.87), None, (("False", "Curve to Mesh.001", "Mesh"), ("Switch", "Compare", "Result"), ("True", "Group Input", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (534.65, -628.63), None, (("False", "Group.012", "Geometry"), ("Switch", "Compare.004", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (188.04, 486.49), None, (("False", "Group.011", "Geometry"), ("Switch", "Compare.003", "Result"), )),
            "Vertex Neighbors.002": ("GeometryNodeInputMeshVertexNeighbors", (2385.83, -271.33), None, ()),
        }