from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSetNURBSAttributes import SPSetNURBSAttributes
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPAddShapeToCompound(CustomGeometryGroup):
    _name = "SP - Add Shape to Compound"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_set_patch_instance_type", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to store a new attribute with the given name on")
        type = tree.inputs.menu("Type", "Bezier Surface", optional_label=True, structure_type="SINGLE", force_non_field=True)
        self = tree.inputs.boolean("Self", True, description="To convert the current geometry into a compound compatible shape", structure_type="SINGLE", force_non_field=True)
        object = tree.inputs.object("Object", optional_label=True)
        collection = tree.inputs.collection("Collection", optional_label=True)
        keep_existing = tree.inputs.boolean("Keep Existing", True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(geometry), Menu=type).props(width=160.0)
        separate_components = g.SeparateComponents(geometry).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
        object_info = g.ObjectInfo(object=self.switch.object(object, None), transform_space="RELATIVE")
        domain_size = g.DomainSize(geometry=object_info.o.geometry, component="INSTANCES").props(width=108.36, hide=True)
        sample_index = g.SampleIndex.instance.boolean(object_info.o.geometry, g.NamedAttribute.boolean("Viewers").o.exists)
        boolean_math = g.BooleanMath.subtract((domain_size.o.instance_count > 0).props(width=107.9, hide=True), sample_index)
        set_instance_transform = (
            g.GeometryToInstance(object_info.o.geometry).props(hide=True)
            >> g.SetInstanceTransform(transform=object_info.o.transform)
        )
        collection_info = g.CollectionInfo(collection=self.switch.collection(collection, None), separate_children=True, transform_space="RELATIVE")
        join_geometry = g.JoinGeometry((boolean_math.o.boolean.switch.geometry(set_instance_transform, object_info.o.geometry), collection_info))
        with g.Frame("Rebuild"):
            for_each = g.ForEachGeometryElementZone.instance(geometry=join_geometry)
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            realize_instances = g.RealizeInstances(for_each.input.o.element)
            sp_object_type = SPObjectType(**{"Object Geometry": realize_instances}).props(width=160.0)
            reroute = g.Reroute(input=sp_object_type.o.type).props(width=19.0)
            compare = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Nurbs Surface"}).props(width=160.0)).props(label="is NURBS", hide=True)
            compare_1 = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Curve"}).props(width=160.0)).props(label=" is Curve", hide=True)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": realize_instances}).props(width=315.0)
            sample_index_1 = g.SampleIndex.instance.matrix(for_each.input.o.element, g.InstanceTransform().props(hide=True)).props(hide=True)
            sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": sample_index_1, "Meshed Patch": realize_instances}).props(width=315.0)
            separate_bundle = g.SeparateBundle(sp_rebuild_patch_control_geom.o.geom_info)
            grid = separate_bundle.items.geometry("Grid", structure_type="")
            degree_u = separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            degree_v = separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle.items.integer("U Count", structure_type="SINGLE")
            separate_bundle.items.integer("V Count", structure_type="SINGLE")
            clamped_u = separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            clamped_v = separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            cyclic_u = separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            cyclic_v = separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_set_nurbs_attributes = SPSetNURBSAttributes(**{"CP Grid": grid.output, "Degree U": degree_u.output, "Degree V": degree_v.output, "Clamped U": clamped_u.output, "Clamped V": clamped_v.output, "Cyclic U": cyclic_u.output, "Cyclic V": cyclic_v.output}).props(width=196.7, hide=True)
            switch = compare_1.o.result.switch.geometry(compare.o.result.switch.geometry(grid.output, sp_set_nurbs_attributes).props(hide=True)).props(hide=True)
            join_geometry_1 = g.JoinGeometry((SPSmoothShadingPassThrough(New=switch, Reference=realize_instances), sp_rebuild_contour_control_geom))
            store_named_attribute = (g.GeometryToInstance(join_geometry_1) >> g.StoreNamedAttribute.instance.integer(name="SP_type", value=sp_object_type)).props(width=140.0)
            store_named_attribute >> geometry_2.input
        switch_1 = self.switch.geometry(geometry_2.output, sp_set_patch_instance_type)
        (
            self.switch.boolean(keep_existing).props(hide=True).switch.geometry(switch_1, g.JoinGeometry((separate_components.o.instances, switch_1)))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-1992.61, -254.15), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Sample Index", "Value"), )),
            "Collection Info": ("GeometryNodeCollectionInfo", (-2507.44, -656.22), None, (("Collection", "Switch.006", "Output"), )),
            "Compare": ("FunctionNodeCompare", (1204.21, -267.24), "Frame", (("A", "Reroute", "Output"), ("B", "SP - Object Type ID.003", "ID"), )),
            "Compare.001": ("FunctionNodeCompare", (1201.42, -304.68), "Frame", (("A", "Reroute", "Output"), ("B", "SP - Object Type ID.004", "ID"), )),
            "Compare.002": ("FunctionNodeCompare", (-2164.99, -435.24), None, (("A", "Domain Size", "Instance Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-2293.1, -435.81), None, (("Geometry", "Object Info", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (30.05, -584.24), "Frame", (("Geometry", "Join Geometry.002", "Geometry"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2210.7, -548.86), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Frame": ("NodeFrame", (-1149.88, 41.74), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (-2161.73, -508.94), None, (("Geometry", "Object Info", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (1320.55, 0.7), None, (("Geometry", "Group Input", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (1765.44, -657.05), "Frame", (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-2983.15, -35.16), None, ()),
            "Group Output": ("NodeGroupOutput", (2602.33, 13.49), None, (("Geometry", "Switch.003", "Output"), )),
            "Instance Transform.001": ("GeometryNodeInstanceTransform", (74.55, -800.01), "Frame", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2064.72, 121.86), None, (("Geometry", "Separate Components", "Instances"), ("Geometry", "Switch", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1549.35, -595.27), "Frame", (("Geometry", "SP - Rebuild Patch Control Geom.001", "Prepared Wires"), ("Geometry", "SP - Smooth Shading Pass Through", "New"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (-1344.64, -652.97), None, (("Geometry", "Collection Info", "Instances"), ("Geometry", "Switch.007", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-2411.51, -228.99), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-2505.41, -435.0), None, (("Object", "Switch.005", "Output"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (244.1, -514.17), "Frame", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (1165.5, -290.07), "Frame", (("Input", "SP - Object Type ID.002", "Type"), )),
            "SP - Object Type ID.001": ("GeometryNodeGroup", (1519.79, 19.73), None, (("Geometry", "Geometry to Instance.001", "Instances"), ("Menu", "Group Input", "Type"), )),
            "SP - Object Type ID.002": ("GeometryNodeGroup", (612.31, -255.02), "Frame", (("Object Geometry", "Realize Instances", "Geometry"), )),
            "SP - Object Type ID.003": ("GeometryNodeGroup", (945.84, -55.94), "Frame", ()),
            "SP - Object Type ID.004": ("GeometryNodeGroup", (943.35, -162.25), "Frame", ()),
            "SP - Rebuild Patch Control Geom": ("GeometryNodeGroup", (516.06, -483.8), "Frame", (("Meshed Patch", "Realize Instances", "Geometry"), ("Object Transform", "Sample Index.001", "Value"), )),
            "SP - Rebuild Patch Control Geom.001": ("GeometryNodeGroup", (518.75, -614.16), "Frame", (("Target meshed Curve", "Realize Instances", "Geometry"), )),
            "SP - Rebuild Patch Control Geom.002": ("GeometryNodeGroup", (1064.03, -464.15), "Frame", (("CP Grid", "Separate Bundle", "Grid"), ("Clamped U", "Separate Bundle", "Clamped U"), ("Clamped V", "Separate Bundle", "Clamped V"), ("Cyclic U", "Separate Bundle", "Cyclic U"), ("Cyclic V", "Separate Bundle", "Cyclic V"), ("Degree U", "Separate Bundle", "Degree U"), ("Degree V", "Separate Bundle", "Degree V"), )),
            "SP - Smooth Shading Pass Through": ("GeometryNodeGroup", (1564.02, -425.16), "Frame", (("New", "Switch.002", "Output"), ("Reference", "Realize Instances", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-2244.06, -164.63), None, (("Geometry", "Object Info", "Geometry"), ("Value", "Named Attribute", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (281.52, -687.84), "Frame", (("Geometry", "For Each Geometry Element Input", "Element"), ("Value", "Instance Transform.001", "Transform"), )),
            "Separate Bundle": ("NodeSeparateBundle", (847.69, -345.3), "Frame", (("Bundle", "SP - Rebuild Patch Control Geom", "Geom Info"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-1621.1, 76.65), None, (("Geometry", "Group Input", "Geometry"), )),
            "Set Instance Transform.001": ("GeometryNodeSetInstanceTransform", (-1944.18, -430.13), None, (("Instances", "Geometry to Instance", "Instances"), ("Transform", "Object Info", "Transform"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1990.2, -650.55), "Frame", (("Geometry", "Geometry to Instance.002", "Instances"), ("Value", "SP - Object Type ID.002", "Type"), )),
            "Switch": ("GeometryNodeSwitch", (1885.19, -32.05), None, (("False", "For Each Geometry Element Output", "Geometry#1"), ("Switch", "Group Input", "Self"), ("True", "SP - Object Type ID.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1375.39, -412.84), "Frame", (("False", "Separate Bundle", "Grid"), ("Switch", "Compare", "Result"), ("True", "SP - Rebuild Patch Control Geom.002", "CP Grid"), )),
            "Switch.002": ("GeometryNodeSwitch", (1376.63, -459.27), "Frame", (("False", "Switch.001", "Output"), ("Switch", "Compare.001", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (2302.43, 225.52), None, (("False", "Switch", "Output"), ("Switch", "Switch.004", "Output"), ("True", "Join Geometry", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (-1619.65, 119.85), None, (("False", "Group Input", "Keep Existing"), ("Switch", "Group Input", "Self"), )),
            "Switch.005": ("GeometryNodeSwitch", (-2667.61, -471.42), None, (("False", "Group Input", "Object"), ("Switch", "Group Input", "Self"), )),
            "Switch.006": ("GeometryNodeSwitch", (-2670.29, -623.87), None, (("False", "Group Input", "Collection"), ("Switch", "Group Input", "Self"), )),
            "Switch.007": ("GeometryNodeSwitch", (-1697.17, -443.96), None, (("False", "Set Instance Transform.001", "Instances"), ("Switch", "Boolean Math", "Boolean"), ("True", "Object Info", "Geometry"), )),
        }