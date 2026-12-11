from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPNaturalBoundaryUVSegment(CustomGeometryGroup):
    _name = "SP - Natural Boundary UV Segment"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.integer("Segment", 0)
        segment_1 = tree.outputs.geometry("Segment", description="The parts of the geometry in the selection")

        (
            SPGridMesh(**{"Shade Smooth": False}).props(width=277.58)
            >> g.MeshToCurve()
            >> g.CurveToMesh()
            >> g.SeparateGeometry.edge(selection=g.Compare.integer.equal(segment % 4, g.Index()))
            >> segment_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (161.87, -52.8), None, (("A", "Integer Math", "Value"), ("B", "Index.001", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (168.03, 103.85), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-503.61, -145.01), None, ()),
            "Group Output": ("NodeGroupOutput", (570.33, 0.0), None, (("Segment", "Separate Geometry", "Selection"), )),
            "Group.013": ("GeometryNodeGroup", (-290.65, 121.59), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-60.57, -206.97), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-276.65, -142.82), None, (("Value", "Group Input", "Segment"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (13.77, 113.12), None, (("Mesh", "Group.013", "Mesh"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (370.33, 135.5), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Selection", "Compare", "Result"), )),
        }