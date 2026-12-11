from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.shapes.SPDiscCP import SPDiscCP
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class SPTubeCaps(CustomGeometryGroup):
    _name = "SP - Tube Caps"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        radius = tree.inputs.float("Radius", 0.5, hide_value=True, subtype="DISTANCE")
        iner_radius = tree.inputs.float("Iner Radius", 0.0)
        geometry = tree.inputs.geometry("Geometry", description="The original input geometry with potentially new attributes that are output by the zone")
        isendcap = tree.inputs.boolean("IsEndCap", False, description="Attribute on the geometry above")
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 1.0), subtype="XYZ")
        cylinder_tube = tree.inputs.boolean("Cylinder/Tube", False)
        geometry_1 = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        domain_size = g.DomainSize(geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        index = g.Index()
        sample_index = g.SampleIndex.point.quaternion(geometry, g.AlignRotationToVector(vector=normal).props(width=168.63, hide=True), index)
        combine_transform = g.CombineTransform(translation=g.SampleIndex.point.vector(geometry, g.Position(), index), rotation=sample_index)
        join_geometry = g.JoinGeometry((SPDiscCP(Radius=radius).props(width=167.5), cylinder_tube.switch.geometry(true=SPDiscCP(Radius=iner_radius).props(width=167.5))))
        material_pass_through = MaterialPassThrough(**{"Geom To paint": join_geometry, "Painted Geom": geometry}).props(width=236.83)
        (
            SPSetPatchInstanceType(Geometry=g.GeometryToInstance(material_pass_through)).props(width=185.0)
            >> g.DuplicateElements.instance(amount=domain_size.o.point_count)
            >> g.SetInstanceTransform(transform=combine_transform)
            >> g.DeleteGeometry.instance(selection=(~isendcap).props(hide=True))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector.005": ("FunctionNodeAlignRotationToVector", (-477.52, 76.09), None, (("Vector", "Group Input", "Normal"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (765.08, -94.81), None, (("Boolean", "Group Input", "IsEndCap"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (-53.96, 282.74), None, (("Rotation", "Sample Index.001", "Value"), ("Translation", "Sample Index", "Value"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (977.92, 53.73), None, (("Geometry", "Set Instance Transform", "Instances"), ("Selection", "Boolean Math", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (67.92, -155.04), None, (("Geometry", "Group Input", "Geometry"), )),
            "Duplicate Elements": ("GeometryNodeDuplicateElements", (306.21, -414.82), None, (("Amount", "Domain Size", "Point Count"), ("Geometry", "SP - Set Patch Intance Type.002", "Geometry"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (-186.69, -375.26), None, (("Geometry", "Group.030", "Output"), )),
            "Group": ("GeometryNodeGroup", (-998.8, -366.92), None, (("Radius", "Group Input", "Radius"), )),
            "Group Input": ("NodeGroupInput", (-1286.69, 9.08), None, ()),
            "Group Output": ("NodeGroupOutput", (1174.17, 34.71), None, (("Geometry", "Delete Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-999.19, -468.29), None, (("Radius", "Group Input", "Iner Radius"), )),
            "Group.030": ("GeometryNodeGroup", (-435.79, -459.45), None, (("Geom To paint", "Join Geometry.001", "Geometry"), ("Painted Geom", "Group Input", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-445.77, 229.91), None, ()),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (-621.68, -378.33), None, (("Geometry", "Group", "Geometry"), ("Geometry", "Switch", "Output"), )),
            "Position.002": ("GeometryNodeInputPosition", (-477.52, 149.91), None, ()),
            "SP - Set Patch Intance Type.002": ("GeometryNodeGroup", (21.53, -356.82), None, (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-256.6, 337.85), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Index", "Index"), ("Value", "Position.002", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-257.23, 130.58), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Index", "Index"), ("Value", "Align Rotation to Vector.005", "Rotation"), )),
            "Set Instance Transform": ("GeometryNodeSetInstanceTransform", (758.67, 36.67), None, (("Instances", "Duplicate Elements", "Geometry"), ("Transform", "Combine Transform", "Transform"), )),
            "Switch": ("GeometryNodeSwitch", (-778.56, -415.23), None, (("Switch", "Group Input", "Cylinder/Tube"), ("True", "Group.001", "Geometry"), )),
        }