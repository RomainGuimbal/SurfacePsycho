from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.utils.SPMergeToWireAndPreserveAttribute import SPMergeToWireAndPreserveAttribute


class SPSplitCurve(CustomGeometryGroup):
    _name = "SP - Split Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_split_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        parameter_position = tree.inputs.float("Parameter Position", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        named_attribute = g.NamedAttribute.boolean("Trim Contour")
        reroute = g.Reroute(input=parameter_position).props(width=19.0)
        sample_index = g.SampleIndex.point.boolean(geometry, named_attribute.o.exists)
        separate_geometry = g.SeparateGeometry.point(geometry, named_attribute.o.attribute)
        curve_to_mesh = ((sample_index.o.value.switch.geometry(geometry, separate_geometry.o.selection) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        reroute_1 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        sp_crop_or_extend_curve = SPCropOrExtendCurve(Geometry=reroute_1, **{"End 1": 0.0, "End 2": reroute}).props(width=180.0)
        split_to_instances = (
            (g.JoinGeometry((SPCropOrExtendCurve(Geometry=reroute_1, **{"End 2": reroute}).props(width=180.0), sp_crop_or_extend_curve)) >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints", value=True)).props(width=140.0)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        sp_merge_to_wire_and_preserve_attribute = SPMergeToWireAndPreserveAttribute(**{"Wire Fragments": split_to_instances}, Distance=0.000001)
        (
            sample_index.o.value.switch.geometry(sp_merge_to_wire_and_preserve_attribute, g.JoinGeometry((sp_merge_to_wire_and_preserve_attribute, separate_geometry.o.inverted)))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (113.31, -192.51), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-374.8, -9.84), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (-103.59, 159.13), None, (("End 2", "Reroute", "Output"), ("Geometry", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1090.8, -0.99), None, ()),
            "Group Output": ("NodeGroupOutput", (1209.76, -179.78), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-103.59, -51.47), None, (("End 2", "Reroute", "Output"), ("Geometry", "Reroute.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (146.41, 7.34), None, (("Geometry", "Group", "Geometry"), ("Geometry", "Group.001", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (743.44, -426.78), None, (("Geometry", "SP - Merge to Wire and Preserve Attribute", "Geometry"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (315.73, -165.6), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-378.5, -95.05), None, (("Mesh", "Switch.001", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1115.88, -353.56), None, ()),
            "Reroute": ("NodeReroute", (-183.61, -59.58), None, (("Input", "Group Input", "Parameter Position"), )),
            "Reroute.001": ("NodeReroute", (-179.04, -28.88), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "SP - Merge to Wire and Preserve Attribute": ("GeometryNodeGroup", (658.36, -23.43), None, (("Wire Fragments", "Split to Instances", "Instances"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-844.79, -205.08), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute", "Exists"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-846.54, -417.55), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (491.52, -8.78), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (322.43, 18.15), None, (("Geometry", "Join Geometry", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1028.03, -173.24), None, (("False", "SP - Merge to Wire and Preserve Attribute", "Geometry"), ("Switch", "Sample Index", "Value"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (-622.92, -276.5), None, (("False", "Group Input", "Geometry"), ("Switch", "Sample Index", "Value"), ("True", "Separate Geometry", "Selection"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (-71.99, -268.71), None, ()),
        }