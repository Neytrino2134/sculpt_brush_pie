bl_info = {
    "name": "Sculpt Brush Pie",
    "author": "OpenAI Codex",
    "version": (1, 1, 0),
    "blender": (5, 1, 0),
    "location": "Sculpt Mode",
    "category": "Sculpt",
    "description": "Pie menu for quick access to Sculpt brush popovers",
}

import bpy


ADDON_ID = __name__

PANEL_ITEMS = (
    ("VIEW3D_PT_tools_brush_settings_advanced", "Brush", "BRUSH_SCULPT_DRAW"),
    ("VIEW3D_PT_tools_brush_texture", "Texture", "TEXTURE"),
    ("VIEW3D_PT_tools_brush_stroke", "Stroke", "GP_SELECT_STROKES"),
    ("VIEW3D_PT_tools_brush_falloff", "Falloff", "SMOOTHCURVE"),
    ("VIEW3D_PT_tools_brush_display", "Cursor", "CURSOR"),
)

KEY_ITEMS = [
    ("A", "A", ""),
    ("B", "B", ""),
    ("C", "C", ""),
    ("D", "D", ""),
    ("E", "E", ""),
    ("F", "F", ""),
    ("G", "G", ""),
    ("H", "H", ""),
    ("I", "I", ""),
    ("J", "J", ""),
    ("K", "K", ""),
    ("L", "L", ""),
    ("M", "M", ""),
    ("N", "N", ""),
    ("O", "O", ""),
    ("P", "P", ""),
    ("Q", "Q", ""),
    ("R", "R", ""),
    ("S", "S", ""),
    ("T", "T", ""),
    ("U", "U", ""),
    ("V", "V", ""),
    ("W", "W", ""),
    ("X", "X", ""),
    ("Y", "Y", ""),
    ("Z", "Z", ""),
    ("SPACE", "Space", ""),
    ("ZERO", "0", ""),
    ("ONE", "1", ""),
    ("TWO", "2", ""),
    ("THREE", "3", ""),
    ("FOUR", "4", ""),
    ("FIVE", "5", ""),
    ("SIX", "6", ""),
    ("SEVEN", "7", ""),
    ("EIGHT", "8", ""),
    ("NINE", "9", ""),
]

addon_keymaps = []


def get_addon_preferences(context=None):
    context = context or bpy.context
    prefs = getattr(context, "preferences", None)
    if prefs is None:
        return None
    addon = prefs.addons.get(ADDON_ID)
    return addon.preferences if addon else None


def format_hotkey_label(key):
    number_map = {
        "ZERO": "0",
        "ONE": "1",
        "TWO": "2",
        "THREE": "3",
        "FOUR": "4",
        "FIVE": "5",
        "SIX": "6",
        "SEVEN": "7",
        "EIGHT": "8",
        "NINE": "9",
    }
    return number_map.get(key, key)


def clear_keymaps():
    wm = getattr(bpy.context, "window_manager", None)
    if wm is None:
        addon_keymaps.clear()
        return

    keyconfig = wm.keyconfigs.addon
    if keyconfig is None:
        addon_keymaps.clear()
        return

    for km, kmi in addon_keymaps:
        try:
            km.keymap_items.remove(kmi)
        except (ReferenceError, RuntimeError, ValueError):
            pass
    addon_keymaps.clear()


def register_keymaps():
    clear_keymaps()

    wm = getattr(bpy.context, "window_manager", None)
    if wm is None:
        return

    keyconfig = wm.keyconfigs.addon
    if keyconfig is None:
        return

    prefs = get_addon_preferences()
    if prefs is None:
        return

    km = keyconfig.keymaps.new(name="3D View Generic", space_type="VIEW_3D")
    kmi = km.keymap_items.new(
        SCULPT_OT_call_brush_pie.bl_idname,
        type=prefs.hotkey,
        value="PRESS",
        ctrl=prefs.use_ctrl,
        shift=prefs.use_shift,
        alt=prefs.use_alt,
    )
    kmi.active = True
    addon_keymaps.append((km, kmi))

    km = keyconfig.keymaps.new(name="Sculpt", space_type="VIEW_3D")
    kmi = km.keymap_items.new(
        SCULPT_OT_call_default_brush_popup.bl_idname,
        type=prefs.popup_hotkey,
        value="PRESS",
        ctrl=prefs.popup_use_ctrl,
        shift=prefs.popup_use_shift,
        alt=prefs.popup_use_alt,
        head=True,
    )
    kmi.active = True
    addon_keymaps.append((km, kmi))


def update_keymaps(self, context):
    if bpy.app.background:
        return
    register_keymaps()


class SCULPT_OT_call_brush_panel(bpy.types.Operator):
    bl_idname = "sculpt.call_brush_panel"
    bl_label = "Open Sculpt Brush Panel"
    bl_description = "Open a Sculpt brush settings popover"
    bl_options = {"INTERNAL"}

    panel_name: bpy.props.StringProperty()

    def execute(self, context):
        try:
            bpy.ops.wm.call_panel(name=self.panel_name, keep_open=True)
        except RuntimeError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


