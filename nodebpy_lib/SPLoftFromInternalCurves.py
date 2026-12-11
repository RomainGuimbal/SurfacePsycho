from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform


class SPLoftFromInternalCurves(CustomGeometryGroup):
    _name = "SP - Loft from Internal Curves"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_loft_from_internal_curves", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        curve_degree = tree.inputs.integer("Curve Degree", 3, min_value=1, max_value=100000)
        material = tree.inputs.material("Material", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry=geometry, component="CURVE")
        integer_math = curve_degree + 1
        sample_index = g.SampleIndex.point.vector(g.ResampleCurve(curve=geometry, count=integer_math, keep_last_segment=False), g.Position(), g.Index())
        set_position = (
            g.Grid(vertices_x=domain_size.o.spline_count, vertices_y=integer_math)
            >> g.SetShadeSmooth.face()
            >> g.SetPosition(position=sample_index)
        )
        (
            SPInterpolateBezierPatchUniform(Geometry=set_position, **{"U Count": integer_math, "V Count": domain_size.o.spline_count}).props(width=212.4)
            >> g.SetMaterial(material=material)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-43.93, -75.29), None, (("Geometry", "Group Input", "Geometry"), )),
            "Grid": ("GeometryNodeMeshGrid", (223.3, -49.66), None, (("Vertices X", "Domain Size", "Spline Count"), ("Vertices Y", "Integer Math", "Value"), )),
            "Group Input": ("NodeGroupInput", (-509.13, 119.35), None, ()),
            "Group Output": ("NodeGroupOutput", (1410.73, 185.04), None, (("Geometry", "Set Material", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (871.18, 203.17), None, (("Geometry", "Set Position", "Geometry"), ("U Count", "Integer Math", "Value"), ("V Count", "Domain Size", "Spline Count"), )),
            "Index": ("GeometryNodeInputIndex", (223.51, 37.97), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-39.98, 85.88), None, (("Value", "Group Input", "Curve Degree"), )),
            "Position": ("GeometryNodeInputPosition", (224.43, 101.17), None, ()),
            "Resample Curve": ("GeometryNodeResampleCurve", (217.65, 266.54), None, (("Count", "Integer Math", "Value"), ("Curve", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (410.68, 256.38), None, (("Geometry", "Resample Curve", "Curve"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Set Material": ("GeometryNodeSetMaterial", (1164.77, 158.23), None, (("Geometry", "Group.001", "Geometry"), ("Material", "Group Input", "Material"), )),
            "Set Position": ("GeometryNodeSetPosition", (625.11, 195.39), None, (("Geometry", "Set Shade Smooth", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (394.76, -37.44), None, (("Mesh", "Grid", "Mesh"), )),
        }