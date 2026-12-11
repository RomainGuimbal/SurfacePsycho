from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNumbering import SPNumbering
from nodebpy_lib.SPPatchControlGeomViewer import SPPatchControlGeomViewer


class SPBezierPatchViewers(CustomGeometryGroup):
    _name = "SP - Bezier Patch Viewers"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_bezier_patch_viewers", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        enable_control_polygon = tree.inputs.boolean("Enable Control Polygon", False)
        enable_uv_contour_combs = tree.inputs.boolean("Enable UV Contour Combs", False, structure_type="SINGLE", force_non_field=True)
        control_grid = tree.inputs.geometry("Control Grid")
        trim_contour_cvs = tree.inputs.geometry("Trim Contour CVs")
        has_trim = tree.inputs.boolean("Has Trim", False)
        uv_meshed_contour = tree.inputs.geometry("UV Meshed Contour")
        uv_contour_combs = tree.inputs.geometry("UV Contour Combs")
        inherited_viewers = tree.inputs.geometry("Inherited Viewers")
        u_count = tree.inputs.integer("U Count", 0, description="Which element to retrieve a value from on the geometry")
        segment_index = tree.inputs.boolean("Segment Index", False, structure_type="SINGLE", force_non_field=True)
        visual_segment_midpoints_uv = tree.inputs.geometry("Visual Segment Midpoints UV", description="Points to instance on")
        visual_segment_midpoints_3d = tree.inputs.geometry("Visual Segment Midpoints 3D", description="Points to instance on")
        geometry = tree.outputs.geometry("Geometry")

        boolean_math = (enable_control_polygon | enable_uv_contour_combs).props(hide=True)
        boolean_math_1 = (enable_control_polygon & (has_trim & segment_index).props(width=100.0, hide=True)).props(width=100.0, hide=True)
        compare = (g.DomainSize(geometry=inherited_viewers, component="INSTANCES").o.instance_count > 0).props(hide=True)
        sp_patch_control_geom_viewer = SPPatchControlGeomViewer(**{"Enable Control Polygon": enable_control_polygon, "Control Grid": control_grid, "Trim Contour": trim_contour_cvs, "Has Trim": has_trim, "UV Meshed Contour": uv_meshed_contour, "Enable UV Contour Combs": enable_uv_contour_combs, "UV Contour Combs": uv_contour_combs, "U Count": u_count}).props(width=279.74)
        sp_numbering = SPNumbering(Enable=boolean_math_1, All=trim_contour_cvs, Points=visual_segment_midpoints_uv, Scale=0.06).props(label="Numbering UV", width=244.75)
        with g.Frame():
            position = g.Position()
            reroute = g.Reroute(input=control_grid).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute, position)
            vector_math = (g.SampleIndex.point.vector(reroute, position, 1).o.value - sample_index).props(hide=True)
            vector_math_1 = (g.SampleIndex.point.vector(reroute, position, u_count).o.value - sample_index).props(hide=True)
            vector_math_2 = vector_math.normalize().props(hide=True).cross(vector_math_1.normalize().props(hide=True)).props(hide=True)
            axes_to_rotation = g.AxesToRotation(primary_axis=vector_math, secondary_axis=vector_math_2, primary="X", secondary="Z")
        sp_numbering_1 = SPNumbering(Enable=segment_index, All=control_grid, Points=visual_segment_midpoints_3d, Scale=0.03, **{"Z Offset": 0.002}, Rotation=axes_to_rotation, **{"Y Offset factor": 0.05}).props(width=244.75)
        join_geometry = g.JoinGeometry((boolean_math.switch.geometry(true=g.GeometryToInstance(sp_patch_control_geom_viewer)), compare.switch.geometry(true=inherited_viewers), sp_numbering, sp_numbering_1))
        store_named_attribute = (g.GeometryToInstance(g.SetGeometryName(geometry=join_geometry, name="Viewers")) >> g.StoreNamedAttribute.instance.boolean(name="Viewers", value=True)).props(width=140.0)
        (
            (boolean_math | (segment_index | compare).props(hide=True)).props(hide=True).switch.geometry(true=store_named_attribute)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Axes to Rotation": ("FunctionNodeAxesToRotation", (930.99, -105.02), "Frame", (("Primary Axis", "Vector Math.001", "Vector"), ("Secondary Axis", "Vector Math.003", "Vector"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (-138.42, 225.46), None, (("Boolean", "Group Input", "Enable Control Polygon"), ("Boolean#1", "Group Input", "Enable UV Contour Combs"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (301.84, 284.44), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-380.69, -452.36), None, (("Boolean", "Group Input", "Enable Control Polygon"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (-510.62, -456.53), None, (("Boolean", "Group Input", "Has Trim"), ("Boolean#1", "Group Input", "Segment Index"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (144.24, -94.41), None, (("Boolean", "Group Input", "Segment Index"), ("Boolean#1", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (-79.9, -304.8), None, (("A", "Domain Size", "Instance Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-78.46, -184.93), None, (("Geometry", "Group Input", "Inherited Viewers"), )),
            "Frame": ("NodeFrame", (-855.0, -712.18), None, ()),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (161.49, 96.29), None, (("Geometry", "Group.001", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (1402.19, -82.67), None, (("Geometry", "Set Geometry Name", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-982.98, 75.9), None, ()),
            "Group Output": ("NodeGroupOutput", (2003.49, -70.56), None, (("Geometry", "Switch.002", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-201.36, 165.24), None, (("Control Grid", "Group Input", "Control Grid"), ("Enable Control Polygon", "Group Input", "Enable Control Polygon"), ("Enable UV Contour Combs", "Group Input", "Enable UV Contour Combs"), ("Has Trim", "Group Input", "Has Trim"), ("Trim Contour", "Group Input", "Trim Contour CVs"), ("U Count", "Group Input", "U Count"), ("UV Contour Combs", "Group Input", "UV Contour Combs"), ("UV Meshed Contour", "Group Input", "UV Meshed Contour"), )),
            "Group.005": ("GeometryNodeGroup", (344.58, -635.01), None, (("All", "Group Input", "Control Grid"), ("Enable", "Group Input", "Segment Index"), ("Points", "Group Input", "Visual Segment Midpoints 3D"), ("Rotation", "Axes to Rotation", "Rotation"), )),
            "Group.006": ("GeometryNodeGroup", (-132.55, -384.66), None, (("All", "Group Input", "Trim Contour CVs"), ("Enable", "Boolean Math.002", "Boolean"), ("Points", "Group Input", "Visual Segment Midpoints UV"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (1073.1, -92.38), None, (("Geometry", "Group.005", "Output"), ("Geometry", "Group.006", "Output"), ("Geometry", "Switch", "Output"), ("Geometry", "Switch.001", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (30.03, -229.54), "Frame", ()),
            "Reroute": ("NodeReroute", (175.44, -94.09), "Frame", (("Input", "Group Input", "Control Grid"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (229.31, -484.02), "Frame", (("Geometry", "Reroute", "Output"), ("Index", "Group Input", "U Count"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (221.57, -49.99), "Frame", (("Geometry", "Reroute", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (221.57, -260.31), "Frame", (("Geometry", "Reroute", "Output"), ("Value", "Position.002", "Position"), )),
            "Set Geometry Name": ("GeometryNodeSetGeometryName", (1238.19, -85.97), None, (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1579.23, -79.99), None, (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Switch": ("GeometryNodeSwitch", (153.34, -137.74), None, (("Switch", "Compare", "Result"), ("True", "Group Input", "Inherited Viewers"), )),
            "Switch.001": ("GeometryNodeSwitch", (346.23, 189.75), None, (("Switch", "Boolean Math", "Boolean"), ("True", "Geometry to Instance.001", "Instances"), )),
            "Switch.002": ("GeometryNodeSwitch", (1747.96, 5.99), None, (("Switch", "Boolean Math.001", "Boolean"), ("True", "Store Named Attribute", "Geometry"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (401.79, -208.69), "Frame", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (402.36, -243.76), "Frame", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (741.06, -231.07), "Frame", (("Vector", "Vector Math.006", "Vector"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (574.35, -207.85), "Frame", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (575.46, -243.59), "Frame", (("Vector", "Vector Math.002", "Vector"), )),
        }