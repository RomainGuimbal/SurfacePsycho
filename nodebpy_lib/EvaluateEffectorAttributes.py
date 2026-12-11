from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.ForEachSimGeometry import ForEachSimGeometry
from nodebpy_lib.IsEffectorForGeometry import IsEffectorForGeometry


class EvaluateEffectorAttributes(CustomGeometryGroup):
    _name = "Evaluate Effector Attributes"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        world = tree.inputs.bundle("World")
        world_1 = tree.outputs.bundle("World")

        with g.Frame("Pin Position Constraint", label_size=50):
            closure_zone = g.ClosureZone()
            geometry = closure_zone.inputs.geometry("Geometry")
            effector = closure_zone.inputs.bundle("Effector")
            effector_path = closure_zone.inputs.string("Effector Path")
            geometry_1 = closure_zone.outputs.geometry("Geometry")
            format_string = g.FormatString("sim:prop:{}:selection", items={"p": effector_path.output}).props(width=160.0)
            format_string_1 = g.FormatString("sim:prop:{}:position", items={"p": effector_path.output}).props(width=160.0)
            format_string_2 = g.FormatString("sim:prop:{}:compliance", items={"p": effector_path.output}).props(width=160.0)
            separate_bundle = g.SeparateBundle(effector.output)
            selection = separate_bundle.items.boolean("selection")
            position = separate_bundle.items.vector("position")
            compliance = separate_bundle.items.float("compliance")
            capture = g.CaptureAttribute.point(geometry=geometry.output, selection=selection.output)
            position_1 = capture.items.vector(position.output, "position")
            compliance_1 = capture.items.float(compliance.output, "compliance")
            store_named_attribute = (
                capture.o.geometry
                >> g.StoreNamedAttribute.point.boolean(name=format_string, value=capture.o.selection)
                >> g.StoreNamedAttribute.point.vector(name=format_string_1, value=position_1.output)
                >> g.StoreNamedAttribute.point.float(name=format_string_2, value=compliance_1.output)
            )
            store_named_attribute >> geometry_1.input
            combine_bundle = g.CombineBundle()
            combine_bundle.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle.items.string(g.String("Blender.Constraint.PinPosition").props(width=220.0), "effector_type")
            combine_bundle.items.closure(closure_zone.closure, "closure")
        with g.Frame("Pin Rotation Constraint", label_size=50):
            closure_zone_1 = g.ClosureZone()
            geometry_2 = closure_zone_1.inputs.geometry("Geometry")
            effector_1 = closure_zone_1.inputs.bundle("Effector")
            effector_path_1 = closure_zone_1.inputs.string("Effector Path")
            geometry_3 = closure_zone_1.outputs.geometry("Geometry")
            format_string_3 = g.FormatString("sim:prop:{}:selection", items={"p": effector_path_1.output}).props(width=160.0)
            format_string_4 = g.FormatString("sim:prop:{}:rotation", items={"p": effector_path_1.output}).props(width=160.0)
            format_string_5 = g.FormatString("sim:prop:{}:compliance", items={"p": effector_path_1.output}).props(width=160.0)
            separate_bundle_1 = g.SeparateBundle(effector_1.output)
            selection_1 = separate_bundle_1.items.boolean("selection")
            rotation = separate_bundle_1.items.rotation("rotation")
            compliance_2 = separate_bundle_1.items.float("compliance")
            capture_1 = g.CaptureAttribute.point(geometry=geometry_2.output, selection=selection_1.output)
            position_2 = capture_1.items.rotation(rotation.output, "position")
            compliance_3 = capture_1.items.float(compliance_2.output, "compliance")
            store_named_attribute_1 = (
                capture_1.o.geometry
                >> g.StoreNamedAttribute.point.boolean(name=format_string_3, value=capture_1.o.selection)
                >> g.StoreNamedAttribute.point.quaternion(name=format_string_4, value=position_2.output)
                >> g.StoreNamedAttribute.point.float(name=format_string_5, value=compliance_3.output)
            )
            store_named_attribute_1 >> geometry_3.input
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle_1.items.string(g.String("Blender.Constraint.PinRotation").props(width=220.0), "effector_type")
            combine_bundle_1.items.closure(closure_zone_1.closure, "closure")
        with g.Frame("Damping", label_size=50):
            closure_zone_2 = g.ClosureZone()
            geometry_4 = closure_zone_2.inputs.geometry("Geometry")
            effector_2 = closure_zone_2.inputs.bundle("Effector")
            effector_path_2 = closure_zone_2.inputs.string("Effector Path")
            geometry_5 = closure_zone_2.outputs.geometry("Geometry")
            format_string_6 = g.FormatString("sim:prop:{}:linear", items={"p": effector_path_2.output}).props(width=160.0)
            format_string_7 = g.FormatString("sim:prop:{}:angular", items={"p": effector_path_2.output}).props(width=160.0)
            separate_bundle_2 = g.SeparateBundle(effector_2.output)
            linear_damping = separate_bundle_2.items.float("linear_damping")
            angular_damping = separate_bundle_2.items.float("angular_damping")
            capture_2 = g.CaptureAttribute.point(geometry=geometry_4.output)
            linear_damping_1 = capture_2.items.float(linear_damping.output, "linear_damping")
            angular_damping_1 = capture_2.items.float(angular_damping.output, "angular_damping")
            store_named_attribute_2 = (
                capture_2.o.geometry
                >> g.StoreNamedAttribute.point.float(name=format_string_6, value=linear_damping_1.output)
                >> g.StoreNamedAttribute.point.float(name=format_string_7, value=angular_damping_1.output)
            )
            store_named_attribute_2 >> geometry_5.input
            combine_bundle_2 = g.CombineBundle()
            combine_bundle_2.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle_2.items.string(g.String("Blender.Damping").props(width=203.0), "effector_type")
            combine_bundle_2.items.closure(closure_zone_2.closure, "closure")
        with g.Frame("Edge Length Constraint", label_size=50):
            closure_zone_3 = g.ClosureZone()
            geometry_6 = closure_zone_3.inputs.geometry("Geometry")
            effector_3 = closure_zone_3.inputs.bundle("Effector")
            effector_path_3 = closure_zone_3.inputs.string("Effector Path")
            geometry_7 = closure_zone_3.outputs.geometry("Geometry")
            format_string_8 = g.FormatString("sim:prop:{}:rest_length", items={"p": effector_path_3.output}).props(width=160.0)
            format_string_9 = g.FormatString("sim:prop:{}:compliance", items={"p": effector_path_3.output}).props(width=160.0)
            separate_bundle_3 = g.SeparateBundle(effector_3.output)
            rest_length = separate_bundle_3.items.float("rest_length")
            compliance_4 = separate_bundle_3.items.float("compliance")
            capture_3 = g.CaptureAttribute.edge(geometry=geometry_6.output)
            rest_length_1 = capture_3.items.float(rest_length.output, "rest_length")
            compliance_5 = capture_3.items.float(compliance_4.output, "compliance")
            store_named_attribute_3 = (
                capture_3.o.geometry
                >> g.StoreNamedAttribute.edge.float(name=format_string_8, value=rest_length_1.output)
                >> g.StoreNamedAttribute.edge.float(name=format_string_9, value=compliance_5.output)
            )
            store_named_attribute_3 >> geometry_7.input
            combine_bundle_3 = g.CombineBundle()
            combine_bundle_3.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle_3.items.string(g.String("Blender.Constraint.EdgeLength").props(width=220.0), "effector_type")
            combine_bundle_3.items.closure(closure_zone_3.closure, "closure")
        with g.Frame("Rod Stretch Shear Constraint", label_size=50):
            closure_zone_4 = g.ClosureZone()
            geometry_8 = closure_zone_4.inputs.geometry("Geometry")
            effector_4 = closure_zone_4.inputs.bundle("Effector")
            effector_path_4 = closure_zone_4.inputs.string("Effector Path")
            geometry_9 = closure_zone_4.outputs.geometry("Geometry")
            format_string_10 = g.FormatString("sim:prop:{}:rest_length", items={"p": effector_path_4.output}).props(width=160.0)
            format_string_11 = g.FormatString("sim:prop:{}:compliance", items={"p": effector_path_4.output}).props(width=160.0)
            separate_bundle_4 = g.SeparateBundle(effector_4.output)
            rest_length_2 = separate_bundle_4.items.float("rest_length")
            compliance_6 = separate_bundle_4.items.float("compliance")
            capture_4 = g.CaptureAttribute.point(geometry=geometry_8.output)
            rest_length_3 = capture_4.items.float(rest_length_2.output, "rest_length")
            compliance_7 = capture_4.items.float(compliance_6.output, "compliance")
            store_named_attribute_4 = (
                capture_4.o.geometry
                >> g.StoreNamedAttribute.point.float(name=format_string_10, value=rest_length_3.output)
                >> g.StoreNamedAttribute.point.float(name=format_string_11, value=compliance_7.output)
            )
            store_named_attribute_4 >> geometry_9.input
            combine_bundle_4 = g.CombineBundle()
            combine_bundle_4.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle_4.items.string(g.String("Blender.Constraint.RodStretchShear").props(width=260.0), "effector_type")
            combine_bundle_4.items.closure(closure_zone_4.closure, "closure")
        with g.Frame("Rod Bend Twist Constraint", label_size=50):
            closure_zone_5 = g.ClosureZone()
            geometry_10 = closure_zone_5.inputs.geometry("Geometry")
            effector_5 = closure_zone_5.inputs.bundle("Effector")
            effector_path_5 = closure_zone_5.inputs.string("Effector Path")
            geometry_11 = closure_zone_5.outputs.geometry("Geometry")
            format_string_12 = g.FormatString("sim:prop:{}:rest_bend_rotation", items={"p": effector_path_5.output}).props(width=200.0)
            format_string_13 = g.FormatString("sim:prop:{}:compliance", items={"p": effector_path_5.output}).props(width=200.0)
            separate_bundle_5 = g.SeparateBundle(effector_5.output)
            rest_bend_rotation = separate_bundle_5.items.rotation("rest_bend_rotation")
            compliance_8 = separate_bundle_5.items.float("compliance")
            capture_5 = g.CaptureAttribute.point(geometry=geometry_10.output)
            rest_bend_rotation_1 = capture_5.items.rotation(rest_bend_rotation.output, "rest_bend_rotation")
            compliance_9 = capture_5.items.float(compliance_8.output, "compliance")
            store_named_attribute_5 = ((capture_5.o.geometry >> g.StoreNamedAttribute.point.quaternion(name=format_string_12, value=rest_bend_rotation_1.output)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name=format_string_13, value=compliance_9.output)).props(width=140.0)
            store_named_attribute_5 >> geometry_11.input
            combine_bundle_5 = g.CombineBundle()
            combine_bundle_5.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle_5.items.string(g.String("Blender.Constraint.RodBendTwist").props(width=240.0), "effector_type")
            combine_bundle_5.items.closure(closure_zone_5.closure, "closure")
        with g.Frame("Cross Edge Length Constraint", label_size=50):
            closure_zone_6 = g.ClosureZone()
            geometry_12 = closure_zone_6.inputs.geometry("Geometry")
            effector_6 = closure_zone_6.inputs.bundle("Effector")
            effector_path_6 = closure_zone_6.inputs.string("Effector Path")
            geometry_13 = closure_zone_6.outputs.geometry("Geometry")
            format_string_14 = g.FormatString("sim:prop:{}:rest_position", items={"p": effector_path_6.output}).props(width=180.0)
            format_string_15 = g.FormatString("sim:prop:{}:compliance", items={"p": effector_path_6.output}).props(width=180.0)
            separate_bundle_6 = g.SeparateBundle(effector_6.output)
            rest_position = separate_bundle_6.items.vector("rest_position")
            compliance_10 = separate_bundle_6.items.float("compliance")
            capture_6 = g.CaptureAttribute.point(geometry=geometry_12.output)
            rest_position_1 = capture_6.items.vector(rest_position.output, "rest_position")
            compliance_11 = capture_6.items.float(compliance_10.output, "compliance")
            store_named_attribute_6 = ((capture_6.o.geometry >> g.StoreNamedAttribute.point.vector(name=format_string_14, value=rest_position_1.output)).props(width=140.0) >> g.StoreNamedAttribute.edge.float(name=format_string_15, value=compliance_11.output)).props(width=140.0)
            store_named_attribute_6 >> geometry_13.input
            combine_bundle_6 = g.CombineBundle()
            combine_bundle_6.items.string("Blender.FieldPreEvaluation", "Type")
            combine_bundle_6.items.string(g.String("Blender.Constraint.CrossEdgeLength").props(width=260.0), "effector_type")
            combine_bundle_6.items.closure(closure_zone_6.closure, "closure")
        combine_bundle_7 = g.CombineBundle()
        combine_bundle_7.items.bundle(combine_bundle.o.bundle, "Pin Position")
        combine_bundle_7.items.bundle(combine_bundle_1.o.bundle, "Pin Rotation")
        combine_bundle_7.items.bundle(combine_bundle_2.o.bundle, "Damping")
        combine_bundle_7.items.bundle(combine_bundle_3.o.bundle, "Edge Length")
        combine_bundle_7.items.bundle(combine_bundle_4.o.bundle, "Rod Stretch Shear")
        combine_bundle_7.items.bundle(combine_bundle_5.o.bundle, "Rod Bend Twist")
        combine_bundle_7.items.bundle(combine_bundle_6.o.bundle, "Cross Edge Length")
        get_nested_bundle_paths = combine_bundle_7.o.bundle.paths("Bundle Type", bundle_type="Blender.FieldPreEvaluation")
        list_length = get_nested_bundle_paths.list_length().props(hide=True)
        with g.Frame("For each geomery > for each effector type > for each effector", label_size=50):
            closure_zone_7 = g.ClosureZone()
            world_2 = closure_zone_7.inputs.bundle("World", structure_type="SINGLE")
            geometry_14 = closure_zone_7.inputs.geometry("Geometry", structure_type="SINGLE")
            path = closure_zone_7.inputs.string("Path", structure_type="SINGLE")
            world_3 = closure_zone_7.outputs.bundle("World", structure_type="SINGLE")
            geometry_15 = closure_zone_7.outputs.geometry("Geometry", structure_type="SINGLE")
            repeat_zone = g.RepeatZone(list_length)
            geometry_16 = repeat_zone.items.geometry(geometry_14.output, "Geometry")
            separate_bundle_7 = g.SeparateBundle(combine_bundle_7.o.bundle.get.bundle(get_nested_bundle_paths[repeat_zone.iteration]))
            effector_type = separate_bundle_7.items.string("effector_type")
            closure = separate_bundle_7.items.closure("closure")
            get_nested_bundle_paths_1 = world_2.output.paths("Bundle Type", bundle_type=effector_type.output)
            repeat_zone_1 = g.RepeatZone(get_nested_bundle_paths_1.list_length().props(hide=True))
            geometry_17 = repeat_zone_1.items.geometry(geometry_16.current, "Geometry")
            get_list_item = get_nested_bundle_paths_1[repeat_zone_1.iteration]
            get_bundle_item = world_2.output.get.bundle(get_list_item)
            evaluate_closure = g.EvaluateClosure(closure.output)
            evaluate_closure.inputs.geometry(geometry_17.current, "Geometry")
            evaluate_closure.inputs.bundle(get_bundle_item, "Effector")
            evaluate_closure.inputs.string(get_list_item, "Effector Path")
            geometry_18 = evaluate_closure.outputs.geometry("Geometry")
            is_effector_for_geometry = IsEffectorForGeometry(Effector=get_bundle_item, **{"Effector Path": get_list_item}, Geometry=geometry_17.current, **{"Geometry Path": path.output}).props(width=180.0)
            switch = is_effector_for_geometry.o.affects_geometry.switch.geometry(geometry_17.current, geometry_18.output)
            switch >> geometry_17.next
            geometry_17.result >> geometry_16.next
            world_2.output >> world_3.input
            geometry_16.result >> geometry_15.input
        (
            ForEachSimGeometry(World=world, Closure=closure_zone_7.closure).props(width=160.0)
            >> world_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (450.24, -161.09), "Frame.001", (("Geometry", "Closure Input", "Geometry"), ("Selection", "Separate Bundle", "selection"), ("compliance", "Separate Bundle", "compliance"), ("position", "Separate Bundle", "position"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (450.24, -160.98), "Frame.002", (("Geometry", "Closure Input.002", "Geometry"), ("Selection", "Separate Bundle.002", "selection"), ("compliance", "Separate Bundle.002", "compliance"), ("position", "Separate Bundle.002", "rotation"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (450.12, -161.27), "Frame.003", (("Geometry", "Closure Input.003", "Geometry"), ("angular_damping", "Separate Bundle.003", "angular_damping"), ("linear_damping", "Separate Bundle.003", "linear_damping"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (450.12, -161.21), "Frame.004", (("Geometry", "Closure Input.004", "Geometry"), ("compliance", "Separate Bundle.005", "compliance"), ("rest_length", "Separate Bundle.005", "rest_length"), )),
            "Capture Attribute.004": ("GeometryNodeCaptureAttribute", (450.12, -161.27), "Frame.005", (("Geometry", "Closure Input.005", "Geometry"), ("compliance", "Separate Bundle.006", "compliance"), ("rest_length", "Separate Bundle.006", "rest_length"), )),
            "Capture Attribute.005": ("GeometryNodeCaptureAttribute", (470.12, -161.21), "Frame.006", (("Geometry", "Closure Input.006", "Geometry"), ("compliance", "Separate Bundle.004", "compliance"), ("rest_bend_rotation", "Separate Bundle.004", "rest_bend_rotation"), )),
            "Capture Attribute.006": ("GeometryNodeCaptureAttribute", (470.12, -161.15), "Frame.007", (("Geometry", "Closure Input.007", "Geometry"), ("compliance", "Separate Bundle.008", "compliance"), ("rest_position", "Separate Bundle.008", "rest_position"), )),
            "Closure Input": ("NodeClosureInput", (30.24, -161.09), "Frame.001", ()),
            "Closure Input.001": ("NodeClosureInput", (30.35, -121.15), "Frame", ()),
            "Closure Input.002": ("NodeClosureInput", (30.24, -160.98), "Frame.002", ()),
            "Closure Input.003": ("NodeClosureInput", (30.12, -161.27), "Frame.003", ()),
            "Closure Input.004": ("NodeClosureInput", (30.12, -161.21), "Frame.004", ()),
            "Closure Input.005": ("NodeClosureInput", (30.12, -161.27), "Frame.005", ()),
            "Closure Input.006": ("NodeClosureInput", (30.12, -161.21), "Frame.006", ()),
            "Closure Input.007": ("NodeClosureInput", (30.12, -161.15), "Frame.007", ()),
            "Closure Output": ("NodeClosureOutput", (1230.24, -161.09), "Frame.001", (("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Closure Output.001": ("NodeClosureOutput", (2550.35, -101.15), "Frame", (("Geometry", "Repeat Output", "Geometry"), ("World", "Closure Input.001", "World"), )),
            "Closure Output.002": ("NodeClosureOutput", (1230.24, -160.98), "Frame.002", (("Geometry", "Store Named Attribute.005", "Geometry"), )),
            "Closure Output.003": ("NodeClosureOutput", (1030.12, -161.27), "Frame.003", (("Geometry", "Store Named Attribute.007", "Geometry"), )),
            "Closure Output.004": ("NodeClosureOutput", (1030.12, -161.21), "Frame.004", (("Geometry", "Store Named Attribute.009", "Geometry"), )),
            "Closure Output.005": ("NodeClosureOutput", (1030.12, -161.27), "Frame.005", (("Geometry", "Store Named Attribute.011", "Geometry"), )),
            "Closure Output.006": ("NodeClosureOutput", (1030.12, -161.21), "Frame.006", (("Geometry", "Store Named Attribute.013", "Geometry"), )),
            "Closure Output.007": ("NodeClosureOutput", (1030.12, -161.15), "Frame.007", (("Geometry", "Store Named Attribute.015", "Geometry"), )),
            "Combine Bundle": ("NodeCombineBundle", (1410.24, -81.09), "Frame.001", (("closure", "Closure Output", "Closure"), ("effector_type", "String", "String"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (1440.0, -480.0), None, (("Cross Edge Length", "Combine Bundle.007", "Bundle"), ("Damping", "Combine Bundle.003", "Bundle"), ("Edge Length", "Combine Bundle.004", "Bundle"), ("Pin Position", "Combine Bundle", "Bundle"), ("Pin Rotation", "Combine Bundle.002", "Bundle"), ("Rod Bend Twist", "Combine Bundle.006", "Bundle"), ("Rod Stretch Shear", "Combine Bundle.005", "Bundle"), )),
            "Combine Bundle.002": ("NodeCombineBundle", (1410.24, -80.98), "Frame.002", (("closure", "Closure Output.002", "Closure"), ("effector_type", "String.001", "String"), )),
            "Combine Bundle.003": ("NodeCombineBundle", (1210.12, -81.27), "Frame.003", (("closure", "Closure Output.003", "Closure"), ("effector_type", "String.002", "String"), )),
            "Combine Bundle.004": ("NodeCombineBundle", (1210.12, -81.21), "Frame.004", (("closure", "Closure Output.004", "Closure"), ("effector_type", "String.003", "String"), )),
            "Combine Bundle.005": ("NodeCombineBundle", (1210.12, -81.27), "Frame.005", (("closure", "Closure Output.005", "Closure"), ("effector_type", "String.004", "String"), )),
            "Combine Bundle.006": ("NodeCombineBundle", (1210.12, -81.21), "Frame.006", (("closure", "Closure Output.006", "Closure"), ("effector_type", "String.005", "String"), )),
            "Combine Bundle.007": ("NodeCombineBundle", (1210.12, -81.15), "Frame.007", (("closure", "Closure Output.007", "Closure"), ("effector_type", "String.006", "String"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (1750.35, -381.15), "Frame", (("Closure", "Separate Bundle.001", "closure"), ("Effector", "Get Bundle Item.001", "Item"), ("Effector Path", "Get List Item.001", "Value"), ("Geometry", "Repeat Input.001", "Geometry"), )),
            "For Each Sim Geometry": ("GeometryNodeGroup", (4540.0, 0.0), None, (("Closure", "Closure Output.001", "Closure"), ("World", "Group Input.001", "World"), )),
            "Format String": ("FunctionNodeFormatString", (250.24, -401.09), "Frame.001", (("p", "Closure Input", "Effector Path"), )),
            "Format String.001": ("FunctionNodeFormatString", (250.24, -501.09), "Frame.001", (("p", "Closure Input", "Effector Path"), )),
            "Format String.002": ("FunctionNodeFormatString", (250.24, -601.09), "Frame.001", (("p", "Closure Input", "Effector Path"), )),
            "Format String.003": ("FunctionNodeFormatString", (250.24, -400.98), "Frame.002", (("p", "Closure Input.002", "Effector Path"), )),
            "Format String.004": ("FunctionNodeFormatString", (250.24, -500.98), "Frame.002", (("p", "Closure Input.002", "Effector Path"), )),
            "Format String.005": ("FunctionNodeFormatString", (250.24, -600.98), "Frame.002", (("p", "Closure Input.002", "Effector Path"), )),
            "Format String.006": ("FunctionNodeFormatString", (250.12, -401.27), "Frame.003", (("p", "Closure Input.003", "Effector Path"), )),
            "Format String.007": ("FunctionNodeFormatString", (250.12, -501.27), "Frame.003", (("p", "Closure Input.003", "Effector Path"), )),
            "Format String.010": ("FunctionNodeFormatString", (250.12, -381.21), "Frame.004", (("p", "Closure Input.004", "Effector Path"), )),
            "Format String.011": ("FunctionNodeFormatString", (250.12, -481.21), "Frame.004", (("p", "Closure Input.004", "Effector Path"), )),
            "Format String.012": ("FunctionNodeFormatString", (250.12, -381.27), "Frame.005", (("p", "Closure Input.005", "Effector Path"), )),
            "Format String.013": ("FunctionNodeFormatString", (250.12, -481.27), "Frame.005", (("p", "Closure Input.005", "Effector Path"), )),
            "Format String.014": ("FunctionNodeFormatString", (250.12, -381.21), "Frame.006", (("p", "Closure Input.006", "Effector Path"), )),
            "Format String.015": ("FunctionNodeFormatString", (250.12, -481.21), "Frame.006", (("p", "Closure Input.006", "Effector Path"), )),
            "Format String.016": ("FunctionNodeFormatString", (250.12, -381.15), "Frame.007", (("p", "Closure Input.007", "Effector Path"), )),
            "Format String.017": ("FunctionNodeFormatString", (250.12, -481.15), "Frame.007", (("p", "Closure Input.007", "Effector Path"), )),
            "Frame": ("NodeFrame", (1829.65, -78.85), None, ()),
            "Frame.001": ("NodeFrame", (-670.24, 1081.09), None, ()),
            "Frame.002": ("NodeFrame", (-670.24, 340.98), None, ()),
            "Frame.003": ("NodeFrame", (-470.12, -418.73), None, ()),
            "Frame.004": ("NodeFrame", (-470.12, -1058.79), None, ()),
            "Frame.005": ("NodeFrame", (-470.12, -1678.73), None, ()),
            "Frame.006": ("NodeFrame", (-470.12, -2318.79), None, ()),
            "Frame.007": ("NodeFrame", (-470.12, -2958.85), None, ()),
            "Get Bundle Item": ("NodeGetBundleItem", (590.35, -361.15), "Frame", (("Bundle", "Combine Bundle.001", "Bundle"), ("Path", "Get List Item", "Value"), )),
            "Get Bundle Item.001": ("NodeGetBundleItem", (1550.35, -381.15), "Frame", (("Bundle", "Closure Input.001", "World"), ("Path", "Get List Item.001", "Value"), )),
            "Get List Item": ("GeometryNodeListGetItem", (390.35, -361.15), "Frame", (("Index", "Repeat Input", "Iteration"), ("List", "Get Nested Bundle Paths", "Paths"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (1370.35, -381.15), "Frame", (("Index", "Repeat Input.001", "Iteration"), ("List", "Get Nested Bundle Paths.001", "Paths"), )),
            "Get Nested Bundle Paths": ("NodeGetNestedBundlePaths", (1620.0, -500.0), None, (("Bundle", "Combine Bundle.001", "Bundle"), )),
            "Get Nested Bundle Paths.001": ("NodeGetNestedBundlePaths", (950.35, -281.15), "Frame", (("Bundle", "Closure Input.001", "World"), ("Bundle Type", "Separate Bundle.001", "effector_type"), )),
            "Group Input.001": ("NodeGroupInput", (4360.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (4740.0, 0.0), None, (("World", "For Each Sim Geometry", "World"), )),
            "Is Effector for Geometry": ("GeometryNodeGroup", (1750.35, -201.15), "Frame", (("Effector", "Get Bundle Item.001", "Item"), ("Effector Path", "Get List Item.001", "Value"), ("Geometry", "Repeat Input.001", "Geometry"), ("Geometry Path", "Closure Input.001", "Path"), )),
            "List Length": ("GeometryNodeListLength", (1660.0, -460.0), None, (("List", "Get Nested Bundle Paths", "Paths"), )),
            "List Length.001": ("GeometryNodeListLength", (990.35, -241.15), "Frame", (("List", "Get Nested Bundle Paths.001", "Paths"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (210.35, -241.15), "Frame", (("Geometry", "Closure Input.001", "Geometry"), ("Iterations", "List Length", "Length"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (1190.35, -281.15), "Frame", (("Geometry", "Repeat Input", "Geometry"), ("Iterations", "List Length.001", "Length"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2350.35, -281.15), "Frame", (("Geometry", "Repeat Output.001", "Geometry"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (2170.35, -281.15), "Frame", (("Geometry", "Switch", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (250.24, -241.09), "Frame.001", (("Bundle", "Closure Input", "Effector"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (770.35, -361.15), "Frame", (("Bundle", "Get Bundle Item", "Item"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (250.24, -240.98), "Frame.002", (("Bundle", "Closure Input.002", "Effector"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (250.12, -261.27), "Frame.003", (("Bundle", "Closure Input.003", "Effector"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (250.12, -241.21), "Frame.006", (("Bundle", "Closure Input.006", "Effector"), )),
            "Separate Bundle.005": ("NodeSeparateBundle", (250.12, -241.21), "Frame.004", (("Bundle", "Closure Input.004", "Effector"), )),
            "Separate Bundle.006": ("NodeSeparateBundle", (250.12, -241.27), "Frame.005", (("Bundle", "Closure Input.005", "Effector"), )),
            "Separate Bundle.008": ("NodeSeparateBundle", (250.12, -241.15), "Frame.007", (("Bundle", "Closure Input.007", "Effector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (630.24, -161.09), "Frame.001", (("Geometry", "Capture Attribute", "Geometry"), ("Name", "Format String", "String"), ("Value", "Capture Attribute", "Selection"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (830.24, -161.09), "Frame.001", (("Geometry", "Store Named Attribute", "Geometry"), ("Name", "Format String.001", "String"), ("Value", "Capture Attribute", "position"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1030.24, -161.09), "Frame.001", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Name", "Format String.002", "String"), ("Value", "Capture Attribute", "compliance"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (630.24, -160.98), "Frame.002", (("Geometry", "Capture Attribute.001", "Geometry"), ("Name", "Format String.003", "String"), ("Value", "Capture Attribute.001", "Selection"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (830.24, -160.98), "Frame.002", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Name", "Format String.004", "String"), ("Value", "Capture Attribute.001", "position"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (1030.24, -160.98), "Frame.002", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Name", "Format String.005", "String"), ("Value", "Capture Attribute.001", "compliance"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (630.12, -161.27), "Frame.003", (("Geometry", "Capture Attribute.002", "Geometry"), ("Name", "Format String.006", "String"), ("Value", "Capture Attribute.002", "linear_damping"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (830.12, -161.27), "Frame.003", (("Geometry", "Store Named Attribute.006", "Geometry"), ("Name", "Format String.007", "String"), ("Value", "Capture Attribute.002", "angular_damping"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (630.12, -161.21), "Frame.004", (("Geometry", "Capture Attribute.003", "Geometry"), ("Name", "Format String.010", "String"), ("Value", "Capture Attribute.003", "rest_length"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (830.12, -161.21), "Frame.004", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Name", "Format String.011", "String"), ("Value", "Capture Attribute.003", "compliance"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (630.12, -161.27), "Frame.005", (("Geometry", "Capture Attribute.004", "Geometry"), ("Name", "Format String.012", "String"), ("Value", "Capture Attribute.004", "rest_length"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (830.12, -161.27), "Frame.005", (("Geometry", "Store Named Attribute.010", "Geometry"), ("Name", "Format String.013", "String"), ("Value", "Capture Attribute.004", "compliance"), )),
            "Store Named Attribute.012": ("GeometryNodeStoreNamedAttribute", (650.12, -161.21), "Frame.006", (("Geometry", "Capture Attribute.005", "Geometry"), ("Name", "Format String.014", "String"), ("Value", "Capture Attribute.005", "rest_bend_rotation"), )),
            "Store Named Attribute.013": ("GeometryNodeStoreNamedAttribute", (830.12, -161.21), "Frame.006", (("Geometry", "Store Named Attribute.012", "Geometry"), ("Name", "Format String.015", "String"), ("Value", "Capture Attribute.005", "compliance"), )),
            "Store Named Attribute.014": ("GeometryNodeStoreNamedAttribute", (650.12, -161.15), "Frame.007", (("Geometry", "Capture Attribute.006", "Geometry"), ("Name", "Format String.016", "String"), ("Value", "Capture Attribute.006", "rest_position"), )),
            "Store Named Attribute.015": ("GeometryNodeStoreNamedAttribute", (830.12, -161.15), "Frame.007", (("Geometry", "Store Named Attribute.014", "Geometry"), ("Name", "Format String.017", "String"), ("Value", "Capture Attribute.006", "compliance"), )),
            "String": ("FunctionNodeInputString", (1150.24, -81.09), "Frame.001", ()),
            "String.001": ("FunctionNodeInputString", (1150.24, -80.98), "Frame.002", ()),
            "String.002": ("FunctionNodeInputString", (970.12, -81.27), "Frame.003", ()),
            "String.003": ("FunctionNodeInputString", (950.12, -81.21), "Frame.004", ()),
            "String.004": ("FunctionNodeInputString", (910.12, -81.27), "Frame.005", ()),
            "String.005": ("FunctionNodeInputString", (930.12, -81.21), "Frame.006", ()),
            "String.006": ("FunctionNodeInputString", (910.12, -81.15), "Frame.007", ()),
            "Switch": ("GeometryNodeSwitch", (1990.35, -281.15), "Frame", (("False", "Repeat Input.001", "Geometry"), ("Switch", "Is Effector for Geometry", "Affects Geometry"), ("True", "Evaluate Closure", "Geometry"), )),
        }