from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInstanceMesherIterator(CustomGeometryGroup):
    _name = "SP - Instance Mesher Iterator"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        all_instances = tree.inputs.geometry("All instances")
        type = tree.inputs.integer("Type", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        closure = tree.inputs.closure("Closure")
        parameters = tree.inputs.bundle("Parameters")
        flat_patches = tree.outputs.geometry("Flat Patches", description="Result of joining generated geometries from each iteration")

        separate_geometry = g.SeparateGeometry.instance(all_instances, g.Compare.integer.equal(type, g.NamedAttribute.integer("SP_type").o.attribute))
        for_each = g.ForEachGeometryElementZone.instance(geometry=separate_geometry.o.selection)
        flip_normals = for_each.items.boolean(g.NamedAttribute.boolean("Flip_Normal").o.attribute, "Flip normals")
        flat_patches_1 = for_each.generated_items.geometry(name="Flat Patches")
        evaluate_closure = g.EvaluateClosure(closure)
        evaluate_closure.inputs.geometry(g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True), "Geometry")
        evaluate_closure.inputs.boolean(flip_normals.output, "Flip normals")
        evaluate_closure.inputs.bundle(g.Reroute(input=parameters).props(width=19.0), "Bundle")
        geometry = evaluate_closure.outputs.geometry("Geometry")
        strings = evaluate_closure.outputs.string("Strings")
        set_geometry_name = (
            geometry.output
            >> g.SetGeometryName(name=for_each.index.to_string().join((strings.output,)))
        )
        g.GeometryToInstance(set_geometry_name) >> flat_patches_1.input

        flat_patches_1.output >> flat_patches

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-812.49, -115.76), None, (("A", "Group Input", "Type"), ("B", "Named Attribute.002", "Attribute"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (109.92, -41.44), None, (("Bundle", "Reroute", "Output"), ("Closure", "Group Input", "Closure"), ("Flip normals", "For Each Geometry Element Input.001", "Flip normals"), ("Geometry", "Realize Instances", "Geometry"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (-297.69, 26.75), None, (("Flip normals", "Named Attribute.003", "Attribute"), ("Geometry", "Separate Geometry", "Selection"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (914.81, -86.96), None, (("Flat Patches", "Geometry to Instance", "Instances"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (698.91, -124.3), None, (("Geometry", "Set Geometry Name", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1114.81, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1137.13, -51.76), None, (("Flat Patches", "For Each Geometry Element Output.001", "Flat Patches"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (284.15, 72.6), None, (("Delimiter", "Value to String", "String"), ("Strings", "Evaluate Closure", "Strings"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-1057.13, -211.0), None, ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (-536.17, -81.9), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-88.85, -94.68), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (-553.85, -223.16), None, (("Input", "Group Input", "Parameters"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-544.33, 82.41), None, (("Geometry", "Group Input", "All instances"), ("Selection", "Compare", "Result"), )),
            "Set Geometry Name": ("GeometryNodeSetGeometryName", (497.25, -81.2), None, (("Geometry", "Evaluate Closure", "Geometry"), ("Name", "Join Strings.001", "String"), )),
            "Value to String": ("FunctionNodeValueToString", (101.18, 112.52), None, (("Value", "For Each Geometry Element Input.001", "Index"), )),
        }