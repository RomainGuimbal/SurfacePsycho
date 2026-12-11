from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOSingleKnotInsertionOnNURBSSegment import PROTOSingleKnotInsertionOnNURBSSegment
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot


class SPInsertKnotInNURBSSegment(CustomGeometryGroup):
    _name = "SP - Insert Knot in NURBS Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_insert_knot_in_nurbs_segment", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.geometry("Segment")
        new_knot = tree.inputs.float("New Knot", 0.5, min_value=0.0, max_value=1.0)
        clamped = tree.inputs.boolean("Clamped", True, structure_type="SINGLE", force_non_field=True)
        periodic = tree.inputs.boolean("Periodic", False, structure_type="SINGLE", force_non_field=True)
        menu = tree.inputs.menu("Menu", "Uniform", optional_label=True)
        geometry = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(segment))
        with g.Frame():
            math_1 = g.Math.snap(g.SampleIndex.point.float(segment, g.NamedAttribute.float("Degree").o.attribute), 0.1)
            sample_index = g.SampleIndex.point.integer(segment, g.NamedAttribute.integer("Degree").o.attribute)
            switch = (sample_index < 1).switch.integer(sample_index, g.FloatToInteger(float=math_1.o.value * 10.0, rounding_mode="FLOOR"))
        sp_prepare_knot = SPPrepareKnot(**{"Segment CP": curve_to_mesh}, Count=domain_size.o.point_count, Degree=switch, Clamped=clamped, Cyclic=periodic, **{"Auto Knot Method": g.MenuSwitch.integer(menu, {"Uniform": 0, "Chord-Length": 1, "Centripetal": 2}).o.output}).props(width=275.85)
        proto_single_knot_insertion_on_nurbs_segment = PROTOSingleKnotInsertionOnNURBSSegment(**{"Control Geom": curve_to_mesh}, Degree=switch, Knot=sp_prepare_knot.o.knot, **{"New Knot": new_knot}).props(width=362.79)
        domain_size_1 = g.DomainSize(proto_single_knot_insertion_on_nurbs_segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        _sp_prepare_knot_1 = SPPrepareKnot(**{"Segment CP": proto_single_knot_insertion_on_nurbs_segment}, Count=domain_size_1.o.point_count, Degree=switch, Clamped=clamped, Cyclic=periodic).props(width=275.85)
        viewer = g.Viewer()
        viewer.items.geometry(proto_single_knot_insertion_on_nurbs_segment, "Geometry")
        viewer.items.float(name="Value")

        proto_single_knot_insertion_on_nurbs_segment >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (423.18, -51.39), "Frame", (("A", "Sample Index.002", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1081.1, -122.17), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1092.31, -284.75), None, (("Geometry", "Group Input", "Segment"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (2379.3, -680.99), None, (("Geometry", "Group.006", "Geometry"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (792.23, -275.05), "Frame", (("Float", "Math.002", "Value"), )),
            "Frame": ("NodeFrame", (487.06, -739.59), None, ()),
            "Group Input": ("NodeGroupInput", (384.64, -405.95), None, ()),
            "Group Output": ("NodeGroupOutput", (2906.56, -349.7), None, (("Geometry", "Group.006", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (1469.01, -117.48), None, (("Auto Knot Method", "Menu Switch", "Output"), ("Clamped", "Group Input", "Clamped"), ("Count", "Domain Size", "Point Count"), ("Cyclic", "Group Input", "Periodic"), ("Degree", "Switch", "Output"), ("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group.004": ("GeometryNodeGroup", (2568.09, -517.24), None, (("Clamped", "Group Input", "Clamped"), ("Count", "Domain Size.001", "Point Count"), ("Cyclic", "Group Input", "Periodic"), ("Degree", "Switch", "Output"), ("Segment CP", "Group.006", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (1942.22, -346.56), None, (("Control Geom", "Curve to Mesh", "Mesh"), ("Degree", "Switch", "Output"), ("Knot", "Group.003", "Knot"), ("New Knot", "Group Input", "New Knot"), )),
            "Math.002": ("ShaderNodeMath", (615.19, -271.32), "Frame", (("Value", "Math.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (440.86, -275.82), "Frame", (("Value", "Sample Index.001", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (767.3, -476.81), None, (("Menu", "Group Input", "Menu"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (919.17, -132.67), None, (("Mesh", "Group Input", "Segment"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.35, -308.93), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (31.85, -96.55), "Frame", ()),
            "Sample Index.001": ("GeometryNodeSampleIndex", (250.25, -242.62), "Frame", (("Geometry", "Group Input", "Segment"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (251.74, -30.25), "Frame", (("Geometry", "Group Input", "Segment"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (993.93, -138.11), "Frame", (("False", "Sample Index.002", "Value"), ("Switch", "Compare", "Result"), ("True", "Float to Integer", "Integer"), )),
            "Viewer": ("GeometryNodeViewer", (2327.44, -244.47), None, (("Geometry", "Group.006", "Geometry"), )),
        }