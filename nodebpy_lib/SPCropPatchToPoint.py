from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDNearestPositionOnBezierPatch import OLDNearestPositionOnBezierPatch
from nodebpy_lib.SPCropOrExtendBezierPatchIntern import SPCropOrExtendBezierPatchIntern
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPCropPatchToPoint(CustomGeometryGroup):
    _name = "SP - Crop Patch to Point"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_crop_patch_to_point", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_point = tree.inputs.object("Target Point", optional_label=True)
        tolerence = tree.inputs.integer("Tolerence", -6, min_value=-50, max_value=50)
        max_iterations = tree.inputs.integer("Max Iterations", 24, min_value=0)
        damping = tree.inputs.float("Damping", 0.2, min_value=-10_000.0, max_value=10_000.0)
        side = tree.inputs.integer("Side", 0, min_value=0, max_value=3)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=target_point, transform_space="RELATIVE")
        _index_of_nearest = g.IndexOfNearest(object_info.o.location)
        points_to_vertices = g.PointsToVertices(g.Points(position=object_info.o.location))
        reroute = g.Reroute(input=points_to_vertices.o.mesh).props(width=19.0)
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_1}).props(width=226.92)
        reroute_2 = g.Reroute(input=side).props(width=19.0)
        sp_grid_uv_map = SPGridUVMap(**{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}, Index=g.SampleNearest.point(reroute_1, object_info.o.location))
        old_nearest_position_on_bezier_patch = OLDNearestPositionOnBezierPatch(**{"Control Geom": geometry, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "To Project": points_to_vertices}, Tolerence=tolerence, Iterations=max_iterations, **{"Initial Guess": g.CombineXYZ(x=sp_grid_uv_map.o.uv_map.y, y=sp_grid_uv_map.o.uv_map.x)}, Damping=damping).props(width=287.4)
        with g.Frame():
            attribute_statistic = g.AttributeStatistic.point.float(reroute, attribute=~old_nearest_position_on_bezier_patch.o.achieved_tolerence_uv_tol).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            _warning = g.Warning.warning(g.Compare.integer.greater_than(attribute_statistic.o.sum, 0), "Tolerence not achieved. Increase iterations or tweak damping").props(width=303.6)
        value = g.SampleIndex.point.vector(reroute, old_nearest_position_on_bezier_patch.o.uv_position).o.value
        (
            SPCropOrExtendBezierPatchIntern(Grid=geometry, **{"U Start": g.Compare.integer.equal(reroute_2, 1).o.result.switch.float(1.0, value.y), "U End": g.Compare.integer.equal(reroute_2, 3).o.result.switch.float(1.0, 1.0 - value.y), "V Start": g.Compare.integer.equal(reroute_2, 0).o.result.switch.float(1.0, 1.0 - value.x), "V End": g.Compare.integer.equal(reroute_2, 2).o.result.switch.float(1.0, value.x)}).props(width=282.27)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (208.85, -29.93), "Frame", (("Attribute", "Boolean Math", "Boolean"), ("Geometry", "Reroute", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (30.3, -94.63), "Frame", (("Boolean", "Group.001", "Achieved Tolerence (UV tol)"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1276.99, -719.81), None, (("X", "Separate XYZ.001", "Y"), ("Y", "Separate XYZ.001", "X"), )),
            "Compare": ("FunctionNodeCompare", (2794.86, 180.56), None, (("A", "Reroute.002", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (2790.8, 11.54), None, (("A", "Reroute.002", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (2789.05, -155.15), None, (("A", "Reroute.002", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (2787.17, -316.52), None, (("A", "Reroute.002", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (370.39, -33.15), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (1841.29, -820.06), None, ()),
            "Group Input": ("NodeGroupInput", (176.52, -183.21), None, ()),
            "Group Output": ("NodeGroupOutput", (3790.65, -14.6), None, (("Geometry", "Group.002", "Grid"), )),
            "Group.001": ("GeometryNodeGroup", (1482.05, -496.87), None, (("Control Geom", "Group Input", "Geometry"), ("Damping", "Group Input", "Damping"), ("Initial Guess", "Combine XYZ", "Vector"), ("Iterations", "Group Input", "Max Iterations"), ("To Project", "Points to Vertices", "Mesh"), ("Tolerence", "Group Input", "Tolerence"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group.002": ("GeometryNodeGroup", (3336.84, -29.76), None, (("Grid", "Group Input", "Geometry"), ("U End", "Switch.005", "Output"), ("U Start", "Switch.003", "Output"), ("V End", "Switch.004", "Output"), ("V Start", "Switch.002", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (632.66, -618.79), None, (("Mesh Grid", "Reroute.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (937.45, -724.47), None, (("Index", "Sample Nearest", "Index"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Index of Nearest": ("GeometryNodeIndexOfNearest", (1202.24, -317.96), None, (("Position", "Object Info", "Location"), )),
            "Math.001": ("ShaderNodeMath", (2422.7, -580.36), None, (("Value#1", "Separate XYZ", "Y"), )),
            "Math.002": ("ShaderNodeMath", (2425.4, -415.77), None, (("Value#1", "Separate XYZ", "X"), )),
            "Object Info": ("GeometryNodeObjectInfo", (520.1, 34.54), None, (("Object", "Group Input", "Target Point"), )),
            "Points": ("GeometryNodePoints", (1096.63, 2.52), None, (("Position", "Object Info", "Location"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (1253.45, -11.0), None, (("Points", "Points", "Points"), )),
            "Reroute": ("NodeReroute", (1892.25, -486.21), None, (("Input", "Points to Vertices", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (544.91, -751.15), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (2670.54, -55.54), None, (("Input", "Group Input", "Side"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1949.51, -373.17), None, (("Geometry", "Reroute", "Output"), ("Value", "Group.001", "UV Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (744.53, -821.1), None, (("Geometry", "Reroute.001", "Output"), ("Sample Position", "Object Info", "Location"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (2144.49, -339.55), None, (("Vector", "Sample Index", "Value"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (1112.24, -734.88), None, (("Vector", "Group.004", "UV Map"), )),
            "Switch.002": ("GeometryNodeSwitch", (3067.18, 121.07), None, (("Switch", "Compare", "Result"), ("True", "Math.002", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (3063.52, -36.25), None, (("Switch", "Compare.001", "Result"), ("True", "Separate XYZ", "Y"), )),
            "Switch.004": ("GeometryNodeSwitch", (3061.23, -195.92), None, (("Switch", "Compare.002", "Result"), ("True", "Separate XYZ", "X"), )),
            "Switch.005": ("GeometryNodeSwitch", (3057.57, -353.24), None, (("Switch", "Compare.003", "Result"), ("True", "Math.001", "Value"), )),
            "Warning": ("GeometryNodeWarning", (539.44, -70.51), "Frame", (("Show", "Compare.004", "Result"), )),
        }