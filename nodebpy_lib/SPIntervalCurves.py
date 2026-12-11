from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType


class SPIntervalCurves(CustomGeometryGroup):
    _name = "SP - Interval Curves"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_interval_curves", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        object_1 = tree.inputs.object("Object", optional_label=True)
        amount = tree.inputs.integer("Amount", 3, description="The number of duplicates to create for each element", min_value=3)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(object).o.geometry}).props(width=242.21)
        position = g.Position()
        realize_instances = g.RealizeInstances(geometry=sp_rebuild_contour_control_geom, realize_to_point_domain=True)
        capture = g.CaptureAttribute.point(geometry=g.Points(g.Reroute(input=amount).props(width=19.0)))
        index = capture.items.integer(g.Index(), "Index")
        sample_index = (
            SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(object_1).o.geometry}).props(width=242.21)
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SampleIndex.point.vector(value=position, index=g.Index().o.index % g.DomainSize(realize_instances).o.point_count)
        )
        split_to_instances = (
            capture.o.geometry
            >> g.InstanceOnPoints(instance=sp_rebuild_contour_control_geom)
            >> g.RealizeInstances(realize_to_point_domain=True)
            >> g.SetPosition(position=(index.output / (amount - 1)).mix.vector(position, sample_index))
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        (
            SPSetPatchInstanceType(Geometry=split_to_instances, Menu="Curve").props(width=185.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (761.3, 227.07), None, (("Geometry", "Points", "Points"), ("Index", "Index.001", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (775.39, -907.24), None, (("Geometry", "Realize Instances.002", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (2367.62, -225.71), None, (("Geometry", "Split to Instances", "Instances"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2612.46, -239.6), None, (("Geometry", "Group", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (221.91, -37.56), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (234.41, -287.02), None, (("Target meshed Curve", "Object Info.001", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (772.24, -809.03), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (725.79, -23.88), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1272.18, 153.83), None, (("Instance", "Group.006", "Prepared Wires"), ("Points", "Capture Attribute", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (971.39, -834.17), None, (("Value", "Index", "Index"), ("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (882.03, -193.32), None, (("Value", "Group Input", "Amount"), )),
            "Math": ("ShaderNodeMath", (1276.84, -295.66), None, (("Value", "Capture Attribute", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (1738.52, -506.0), None, ()),
            "Mix": ("ShaderNodeMix", (1481.92, -382.06), None, (("A#1", "Position", "Position"), ("B#1", "Sample Index", "Value"), ("Factor", "Math", "Value"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-78.12, -65.1), None, (("Object", "Group Input", "Object"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (-73.99, -312.4), None, (("Object", "Group Input", "Object#1"), )),
            "Points": ("GeometryNodePoints", (562.21, 216.82), None, (("Count", "Reroute", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (222.98, -668.14), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1460.07, -136.49), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (763.41, -425.33), None, (("Geometry", "Group.007", "Prepared Wires"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (618.96, -928.98), None, (("Geometry", "Group.006", "Prepared Wires"), )),
            "Reroute": ("NodeReroute", (323.37, -222.43), None, (("Input", "Group Input", "Amount"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1273.35, -601.73), None, (("Geometry", "Realize Instances.001", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (1662.43, -306.5), None, (("Geometry", "Realize Instances", "Geometry"), ("Position", "Mix", "Result#1"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (2033.06, -330.07), None, (("Geometry", "Set Position", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
        }