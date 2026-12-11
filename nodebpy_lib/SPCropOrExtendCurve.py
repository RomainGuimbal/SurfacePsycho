from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropWireIntern import SPCropWireIntern
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPTensionGizmoALT import SPTensionGizmoALT


class SPCropOrExtendCurve(CustomGeometryGroup):
    _name = "SP - Crop or Extend Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_crop_or_extend_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(auto_knot_method, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebychev": 0})
        with g.Frame("Gizmos"):
            position = g.Position().props(mute=True)
            reroute = g.Reroute().props(width=19.0, mute=True)
            reroute_1 = g.Reroute(input=g.Reroute().props(width=19.0, mute=True).o.output).props(width=19.0, mute=True)
            reroute_2 = g.Reroute().props(width=19.0, mute=True)
            with g.Frame():
                position_1 = g.Position().props(mute=True)
                reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0, mute=True)
                domain_size = g.DomainSize(reroute_3).props(mute=True)
                reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0, mute=True)
                sample_index = g.SampleIndex.point.vector(reroute_4, position_1, (domain_size.o.point_count - 1).props(mute=True)).props(mute=True)
                sample_index_1 = g.SampleIndex.point.vector(reroute_4, position_1, (domain_size.o.point_count - 2).props(mute=True)).props(mute=True)
                vector_math = (((sample_index_1.o.value - sample_index).props(mute=True) * -1.0).props(mute=True) + sample_index).props(mute=True)
                _sp_tension_gizmo_alt = SPTensionGizmoALT(A=reroute_1, Position=sample_index, Sensitivity=reroute, **{"Pointing toward": vector_math}).props(mute=True)
            reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0, mute=True)
            sample_index_2 = g.SampleIndex.point.vector(reroute_5, position).props(mute=True)
            vector_math_1 = (g.SampleIndex.point.vector(reroute_5, position, 1).props(mute=True).o.value - sample_index_2).props(mute=True)
            _sp_tension_gizmo_alt_1 = SPTensionGizmoALT(A=g.Reroute().props(width=19.0, mute=True), Position=sample_index_2, Sensitivity=reroute, **{"Pointing toward": ((vector_math_1 * -1.0).props(mute=True) + sample_index_2).props(mute=True)}).props(mute=True)
        math_1 = (1.0 - g.Reroute(input=end_1).props(width=19.0)).props(label="invert", width=100.0, hide=True)
        separate_components = g.SeparateComponents(geometry).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume", "Instances"])
        sp_prepare_wire = SPPrepareWire(Wire=separate_components.o.mesh).props(width=200.0)
        sp_crop_wire_intern = SPCropWireIntern(Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Is Closed": sp_prepare_wire.o.is_closed, "End 1": math_1, "End 2": g.Reroute(input=end_2).props(width=19.0), "Auto Knot Method": menu_switch.o.output}).props(width=200.19)
        (
            SPPassTrough(Geom=sp_crop_wire_intern, All=geometry).props(width=175.44)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.2, -327.64), "Frame.002", (("Geometry", "Reroute.006", "Output"), )),
            "Frame": ("NodeFrame", (1147.52, -360.49), None, ()),
            "Frame.002": ("NodeFrame", (101.36, -613.09), "Frame", ()),
            "Group Input": ("NodeGroupInput", (225.45, 137.02), None, ()),
            "Group Output": ("NodeGroupOutput", (1979.18, 108.93), None, (("Geometry", "SP - Store Segment Knot.002", "Geom"), )),
            "Group.002": ("GeometryNodeGroup", (1414.55, -36.2), "Frame", (("A", "Reroute.011", "Output"), ("Pointing toward", "Vector Math.002", "Vector"), ("Position", "Sample Index.001", "Value"), ("Sensitivity", "Reroute.008", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1333.97, -30.18), "Frame.002", (("A", "Reroute.005", "Output"), ("Pointing toward", "Vector Math.005", "Vector"), ("Position", "Sample Index.004", "Value"), ("Sensitivity", "Reroute.008", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (1275.45, 6.61), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("End 1", "Math", "Value"), ("End 2", "Reroute.003", "Output"), ("Is Closed", "SP - Prepare Wire", "Is Closed"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment Index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (230.08, -278.13), "Frame.002", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (227.0, -429.3), "Frame.002", (("Value", "Domain Size", "Point Count"), )),
            "Math": ("ShaderNodeMath", (1101.11, 22.16), None, (("Value#1", "Reroute.007", "Output"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (793.03, -346.72), None, (("Menu", "Group Input", "Auto Knot Method"), )),
            "Position": ("GeometryNodeInputPosition", (401.02, -216.93), "Frame", ()),
            "Position.001": ("GeometryNodeInputPosition", (320.44, -210.91), "Frame.002", ()),
            "Reroute.002": ("NodeReroute", (577.59, -168.8), "Frame", (("Input", "Reroute.015", "Output"), )),
            "Reroute.003": ("NodeReroute", (1003.41, 51.72), None, (("Input", "Group Input", "End 2"), )),
            "Reroute.004": ("NodeReroute", (497.01, -162.78), "Frame.002", (("Input", "Reroute.006", "Output"), )),
            "Reroute.005": ("NodeReroute", (493.29, -657.74), "Frame", (("Input", "Reroute.010", "Output"), )),
            "Reroute.006": ("NodeReroute", (49.82, -176.48), "Frame.002", (("Input", "Reroute.015", "Output"), )),
            "Reroute.007": ("NodeReroute", (1007.63, 77.78), None, (("Input", "Group Input", "End 1"), )),
            "Reroute.008": ("NodeReroute", (185.31, -360.45), "Frame", ()),
            "Reroute.010": ("NodeReroute", (222.53, -466.63), "Frame", ()),
            "Reroute.011": ("NodeReroute", (174.24, -262.85), "Frame", ()),
            "Reroute.015": ("NodeReroute", (35.21, -147.86), "Frame", ()),
            "SP - Prepare Wire": ("GeometryNodeGroup", (779.36, -24.92), None, (("Wire", "Separate Components", "Mesh"), )),
            "SP - Store Segment Knot.002": ("GeometryNodeGroup", (1674.28, 210.1), None, (("All", "Group Input", "Geometry"), ("Geom", "Group.011", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (636.8, -95.53), "Frame", (("Geometry", "Reroute.002", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (630.54, -316.97), "Frame", (("Geometry", "Reroute.002", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (556.23, -89.51), "Frame.002", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (549.96, -310.95), "Frame.002", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.002", "Value"), ("Value", "Position.001", "Position"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (507.02, 26.11), None, (("Geometry", "Group Input", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (837.24, -390.0), "Frame", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1024.02, -331.17), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1229.57, -277.34), "Frame", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (756.66, -383.97), "Frame.002", (("Vector", "Sample Index.005", "Value"), ("Vector#1", "Sample Index.004", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (943.45, -325.14), "Frame.002", (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1148.99, -271.32), "Frame.002", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Sample Index.004", "Value"), )),
        }