class SCULPT_MT_brush_popovers_pie(bpy.types.Menu):
    bl_idname = "SCULPT_MT_brush_popovers_pie"
    bl_label = "Sculpt Brush Menus"

    def draw(self, context):
        pie = self.layout.menu_pie()

        for panel_name, label, _icon in PANEL_ITEMS:
            op = pie.operator(
                SCULPT_OT_call_brush_panel.bl_idname,
                text=label,
            )
            op.panel_name = panel_name


class SCULPT_OT_call_brush_pie(bpy.types.Operator):
    bl_idname = "sculpt.call_brush_pie"
    bl_label = "Sculpt Brush Pie"
    bl_description = "Open the Sculpt brush popover pie menu"
    bl_options = {"INTERNAL"}

    @classmethod
    def poll(cls, context):
        return (
            context.area is not None and
            context.area.type == "VIEW_3D" and
            context.mode == "SCULPT"
        )

    def execute(self, context):
        return bpy.ops.wm.call_menu_pie("INVOKE_DEFAULT", name=SCULPT_MT_brush_popovers_pie.bl_idname)

    def invoke(self, context, event):
        return self.execute(context)


class SCULPT_OT_call_default_brush_popup(bpy.types.Operator):
    bl_idname = "sculpt.call_default_brush_popup"
    bl_label = "Sculpt Default Brush Popup"
    bl_description = "Open Blender's default Sculpt brush popup"
    bl_options = {"INTERNAL"}

    @classmethod
    def poll(cls, context):
        return (
            context.area is not None and
            context.area.type == "VIEW_3D" and
            context.mode == "SCULPT"
        )

    def execute(self, context):
        try:
            return bpy.ops.wm.call_asset_shelf_popover(
                "INVOKE_DEFAULT",
                name="VIEW3D_AST_brush_sculpt",
            )
        except RuntimeError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

    def invoke(self, context, event):
        return self.execute(context)


class SculptBrushPiePreferences(bpy.types.AddonPreferences):
    bl_idname = ADDON_ID

    hotkey: bpy.props.EnumProperty(
        name="Key",
        description="Key used to open the Sculpt brush pie menu",
        items=KEY_ITEMS,
        default="B",
        update=update_keymaps,
    )
    use_shift: bpy.props.BoolProperty(
        name="Shift",
        description="Require Shift modifier",
        default=False,
        update=update_keymaps,
    )
    use_ctrl: bpy.props.BoolProperty(
        name="Ctrl",
        description="Require Ctrl modifier",
        default=False,
        update=update_keymaps,
    )
    use_alt: bpy.props.BoolProperty(
        name="Alt",
        description="Require Alt modifier",
        default=False,
        update=update_keymaps,
    )
    popup_hotkey: bpy.props.EnumProperty(
        name="Popup Key",
        description="Key used to open Blender's default Sculpt brush popup",
        items=KEY_ITEMS,
        default="SPACE",
        update=update_keymaps,
    )
    popup_use_shift: bpy.props.BoolProperty(
        name="Shift",
        description="Require Shift modifier for the default Sculpt brush popup",
        default=False,
        update=update_keymaps,
    )
    popup_use_ctrl: bpy.props.BoolProperty(
        name="Ctrl",
        description="Require Ctrl modifier for the default Sculpt brush popup",
        default=False,
        update=update_keymaps,
    )
    popup_use_alt: bpy.props.BoolProperty(
        name="Alt",
        description="Require Alt modifier for the default Sculpt brush popup",
        default=False,
        update=update_keymaps,
    )

    def draw(self, context):
        layout = self.layout
        box = layout.box()
        box.label(text="Pie Menu Hotkey")

        row = box.row(align=True)
        row.prop(self, "use_ctrl", toggle=True)
        row.prop(self, "use_shift", toggle=True)
        row.prop(self, "use_alt", toggle=True)
        row.prop(self, "hotkey", text="")

        shortcut_parts = []
        if self.use_ctrl:
            shortcut_parts.append("Ctrl")
        if self.use_shift:
            shortcut_parts.append("Shift")
        if self.use_alt:
            shortcut_parts.append("Alt")
        shortcut_parts.append(format_hotkey_label(self.hotkey))

        box.label(text=f"Current shortcut: {'+'.join(shortcut_parts)}")

        popup_box = layout.box()
        popup_box.label(text="Default Brush Popup Hotkey")

        row = popup_box.row(align=True)
        row.prop(self, "popup_use_ctrl", toggle=True)
        row.prop(self, "popup_use_shift", toggle=True)
        row.prop(self, "popup_use_alt", toggle=True)
        row.prop(self, "popup_hotkey", text="")

        popup_shortcut_parts = []
        if self.popup_use_ctrl:
            popup_shortcut_parts.append("Ctrl")
        if self.popup_use_shift:
            popup_shortcut_parts.append("Shift")
        if self.popup_use_alt:
            popup_shortcut_parts.append("Alt")
        popup_shortcut_parts.append(format_hotkey_label(self.popup_hotkey))

        popup_box.label(text=f"Current popup shortcut: {'+'.join(popup_shortcut_parts)}")

CLASSES = (
    SCULPT_OT_call_brush_panel,
    SCULPT_MT_brush_popovers_pie,
    SCULPT_OT_call_brush_pie,
    SCULPT_OT_call_default_brush_popup,
    SculptBrushPiePreferences,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    if not bpy.app.background:
        register_keymaps()


def unregister():
    clear_keymaps()
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
