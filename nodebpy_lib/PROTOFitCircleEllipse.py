from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitCircle import SPFitCircle


class PROTOFitCircleEllipse(CustomGeometryGroup):
    _name = "PROTO Fit Circle/ellipse"
    _tree_properties = {"default_group_node_width": 180, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        _ellipse = tree.inputs.boolean("Ellipse", False, description="Full circle or ellipse instead of arc")
        geometry_1 = tree.outputs.geometry("Geometry")

        curve_to_mesh = (geometry >> g.SeparateGeometry.point() >> g.MeshToCurve() >> g.CurveToMesh()).props(hide=True)
        SPFitCircle(Mesh=curve_to_mesh, **{"Is 3D": True}) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (401.43, -261.87), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (590.12, -190.75), None, (("Mesh", "Curve to Mesh", "Mesh"), )),
            "Group Input": ("NodeGroupInput", (-187.03, -167.93), None, ()),
            "Group Output": ("NodeGroupOutput", (783.52, -183.57), None, (("Geometry", "Group", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (207.3, -158.51), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (20.8, -124.52), None, (("Geometry", "Group Input", "Geometry"), )),
        }