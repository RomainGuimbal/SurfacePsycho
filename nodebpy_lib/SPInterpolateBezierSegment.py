from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBasisMatrix import SPBezierBasisMatrix
from nodebpy_lib.SPEvaluateBezierFromBasis import SPEvaluateBezierFromBasis
from nodebpy_lib.SPInvertCentrosymmetricMatrixList import SPInvertCentrosymmetricMatrixList
from nodebpy_lib.SPInvertMatrixLUGaussianEliminationList import SPInvertMatrixLUGaussianEliminationList
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class SPInterpolateBezierSegment(CustomGeometryGroup):
    _name = "SP - Interpolate Bezier Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_interpolate_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        use_custom_parameter = tree.inputs.boolean("Use Custom Parameter", False, structure_type="SINGLE", force_non_field=True)
        parameter = tree.inputs.float("Parameter", 0.0)
        is_symmetric = tree.inputs.boolean("Is Symmetric", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        reroute_1 = g.Reroute(input=((~use_custom_parameter).props(hide=True) | is_symmetric).props(hide=True)).props(width=19.0)
        reroute_2 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        sp_bezier_basis_matrix = SPBezierBasisMatrix(**{"t Count": reroute_2, "CP Count": reroute_2, "Use Custom Parameter": use_custom_parameter}, Parameter=parameter).props(width=160.0)
        field_to_list = g.FieldToList(count=(reroute.o.output * reroute).props(hide=True), items={"Value": sp_bezier_basis_matrix})
        reroute_3 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        sp_invert_centrosymmetric_matrix_list = SPInvertCentrosymmetricMatrixList(Size=reroute_3, Matrix=field_to_list, Pivot=False).props(width=313.13, warning_propagation="NONE")
        sp_invert_matrix_lu_gaussian_elimination_list = SPInvertMatrixLUGaussianEliminationList(Size=reroute_3, Matrix=field_to_list, **{"Already sorted for pivot": True}, Pivot=False).props(width=313.13, warning_propagation="NONE")
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        switch = reroute_1.o.output.switch.float(sp_invert_matrix_lu_gaussian_elimination_list, sp_invert_centrosymmetric_matrix_list)
        get_list_item = switch[g.Index()]
        (
            SPEvaluateBezierFromBasis(Geom=geometry, Size=reroute_4, Basis=get_list_item).props(width=251.22)
            >> geometry_1
        )
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": reroute_5, "n (col count)": reroute_5}, Matrix=get_list_item)
        _viewer = g.Viewer()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-584.66, 69.47), None, (("Boolean", "Group Input", "Use Custom Parameter"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-411.95, 33.27), None, (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Group Input", "Is Symmetric"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-481.3, -60.62), None, (("Geometry", "Group Input", "Geometry"), )),
            "Field to List": ("GeometryNodeFieldToList", (-98.74, -266.39), None, (("Count", "Integer Math", "Value"), ("Value", "Group.009", "Value"), )),
            "Get List Item": ("GeometryNodeListGetItem", (778.14, -197.03), None, (("Index", "Index", "Index"), ("List", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-829.03, 119.12), None, ()),
            "Group Output": ("NodeGroupOutput", (1232.27, 154.8), None, (("Geometry", "Group.005", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (951.61, 163.59), None, (("Basis", "Get List Item", "Value"), ("Geom", "Group Input", "Geometry"), ("Size", "Reroute.003", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1046.84, 5.15), None, (("Matrix", "Get List Item", "Value"), ("m (row count)", "Reroute.008", "Output"), ("n (col count)", "Reroute.008", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (203.53, -360.12), None, (("Matrix", "Field to List", "Value"), ("Size", "Reroute.009", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (207.8, -181.68), None, (("Matrix", "Field to List", "Value"), ("Size", "Reroute.009", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-304.11, -254.45), None, (("CP Count", "Reroute.004", "Output"), ("Parameter", "Group Input", "Parameter"), ("Use Custom Parameter", "Group Input", "Use Custom Parameter"), ("t Count", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (594.12, -339.52), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-286.13, -212.58), None, (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Reroute": ("NodeReroute", (-302.43, -217.6), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.002": ("NodeReroute", (397.0, 24.96), None, (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (826.87, -98.51), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.004": ("NodeReroute", (-318.78, -336.43), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.008": ("NodeReroute", (987.91, -97.28), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.009": ("NodeReroute", (97.01, -97.71), None, (("Input", "Domain Size", "Point Count"), )),
            "Switch.001": ("GeometryNodeSwitch", (598.54, -181.94), None, (("False", "Group.008", "Inverted Matrix"), ("Switch", "Reroute.002", "Output"), ("True", "Group.007", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1255.53, 19.17), None, ()),
        }