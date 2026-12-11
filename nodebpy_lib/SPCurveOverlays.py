from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNumbering import SPNumbering


class SPCurveOverlays(CustomGeometryGroup):
    _name = "SP - Curve Overlays"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_curve_overlays", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_polygon = tree.inputs.boolean("Control polygon", True, structure_type="SINGLE", force_non_field=True)
        control_polygon_1 = tree.inputs.geometry("Control polygon", description="Geometry to sample a value on")
        combs = tree.inputs.geometry("Combs", description="Geometry to override the name of")
        combs_1 = tree.inputs.boolean("Combs", False, structure_type="SINGLE", force_non_field=True)
        inherited_viewers = tree.inputs.geometry("Inherited Viewers", description="Geometry to split into separate components")
        segment_indices = tree.inputs.boolean("Segment Indices", False, structure_type="SINGLE", force_non_field=True)
        bundle = tree.inputs.bundle("Bundle")
        instances = tree.outputs.geometry("Instances")

        boolean_math = control_polygon | combs_1 | (g.DomainSize(geometry=inherited_viewers, component="INSTANCES").o.instance_count > 0)
        separate_bundle = g.SeparateBundle(bundle)
        segment_attributes_support = separate_bundle.items.geometry("Segment Attributes Support", structure_type="SINGLE")
        separate_bundle.items.integer("Type", structure_type="FIELD")
        separate_bundle.items.integer("Point Count", structure_type="FIELD")
        separate_bundle.items.integer("Degree", structure_type="FIELD")
        separate_bundle.items.boolean("Cyclic", structure_type="FIELD")
        visual_midpoints = separate_bundle.items.vector("Visual Midpoints", structure_type="FIELD")
        with g.Frame("Combs"):
            switch = combs_1.switch.geometry(true=g.GeometryToInstance(g.SetGeometryName(geometry=combs, name="Combs")))
        sp_numbering = SPNumbering(Enable=segment_indices, All=control_polygon_1, Points=segment_attributes_support.output >> g.SetPosition(position=visual_midpoints.output), Scale=0.04).props(width=180.0)
        with g.Frame("Control polygon"):
            switch_1 = control_polygon.switch.geometry(true=control_polygon_1)
            set_geometry_name = g.SetGeometryName(geometry=g.JoinGeometry((switch_1, g.MeshToPoints(mesh=switch_1, radius=0.0))), name="Control Geom")
            geometry_to_instance = g.GeometryToInstance(set_geometry_name)
        set_geometry_name_1 = g.SetGeometryName(geometry=g.JoinGeometry((geometry_to_instance, switch, inherited_viewers, sp_numbering)), name="Viewers")
        store_named_attribute = (g.GeometryToInstance(set_geometry_name_1) >> g.StoreNamedAttribute.instance.boolean(name="Viewers", value=True)).props(width=140.0)
        (
            (boolean_math | segment_indices).switch.geometry(true=store_named_attribute)
            >> instances
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (931.16, 376.3), None, (("Boolean", "Group Input", "Control polygon"), ("Boolean#1", "Group Input", "Combs#1"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (924.35, 177.74), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1089.66, 131.96), None, (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Group Input", "Segment Indices"), )),
            "Compare": ("FunctionNodeCompare", (98.12, -221.08), None, (("A", "Domain Size", "Instance Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-78.19, -256.01), None, (("Geometry", "Group Input", "Inherited Viewers"), )),
            "Frame": ("NodeFrame", (-40.24, 66.21), None, ()),
            "Frame.001": ("NodeFrame", (-139.24, 399.21), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (558.35, -127.62), "Frame.001", (("Geometry", "Set Geometry Name", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (195.84, -59.46), "Frame", (("Geometry", "Set Geometry Name.001", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (992.63, -111.77), None, (("Geometry", "Set Geometry Name.002", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (-123.5, -390.28), None, (("All", "Group Input", "Control polygon#1"), ("Enable", "Group Input", "Segment Indices"), ("Points", "Set Position", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-713.94, -45.73), None, ()),
            "Group Output": ("NodeGroupOutput", (1575.83, -47.35), None, (("Instances", "Switch.002", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (679.67, -122.27), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry", "Group", "Output"), ("Geometry", "Group Input", "Inherited Viewers"), ("Geometry", "Switch", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (359.34, -36.1), "Frame.001", (("Geometry", "Mesh to Points", "Points"), ("Geometry", "Switch.001", "Output"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (198.53, -122.96), "Frame.001", (("Mesh", "Switch.001", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-494.98, -418.83), None, (("Bundle", "Group Input", "Bundle"), )),
            "Set Geometry Name": ("GeometryNodeSetGeometryName", (379.23, -154.09), "Frame.001", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Set Geometry Name.001": ("GeometryNodeSetGeometryName", (30.34, -58.67), "Frame", (("Geometry", "Group Input", "Combs"), )),
            "Set Geometry Name.002": ("GeometryNodeSetGeometryName", (840.1, -112.22), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (-312.59, -457.12), None, (("Geometry", "Separate Bundle", "Segment Attributes Support"), ("Position", "Separate Bundle", "Visual Midpoints"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1169.96, -110.4), None, (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Switch": ("GeometryNodeSwitch", (390.21, -36.29), "Frame", (("Switch", "Group Input", "Combs#1"), ("True", "Geometry to Instance.001", "Instances"), )),
            "Switch.001": ("GeometryNodeSwitch", (30.44, -47.91), "Frame.001", (("Switch", "Group Input", "Control polygon"), ("True", "Group Input", "Control polygon#1"), )),
            "Switch.002": ("GeometryNodeSwitch", (1327.37, -29.7), None, (("Switch", "Boolean Math.002", "Boolean"), ("True", "Store Named Attribute", "Geometry"), )),
        }