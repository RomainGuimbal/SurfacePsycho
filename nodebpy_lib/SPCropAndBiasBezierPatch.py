from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendBezierPatchIntern import SPCropOrExtendBezierPatchIntern
from nodebpy_lib.SPRangeBias import SPRangeBias
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPCropAndBiasBezierPatch(CustomGeometryGroup):
    _name = "SP - Crop and Bias Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid")
        range_u = tree.inputs.vector("Range U", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, subtype="FACTOR")
        range_v = tree.inputs.vector("Range V", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, subtype="FACTOR")
        bias_u = tree.inputs.vector("Bias U", (0.0, 0.0), dimensions=2, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        bias_v = tree.inputs.vector("Bias V", (0.0, 0.0), dimensions=2, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        grid_1 = tree.outputs.geometry("Grid")

        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": grid}).props(width=226.92)
        sp_grid_uv_map = SPGridUVMap(**{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count})
        sp_grid_uv_map_1 = SPGridUVMap(**{"U Count": sp_retrieve_grid_size.o.v_count, "V Count": sp_retrieve_grid_size.o.u_count})
        sp_range_bias = SPRangeBias(Range=g.Reroute(input=range_u).props(width=19.0), Bias=g.Reroute(input=bias_u).props(width=19.0), **{"V Factor": sp_grid_uv_map.o.uv_map.y}).props(width=242.02)
        sp_range_bias_1 = SPRangeBias(Range=g.Reroute(input=range_v).props(width=19.0), Bias=g.Reroute(input=bias_v).props(width=19.0), **{"V Factor": sp_grid_uv_map_1.o.uv_map.y}).props(width=242.02)
        (
            SPCropOrExtendBezierPatchIntern(Grid=grid, **{"U Start": sp_range_bias.o[0], "U End": sp_range_bias.o[1], "V Start": sp_range_bias_1.o[0], "V End": sp_range_bias_1.o[1]}).props(width=299.34)
            >> grid_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (180.68, 24.57), None, (("Bias", "Reroute.004", "Output"), ("Range", "Reroute.002", "Output"), ("V Factor", "Separate XYZ", "Y"), )),
            "Group Input": ("NodeGroupInput", (-764.36, 184.5), None, ()),
            "Group Output": ("NodeGroupOutput", (881.82, 0.0), None, (("Grid", "Group.010", "Grid"), )),
            "Group.002": ("GeometryNodeGroup", (172.82, -159.78), None, (("Bias", "Reroute.003", "Output"), ("Range", "Reroute.001", "Output"), ("V Factor", "Separate XYZ.001", "Y"), )),
            "Group.003": ("GeometryNodeGroup", (-532.48, -198.53), None, (("Mesh Grid", "Group Input", "Grid"), )),
            "Group.010": ("GeometryNodeGroup", (532.48, 157.67), None, (("Grid", "Group Input", "Grid"), ("U End", "Group", "Value#1"), ("U Start", "Group", "Value"), ("V End", "Group.002", "Value#1"), ("V Start", "Group.002", "Value"), )),
            "Reroute.001": ("NodeReroute", (5.01, 67.08), None, (("Input", "Group Input", "Range V"), )),
            "Reroute.002": ("NodeReroute", (6.37, 81.77), None, (("Input", "Group Input", "Range U"), )),
            "Reroute.003": ("NodeReroute", (-3.69, 30.44), None, (("Input", "Group Input", "Bias V"), )),
            "Reroute.004": ("NodeReroute", (-0.65, 50.67), None, (("Input", "Group Input", "Bias U"), )),
            "SP - Grid Coordinates.001": ("GeometryNodeGroup", (-182.46, -62.27), None, (("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "SP - Grid Coordinates.002": ("GeometryNodeGroup", (-187.59, -228.42), None, (("U Count", "Group.003", "V Count"), ("V Count", "Group.003", "U Count"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-17.35, -73.77), None, (("Vector", "SP - Grid Coordinates.001", "UV Map"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (-22.48, -239.93), None, (("Vector", "SP - Grid Coordinates.002", "UV Map"), )),
        }