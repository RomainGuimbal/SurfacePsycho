from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPOffsetPointsOnSurface import SPOffsetPointsOnSurface
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives


class SPOffsetSegmentOnSurfaceIntern(CustomGeometryGroup):
    _name = "SP - Offset Segment on Surface [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        segment_info = tree.inputs.bundle("Segment Info")
        distance = tree.inputs.float("Distance", 0.04000002, min_value=-10_000.0, max_value=10_000.0)
        _degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        geom_info = tree.inputs.bundle("Geom Info")
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -5, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        offset_samples = tree.outputs.geometry("Offset Samples")

        with g.Frame("Compute sample uv position + tangent"):
            separate_bundle = g.SeparateBundle(segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            resolution = separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            integer_math = (resolution.output + 1).props(hide=True)
            math_1 = (g.Index().props(hide=True).o.index / (integer_math - 1).props(hide=True)).props(width=100.0, hide=True)
            mesh_line = g.MeshLine(integer_math).props(hide=True)
            sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_cp, "Parameter Support": mesh_line}, Parameter=math_1, **{"Segment Info": segment_info}).props(width=310.16)
            set_position = g.SetPosition(geometry=mesh_line, position=sp_segment_derivatives.o.position).props(hide_inputs=["Selection", "Offset"])
        separate_bundle_1 = g.SeparateBundle(geom_info, define_signature=True)
        grid = separate_bundle_1.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        sp_offset_points_on_surface = SPOffsetPointsOnSurface(Tolerence=tolerence_exponent, Iterations=iterations, **{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "To Project": set_position, "Initial Guess UV": sp_segment_derivatives.o.position, "Sample UV Tangent": sp_segment_derivatives.o.velocity, "Sample Distance Constraint": g.Reroute(input=distance).props(width=19.0)}).props(width=240.0)
        set_position_1 = g.SetPosition(geometry=set_position, position=sp_offset_points_on_surface.o.uv_position).props(width=155.97, hide_inputs=["Selection", "Offset"])

        set_position_1 >> offset_samples

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-797.82, -278.44), None, ()),
            "Group": ("GeometryNodeGroup", (756.49, -95.17), "Frame", (("Control Geom", "Group Input", "Segment CP"), ("Parameter", "Math.018", "Value"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-1063.81, -603.01), None, ()),
            "Group Output": ("NodeGroupOutput", (1457.72, -313.71), None, (("Offset Samples", "Set Position.002", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (928.32, -614.04), None, (("Control Grid", "Separate Bundle.002", "Grid"), ("Initial Guess UV", "Group", "Position"), ("Iterations", "Group Input", "Iterations"), ("Sample Distance Constraint", "Reroute.024", "Output"), ("Sample UV Tangent", "Group", "Velocity"), ("To Project", "Set Position", "Geometry"), ("Tolerence", "Group Input", "Tolerence Exponent"), ("U Count", "Separate Bundle.002", "U Count"), ("V Count", "Separate Bundle.002", "V Count"), )),
            "Index.005": ("GeometryNodeInputIndex", (417.08, -276.58), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (219.95, -209.16), "Frame", (("Value", "Separate Bundle", "Resolution"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (416.49, -317.99), "Frame", (("Value", "Integer Math", "Value"), )),
            "Math.018": ("ShaderNodeMath", (599.36, -295.96), "Frame", (("Value", "Index.005", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (520.42, -63.16), "Frame", (("Count", "Integer Math", "Value"), )),
            "Reroute.024": ("NodeReroute", (473.03, -692.0), None, (("Input", "Group Input", "Distance"), )),
            "Separate Bundle": ("NodeSeparateBundle", (29.95, -179.62), "Frame", (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (165.06, -765.92), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (1111.5, -35.8), "Frame", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Group", "Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1270.19, -323.49), None, (("Geometry", "Set Position", "Geometry"), ("Position", "Group.007", "UV Position"), )),
        }