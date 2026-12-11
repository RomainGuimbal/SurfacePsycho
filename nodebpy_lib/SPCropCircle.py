import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCircleInfo import SPCircleInfo
from nodebpy_lib.utils.SPArcRangeProportion import SPArcRangeProportion


class SPCropCircle(CustomGeometryGroup):
    _name = "SP - Crop Circle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_crop_circle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("2 Points circles"):
            reroute = g.Reroute(input=geometry).props(width=19.0)
            domain_size = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            switch = g.Compare.integer.equal(domain_size.o.point_count, 2).o.result.switch.geometry(reroute, g.ExtrudeMesh.vertices(reroute, g.Compare.integer.equal(g.Index(), 1)))
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        sp_circle_info = SPCircleInfo(Input=reroute_1).props(width=218.21)
        reroute_2 = g.Reroute(input=end_2).props(width=19.0)
        reroute_3 = g.Reroute(input=end_1).props(width=19.0)
        with g.Frame():
            boolean_math = (g.Compare.float.equal(reroute_3, 1.0, 0.0).props(hide=True).o.result & g.Compare.float.equal(reroute_2, 1.0, 0.0).props(hide=True)).props(hide=True)
        sp_arc_range_proportion = SPArcRangeProportion(**{"End 1": reroute_3, "End 2": reroute_2, "Start Angle": 0.0}, Range=math.tau).props(width=230.81)
        rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=sp_arc_range_proportion).o.vector.euler_to_rotation())
        set_position = (
            (switch >> g.TransformGeometry(transform=sp_circle_info.o.scaled_basis, mode="Matrix")).props(width=140.0)
            >> g.SetPosition(position=rotate_vector.transform(sp_circle_info.o.scaled_basis))
        )
        with g.Frame():
            remove_named_attribute = ((set_position >> g.StoreNamedAttribute.point.integer(name="Type", value=2)).props(width=140.0) >> g.RemoveNamedAttribute(name="Endpoints")).props(width=170.0, warning_propagation="NONE")
        switch_1 = boolean_math.switch.geometry(remove_named_attribute, reroute_1)
        viewer = g.Viewer()
        viewer.items.geometry(switch_1, "Output")

        switch_1 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (202.47, -63.48), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (631.23, -356.53), None, ()),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (629.16, -500.96), None, (("Z", "Group", "Parameter (pseudo angle)"), )),
            "Compare": ("FunctionNodeCompare", (30.07, -39.16), "Frame.001", (("A", "Reroute.002", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (31.16, -73.27), "Frame.001", (("A", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (439.96, -36.25), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (194.99, -276.94), "Frame.002", (("A", "Index.003", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (277.05, -61.38), "Frame.002", (("Geometry", "Reroute.004", "Output"), )),
            "Euler to Rotation": ("FunctionNodeEulerToRotation", (788.32, -468.26), None, (("Euler", "Combine XYZ.001", "Vector"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (436.39, -209.51), "Frame.002", (("Mesh", "Reroute.004", "Output"), ("Selection", "Compare.004", "Result"), )),
            "Frame": ("NodeFrame", (1564.94, -292.88), None, ()),
            "Frame.001": ("NodeFrame", (1606.76, 122.88), None, ()),
            "Frame.002": ("NodeFrame", (-400.76, -341.96), None, ()),
            "Group": ("GeometryNodeGroup", (112.66, -36.45), None, (("End 1", "Reroute.002", "Output"), ("End 2", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-718.34, 35.87), None, ()),
            "Group Output": ("NodeGroupOutput", (2291.2, 1.11), None, (("Geometry", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (543.41, -67.81), None, (("Input", "Reroute", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (30.14, -323.86), "Frame.002", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (190.43, -63.18), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Reroute": ("NodeReroute", (375.85, -8.43), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (-184.87, 80.72), None, (("Input", "Group Input", "End 2"), )),
            "Reroute.002": ("NodeReroute", (-183.47, 104.49), None, (("Input", "Group Input", "End 1"), )),
            "Reroute.004": ("NodeReroute", (118.24, -194.45), "Frame.002", (("Input", "Group Input", "Geometry"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (943.24, -397.19), None, (("Rotation", "Euler to Rotation", "Rotation"), ("Vector", "Combine XYZ", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (1363.09, -197.4), None, (("Geometry", "Transform Geometry.001", "Geometry"), ("Position", "Transform Point", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (30.29, -50.31), "Frame", (("Geometry", "Set Position", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (2061.26, 79.68), None, (("False", "Remove Named Attribute", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (647.28, -87.41), "Frame.002", (("False", "Reroute.004", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Extrude Mesh", "Mesh"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1044.27, -110.06), None, (("Geometry", "Switch.002", "Output"), ("Transform", "Group.002", "Scaled Basis"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (1148.98, -373.84), None, (("Transform", "Group.002", "Scaled Basis"), ("Vector", "Rotate Vector", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (2222.56, 185.24), None, (("Output", "Switch", "Output"), )),
        }