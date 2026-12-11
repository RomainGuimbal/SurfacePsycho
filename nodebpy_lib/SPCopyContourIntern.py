from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCopyContourIntern(CustomGeometryGroup):
    _name = "SP - Copy Contour [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        self_type = tree.inputs.integer("Self Type", 0, min_value=0, max_value=2)
        self = tree.inputs.geometry("Self", description="Geometry to split into two parts")
        target_type = tree.inputs.integer("Target Type", 0, min_value=0, max_value=2, structure_type="SINGLE", force_non_field=True)
        target_wires = tree.inputs.geometry("Target Wires")
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=self).props(width=19.0)
        reroute_1 = g.Reroute(input=target_wires).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Compare.integer.equal(target_type, 2).props(hide=True).o.result).props(width=19.0)
        object_info = g.ObjectInfo(g.SelfObject())
        transform_geometry = g.TransformGeometry(geometry=reroute_2, transform=object_info.o.transform, mode="Matrix").props(width=140.0)
        with g.Frame("Self is Grid"):
            with g.Frame("Target is curve or flat"):
                reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                project_point = g.Position().o.position.project_point(object_info.o.transform)
                attribute_statistic = g.AttributeStatistic.point.vector(reroute_4, attribute=project_point).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Max", "Range", "Standard Deviation", "Variance"])
                set_position = g.SetPosition(geometry=reroute_4, position=project_point, offset=((0.0, 0.0, 0.0) - attribute_statistic.o.min).props(hide=True))
            separate_geometry = (
                reroute
                >> g.SeparateGeometry.point(selection=g.NamedAttribute.boolean("Trim Contour").o.attribute)
            )
            store_named_attribute = (reroute_3.o.output.switch.geometry(transform_geometry, set_position) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
            join_geometry = g.JoinGeometry((separate_geometry.o.inverted, store_named_attribute))
        (
            g.IndexSwitch.geometry(self_type, (transform_geometry, join_geometry, reroute_3.o.output.switch.geometry(transform_geometry, reroute_2)))
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (392.64, -88.82), "Frame.001", (("Attribute", "Project Point", "Vector"), ("Geometry", "Reroute.006", "Output"), )),
            "Compare": ("FunctionNodeCompare", (-170.52, 373.36), None, (("A", "Group Input", "Target Type"), )),
            "Frame.001": ("NodeFrame", (30.18, -265.76), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-700.41, 165.74), None, ()),
            "Group Input": ("NodeGroupInput", (-989.29, 462.24), None, ()),
            "Group Output": ("NodeGroupOutput", (1147.14, 420.48), None, (("Output", "Index Switch", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (960.62, 482.3), None, (("0", "Transform Geometry.001", "Geometry"), ("1", "Join Geometry", "Geometry"), ("2", "Switch.006", "Output"), ("Index", "Group Input", "Self Type"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1409.81, -150.93), "Frame.002", (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Store Named Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1012.42, -115.52), "Frame.002", ()),
            "Object Info.002": ("GeometryNodeObjectInfo", (-980.28, 278.23), None, (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (30.37, -234.38), "Frame.001", ()),
            "Project Point": ("FunctionNodeProjectPoint", (217.82, -238.09), "Frame.001", (("Transform", "Object Info.002", "Transform"), ("Vector", "Position", "Position"), )),
            "Reroute": ("NodeReroute", (-235.59, 211.43), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (198.31, 384.23), None, (("Input", "Group Input", "Self"), )),
            "Reroute.002": ("NodeReroute", (-618.06, 207.53), None, (("Input", "Group Input", "Target Wires"), )),
            "Reroute.006": ("NodeReroute", (325.64, -75.34), "Frame.001", (("Input", "Reroute.002", "Output"), )),
            "Reroute.020": ("NodeReroute", (167.0, 358.78), None, (("Input", "Compare", "Result"), )),
            "Self Object": ("GeometryNodeSelfObject", (-1139.65, 139.59), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1195.95, -36.05), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (730.88, -35.87), "Frame.001", (("Geometry", "Reroute.006", "Output"), ("Offset", "Vector Math", "Vector"), ("Position", "Project Point", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1191.35, -198.53), "Frame.002", (("Geometry", "Switch.004", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (1008.58, -252.41), "Frame.002", (("False", "Transform Geometry.001", "Geometry"), ("Switch", "Reroute.020", "Output"), ("True", "Set Position", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (424.1, 324.41), None, (("False", "Transform Geometry.001", "Geometry"), ("Switch", "Reroute.020", "Output"), ("True", "Reroute", "Output"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (-171.36, 334.39), None, (("Geometry", "Reroute", "Output"), ("Transform", "Object Info.002", "Transform"), )),
            "Vector Math": ("ShaderNodeVectorMath", (553.73, -100.48), "Frame.001", (("Vector#1", "Attribute Statistic", "Min"), )),
        }