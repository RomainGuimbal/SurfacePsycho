from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPExtrudeCompound import SPExtrudeCompound
from nodebpy_lib.SPInsetIsh import SPInsetIsh
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPAutoCloseWire import SPAutoCloseWire
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed


class SPFrameCompound(CustomGeometryGroup):
    _name = "SP - Frame Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_frame_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        offset = tree.inputs.float("Offset", 0.1, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        thickness = tree.inputs.float("Thickness", 0.1, min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        attribute_statistic = g.AttributeStatistic.point.vector(geometry, attribute=g.Position()).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        with g.Frame():
            vector_math = attribute_statistic.o.mean + g.CombineXYZ(z=offset)
            _linear_gizmo = g.LinearGizmo(value=(offset,), position=vector_math, color_id="Z", draw_style="BOX")
            _linear_gizmo_1 = g.LinearGizmo(value=(thickness,), position=vector_math, direction=(1.0, 0.0, 0.0), color_id="X", draw_style="BOX")
            _linear_gizmo_2 = g.LinearGizmo(value=(thickness, offset), position=vector_math, direction=(0.0, 1.0, 0.0), color_id="SECONDARY", draw_style="BOX")
        transform_geometry = (g.TransformGeometry(geometry=geometry, translation=(0.0, 0.0, 0.0) - attribute_statistic.o.mean, scale=(1.0, 1.0, 0.0)).props(width=140.0) >> g.TransformGeometry(translation=attribute_statistic.o.mean, scale=(1.0, 1.0, 0.0))).props(width=140.0)
        with g.Frame("NOT MULTI WIRE COMPATIBLE (put inside)"):
            curve_to_mesh = transform_geometry >> g.MeshToCurve() >> g.CurveToMesh()
            switch = SPIsWireClosed(**{"Wire Control Geom": curve_to_mesh}).o.is_closed.switch.geometry(SPAutoCloseWire(Wires=curve_to_mesh).props(width=208.0), curve_to_mesh).props(hide=True)
        join_geometry = g.JoinGeometry((switch, SPInsetIsh(_named_links=[("Input", switch), ("Input", thickness)])))
        (
            SPExtrudeCompound(Geometry=MaterialPassThrough(**{"Geom To paint": join_geometry}).props(width=236.83), **{"Exrude Self": True}, Offset=offset).props(width=185.29)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (-277.09, 258.04), None, (("Attribute", "Position", "Position"), ("Geometry", "Group Input", "Geometry"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (30.03, -175.24), "Frame", (("Z", "Group Input", "Offset"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (197.49, -123.48), "Frame.003", (("Curve", "Mesh to Curve", "Curve"), )),
            "Frame": ("NodeFrame", (285.88, -272.12), None, ()),
            "Frame.003": ("NodeFrame", (612.53, 412.45), None, ()),
            "Group": ("GeometryNodeGroup", (409.35, -35.93), "Frame.003", (("Wires", "Curve to Mesh", "Mesh"), )),
            "Group Input": ("NodeGroupInput", (-715.44, -151.88), None, ()),
            "Group Output": ("NodeGroupOutput", (2502.25, -123.41), None, (("Geometry", "SP - Local to Global.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1515.87, 158.15), None, (("Input", "Switch.002", "Output"), ("Input#1", "Group Input", "Thickness"), )),
            "Group.015": ("GeometryNodeGroup", (405.56, -198.63), "Frame.003", (("Wire Control Geom", "Curve to Mesh", "Mesh"), )),
            "Group.027": ("GeometryNodeGroup", (1912.66, 250.53), None, (("Geom To paint", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1717.39, 251.02), None, (("Geometry", "Group.001", "Mesh"), ("Geometry", "Switch.002", "Output"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (496.74, -30.02), "Frame", (("Position", "Vector Math.001", "Vector"), ("Value", "Group Input", "Offset"), )),
            "Linear Gizmo.001": ("GeometryNodeGizmoLinear", (497.81, -269.33), "Frame", (("Position", "Vector Math.001", "Vector"), ("Value", "Group Input", "Thickness"), )),
            "Linear Gizmo.002": ("GeometryNodeGizmoLinear", (501.87, -506.11), "Frame", (("Position", "Vector Math.001", "Vector"), ("Value", "Group Input", "Offset"), ("Value", "Group Input", "Thickness"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (29.97, -128.36), "Frame.003", (("Mesh", "Transform Geometry.001", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (-497.41, 179.17), None, ()),
            "SP - Local to Global.001": ("GeometryNodeGroup", (2239.44, -45.23), None, (("Geometry", "Group.027", "Output"), ("Offset", "Group Input", "Offset"), )),
            "Switch.002": ("GeometryNodeSwitch", (677.44, -147.82), "Frame.003", (("False", "Group", "Wires"), ("Switch", "Group.015", "Is Closed"), ("True", "Curve to Mesh", "Mesh"), )),
            "Transform Geometry": ("GeometryNodeTransform", (200.56, 308.68), None, (("Geometry", "Group Input", "Geometry"), ("Translation", "Vector Math", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (411.6, 376.7), None, (("Geometry", "Transform Geometry", "Geometry"), ("Translation", "Attribute Statistic", "Mean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-20.5, 350.04), None, (("Vector#1", "Attribute Statistic", "Mean"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (216.29, -149.01), "Frame", (("Vector", "Attribute Statistic", "Mean"), ("Vector#1", "Combine XYZ", "Vector"), )),
        }