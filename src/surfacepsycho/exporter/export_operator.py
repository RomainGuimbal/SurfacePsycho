import warnings
import bpy
from datetime import datetime
import re
from pathlib import Path
import time

# from .macros import SP_Props_Group
from .export_process_cad import export_step, export_iges
from .export_process_svg import export_svg
from bpy.props import (
    StringProperty,
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
)
from bpy_extras.io_utils import ExportHelper
from bpy.types import Operator


class SP_OT_ExportStep(Operator, ExportHelper):
    bl_idname = "wm.sp_step_export"
    bl_label = "Export STEP"
    filename_ext = ".step"
    filter_glob: StringProperty(default="*.step", options={"HIDDEN"}, maxlen=255)
    use_selection: BoolProperty(
        name="Selected Only", description="Selected only", default=True
    )
    scale: FloatProperty(name="Scale", default=1000, min=0)

    sew: BoolProperty(name="Sew Surfaces", description="Sew", default=True)

    sew_tolerance_exponent: IntProperty(
        name="Sewing Tolerance Exponent",
        description="In millimeter, after scale have been applied (-1 = 0.1mm, -2 = 0.01mm)",
        default=-1,
        soft_min=-10,
        soft_max=0,
    )

    def execute(self, context):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            export_isdone = export_step(
                context,
                self.filepath,
                self.use_selection,
                self.scale,
                self.sew,
                10**self.sew_tolerance_exponent,
            )

            if export_isdone:
                if len(w) > 0:
                    for warning in w:
                        self.report({"WARNING"}, str(warning.message))
                pass
            else:
                self.report({"INFO"}, "No SurfacePsycho Objects selected")
        return {"FINISHED"}


class SP_OT_ExportIges(Operator, ExportHelper):
    bl_idname = "wm.sp_iges_export"
    bl_label = "Export IGES"
    filename_ext = ".iges"
    filter_glob: StringProperty(default="*.iges", options={"HIDDEN"}, maxlen=255)
    use_selection: BoolProperty(
        name="Selected Only", description="Selected only", default=True
    )
    scale: FloatProperty(name="Scale", default=1000, min=0)

    sew: BoolProperty(name="Sew Surfaces", description="Sew", default=True)

    sew_tolerance_exponent: IntProperty(
        name="Sewing Tolerance Exponent",
        description="In millimeter, after scale have been applied (-1 = 0.1mm)",
        default=-1,
        soft_min=-10,
        soft_max=0,
    )

    def execute(self, context):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            export_iges(
                context,
                self.filepath,
                self.use_selection,
                self.scale,
                self.sew,
                10**self.sew_tolerance_exponent,
            )
            for warning in w:
                self.report({"WARNING"}, str(warning.message))
        return {"FINISHED"}


class SP_OT_ExportSvg(Operator, ExportHelper):
    bl_idname = "wm.sp_svg_export"
    bl_label = "Export SVG"

    filename_ext = ".svg"
    filter_glob: StringProperty(default="*.svg", options={"HIDDEN"}, maxlen=255)
    use_selection: BoolProperty(
        name="Selected Only", description="Selected only", default=True
    )
    plane: EnumProperty(
        name="Projection Plane",
        default="XY",
        items=[
            ("XY", "XY", "XY Plane"),
            ("YZ", "YZ", "YZ Plane"),
            ("XZ", "XZ", "XZ Plane"),
        ],
    )
    origin_mode: EnumProperty(
        name="Origin Mode",
        default="auto",
        items=[
            ("auto", "Auto", "Fits exported entities"),
            (
                "world",
                "World",
                "Place entities relative to Scene origin. Thay may be out of canvas",
            ),
        ],
    )
    scale: FloatProperty(
        name="Scale", default=100, min=0, description="In pixel per Blender unit"
    )
    color_mode: EnumProperty(
        name="Color",
        default="material",
        items=[
            (
                "material",
                "From Material",
                "Color svg paths according to material in object first slot",
                "MATERIAL",
                1,
            ),
            (
                "object",
                "From Object",
                "Color svg paths according to object color property",
                "OBJECT_DATAMODE",
                2,
            ),
        ],
    )

    def execute(self, context):
        export_svg(
            context,
            self.filepath,
            self.use_selection,
            self.plane,
            self.origin_mode,
            self.scale,
            self.color_mode,
        )
        return {"FINISHED"}


class SP_OT_QuickExport(Operator):
    bl_idname = "wm.sp_quick_export"
    bl_label = "SP - Quick export"
    bl_options = {"REGISTER", "UNDO"}
    bl_description = "Exports selection as .STEP at current .blend location."

    def execute(self, context):
        self.t0 = time.time()

        # Get file name
        blendname = bpy.path.display_name_from_filepath(bpy.data.filepath)
        if blendname == "":
            blendname = "SP Export"

        # Get date
        today = datetime.today()  # noqa: DTZ002
        date_str = today.strftime("%d-%m-%Y")

        # Get temp dir
        blenddir = bpy.path.abspath("//")
        if blenddir != "":
            export_dir = Path(blenddir)
        else:
            temp_dir = context.preferences.filepaths.temporary_directory
            if temp_dir == "":
                self.report(
                    {"WARNING"},
                    "Save your file first or set the temporary directory in preferences",
                )
                return {"CANCELLED"}
            export_dir = Path(temp_dir)

        # Pattern for files: blendname (number) date_str.step
        pattern = re.compile(
            rf"^{re.escape(blendname)} {re.escape(date_str)} \((\d+)\)\.step$"
        )

        # Find next available number to avoid overrides
        existing_numbers = []
        for fname in export_dir.iterdir():
            match = pattern.match(fname.name)
            if match:
                existing_numbers.append(int(match.group(1)))
        next_number = 1
        if existing_numbers:
            next_number = max(existing_numbers) + 1

        filename = f"{blendname} {date_str} ({next_number}).step"
        pathstr = str(export_dir / filename)

        # Export
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            export_isdone = export_step(context, pathstr, True, 1000, True, 1e-4)

            if export_isdone:
                if len(w) > 0:
                    for warning in w:
                        self.report(
                            {"WARNING"},
                            str(warning.message) + ". " + f"Exported at {pathstr}",
                        )
                else:
                    self.report({"INFO"}, f"Step file exported at {pathstr}")
            else:
                self.report({"INFO"}, "No SurfacePsycho Objects selected")

        print(f"Export: {time.time() - self.t0:.3f}s")
        return {"FINISHED"}


classes = [SP_OT_ExportSvg, SP_OT_ExportStep, SP_OT_ExportIges, SP_OT_QuickExport]


def register():
    for c in classes:
        bpy.utils.register_class(c)


def unregister():
    for c in classes[::-1]:
        bpy.utils.unregister_class(c)
