from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOTangentCircles import PROTOTangentCircles
from nodebpy_lib.SPInterpolateContour import SPInterpolateContour


class PROTO(CustomGeometryGroup):
    _name = "PROTO"
    _tree_properties = {"default_group_node_width": 90, "node_tool_idname": "geometry.proto", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_interpolate_contour = SPInterpolateContour().props(width=443.24)
        with g.Frame():
            index = g.Index()
            boolean_math = g.Compare.integer.equal(index, 2).o.result | g.Compare.integer.equal(index, 3)
        (
            PROTOTangentCircles(Geometry=geometry, Input=boolean_math).props(width=443.24)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (454.95, -119.34), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (214.57, -29.92), "Frame", (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (211.8, -193.38), "Frame", (("A", "Index", "Index"), )),
            "Frame": ("NodeFrame", (1434.71, -844.41), None, ()),
            "Group Input": ("NodeGroupInput", (1935.34, -699.62), None, ()),
            "Group Output": ("NodeGroupOutput", (2702.48, -761.87), None, (("Geometry", "Group.010", "Mesh"), )),
            "Group.010": ("GeometryNodeGroup", (2216.08, -756.58), None, (("Geometry", "Group Input", "Geometry"), ("Input", "Boolean Math", "Boolean"), )),
            "Group.011": ("GeometryNodeGroup", (2378.67, -948.36), None, ()),
            "Index": ("GeometryNodeInputIndex", (30.36, -183.17), "Frame", ()),
        }