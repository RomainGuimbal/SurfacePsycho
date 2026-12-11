import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed


class SPAdjustRevolutionSweepAngle(CustomGeometryGroup):
    _name = "SP - Adjust Revolution Sweep Angle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_adjust_revolution_sweep_angle", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        sweep_angle = tree.inputs.float("Sweep Angle", math.tau, min_value=-math.tau, max_value=math.tau, subtype="ANGLE")
        clamped = tree.inputs.boolean("Clamped", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").props(width=117.49).o.attribute)
            separate_geometry_1 = (
                (g.MeshToCurve(separate_geometry.o.inverted).props(hide=True) >> g.CurveToMesh()).props(hide=True)
                >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(g.Index(), 0))
            )
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": separate_geometry_1.o.inverted}).props(width=210.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": separate_geometry_1.o.inverted}, Clamped=clamped, **{"On Closed Wire": sp_is_wire_closed}).props(width=210.0)
            separate_bundle = g.SeparateBundle(sp_segment_info)
            separate_bundle.items.integer("Type")
            separate_bundle.items.integer("Point Count")
            separate_bundle.items.integer("Degree")
            separate_bundle.items.geometry("Knot Support")
            separate_bundle.items.float("Knot")
            separate_bundle.items.float("Unique Knot")
            separate_bundle.items.integer("Multiplicity")
            separate_bundle.items.matrix("Scaled Basis")
            min_parameter = separate_bundle.items.float("Min Parameter")
            max_parameter = separate_bundle.items.float("Max Parameter")
            separate_bundle.items.boolean("Rational")
            separate_bundle.items.boolean("Clamped")
            separate_bundle.items.boolean("Cyclic")
        reroute = g.Reroute(input=geometry).props(width=19.0)
        store_named_attribute = (((SPGridMesh() >> g.TransformGeometry(translation=g.CombineXYZ(y=min_parameter.output), scale=g.CombineXYZ(x=sweep_angle, y=max_parameter.output - min_parameter.output))).props(width=140.0) >> g.DeleteGeometry.only_faces(domain="FACE") >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
        (
            g.Compare.float.equal(sweep_angle, math.tau, 0.0).props(hide=True).o.result.switch.geometry(SPPassTrough(Geom=g.JoinGeometry((reroute, store_named_attribute)), All=reroute), reroute).props(label="Skip")
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (1108.88, -300.6), None, (("X", "Group Input", "Sweep Angle"), ("Y", "Math", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (894.48, -147.62), None, (("Y", "Separate Bundle.001", "Min Parameter"), )),
            "Compare": ("FunctionNodeCompare", (2313.75, 157.23), None, (("A", "Group Input", "Sweep Angle"), )),
            "Compare.002": ("FunctionNodeCompare", (369.05, -377.37), "Frame", (("A", "Index", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (346.65, -315.75), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1516.54, -67.96), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Frame": ("NodeFrame", (-734.29, -309.71), None, ()),
            "Group Input": ("NodeGroupInput", (-955.75, 6.53), None, ()),
            "Group Output": ("NodeGroupOutput", (2734.94, 79.97), None, (("Geometry", "Switch", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (209.25, -437.22), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2117.45, -60.79), None, (("Geometry", "Reroute.001", "Output"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (893.4, -406.73), None, (("Value", "Separate Bundle.001", "Max Parameter"), ("Value#1", "Separate Bundle.001", "Min Parameter"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (336.73, -266.07), "Frame", (("Mesh", "Separate Geometry", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (29.99, -243.98), "Frame", ()),
            "Reroute.001": ("NodeReroute", (1982.55, -31.28), None, (("Input", "Group Input", "Geometry"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (1098.39, -63.71), None, ()),
            "SP - Pass Trough": ("GeometryNodeGroup", (2307.66, 107.19), None, (("All", "Reroute.001", "Output"), ("Geom", "Join Geometry", "Geometry"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (1035.76, -30.44), "Frame", (("Clamped", "Group Input", "Clamped"), ("On Closed Wire", "SP - Segment Info.001", "Is Closed"), ("Segment CP", "Separate Geometry.001", "Inverted"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (771.33, -423.58), "Frame", (("Wire Control Geom", "Separate Geometry.001", "Inverted"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (1300.28, -122.26), "Frame", (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (184.18, -254.66), "Frame", (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (569.08, -298.48), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Selection", "Compare.002", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1679.72, -67.96), None, (("Geometry", "Delete Geometry", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1842.9, -67.96), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (2554.18, 102.26), None, (("False", "SP - Pass Trough", "Geom"), ("Switch", "Compare", "Result"), ("True", "Reroute.001", "Output"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1353.36, -67.96), None, (("Geometry", "SP - Grid Mesh", "Mesh"), ("Scale", "Combine XYZ", "Vector"), ("Translation", "Combine XYZ.001", "Vector"), )),
        }