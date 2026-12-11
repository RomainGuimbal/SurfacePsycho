from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDPROTOCurveNormal import OLDPROTOCurveNormal


class SPCurveNormalViewer(CustomGeometryGroup):
    _name = "SP - Curve Normal (viewer)"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_curve_normal_viewer_", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        outer_curve = tree.inputs.boolean("Outer Curve", True, structure_type="SINGLE", force_non_field=True)
        _compress = tree.inputs.boolean("Compress", False, structure_type="SINGLE", force_non_field=True)
        avoid_sharp_twist = tree.inputs.boolean("Avoid sharp twist", False)
        invert = tree.inputs.boolean("Invert", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        old_proto_curve_normal = OLDPROTOCurveNormal(Geometry=geometry, **{"Avoid sharp twist": avoid_sharp_twist}, Invert=invert).props(width=299.55)
        with g.Frame():
            reroute = g.Reroute(input=old_proto_curve_normal.o.geometry).props(width=19.0)
            value = g.Value(0.2)
            vector_math = old_proto_curve_normal.o.normal * value
            instance_on_points = g.InstanceOnPoints(points=reroute, instance=g.CurveLine().props(hide=True), rotation=g.AlignRotationToVector(vector=vector_math).props(hide=True), scale=value)
            set_spline_type = (
                g.SetPosition(geometry=reroute, offset=vector_math)
                >> g.MeshToCurve()
                >> g.SetSplineType.catmull_rom()
            )
            join_geometry = g.JoinGeometry((geometry, outer_curve.switch.geometry(true=set_spline_type), instance_on_points))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (622.95, -566.29), "Frame.001", (("Vector", "Vector Math.009", "Vector"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (618.6, -523.66), "Frame.001", ()),
            "Frame.001": ("NodeFrame", (4744.06, 407.65), None, ()),
            "Group Input": ("NodeGroupInput", (4016.95, 162.34), None, ()),
            "Group Output": ("NodeGroupOutput", (1188.22, -338.7), "Frame.001", (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (4284.62, 22.35), None, (("Avoid sharp twist", "Group Input", "Avoid sharp twist"), ("Geometry", "Group Input", "Geometry"), ("Invert", "Group Input", "Invert"), )),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (811.56, -425.05), "Frame.001", (("Instance", "Curve Line", "Curve"), ("Points", "Reroute.015", "Output"), ("Rotation", "Align Rotation to Vector", "Rotation"), ("Scale", "Value", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1003.0, -334.11), "Frame.001", (("Geometry", "Group Input.001", "Geometry"), ("Geometry", "Instance on Points", "Instances"), ("Geometry", "Switch.001", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (474.59, -175.47), "Frame.001", (("Mesh", "Set Position.001", "Geometry"), )),
            "Reroute.015": ("NodeReroute", (77.32, -339.39), "Frame.001", (("Input", "Group.001", "Geometry"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (313.58, -154.06), "Frame.001", (("Geometry", "Reroute.015", "Output"), ("Offset", "Vector Math.009", "Vector"), )),
            "Set Spline Type": ("GeometryNodeCurveSplineType", (635.61, -163.7), "Frame.001", (("Curve", "Mesh to Curve", "Curve"), )),
            "Switch.001": ("GeometryNodeSwitch", (816.61, -239.78), "Frame.001", (("Switch", "Group Input", "Outer Curve"), ("True", "Set Spline Type", "Curve"), )),
            "Value": ("ShaderNodeValue", (30.37, -677.04), "Frame.001", ()),
            "Vector Math.009": ("ShaderNodeVectorMath", (226.79, -491.01), "Frame.001", (("Scale", "Value", "Value"), ("Vector", "Group.001", "Normal"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (811.94, -29.94),
                "parent": "Frame.001",
                "links": [
                    ("Geometry", "Join Geometry", "Geometry"),
                ],
            },
        ]