"""SAP GUI Scripting action definitions and live COM dispatcher."""

from __future__ import annotations
from dataclasses import dataclass, field as dc_field

_VKEY_HINT = (
    "0=Enter  3=F3/Back  4=F4  5=F5  8=F8  "
    "11=F11/Save  12=F12/Cancel  17=Ctrl+S"
)


@dataclass(frozen=True)
class Param:
    name: str
    label: str
    hint: str = ""
    default: str = ""


@dataclass
class Action:
    key: str
    label: str
    desc: str = ""
    params: tuple[Param, ...] = ()
    types: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Action catalogue
# ---------------------------------------------------------------------------

ACTIONS: list[Action] = [
    # ── Text controls
    Action("get_text", "Read Text",
           "Return the current Text property value",
           types=("GuiTextField", "GuiPasswordField", "GuiLabel",
                  "GuiOkCodeField", "GuiCTextField", "GuiStatusBar")),
    Action("set_text", "Set Text",
           "Write a value into the Text property",
           params=(Param("value", "Text value", hint="Value to enter"),),
           types=("GuiTextField", "GuiPasswordField", "GuiOkCodeField", "GuiCTextField")),
    Action("clear_text", "Clear Text",
           "Erase the field content (set Text = '')",
           types=("GuiTextField", "GuiOkCodeField", "GuiCTextField")),

    # ── Button / checkbox / radio
    Action("press", "Click  (press)",
           "Simulate a click or press of this element",
           types=("GuiButton", "GuiCheckBox", "GuiRadioButton", "GuiToolbarButton")),
    Action("check", "Check",
           "Set Selected = True",
           types=("GuiCheckBox", "GuiRadioButton")),
    Action("uncheck", "Uncheck",
           "Set Selected = False",
           types=("GuiCheckBox",)),
    Action("get_selected", "Get Selected State",
           "Return the current Selected value",
           types=("GuiCheckBox", "GuiRadioButton")),

    # ── Combo-box
    Action("get_combo", "Get Key + Value",
           "Return the current Key and display text",
           types=("GuiComboBox",)),
    Action("set_combo_key", "Set by Key",
           "Select an item by its internal key",
           params=(Param("key", "Key", hint="Internal key string"),),
           types=("GuiComboBox",)),
    Action("set_combo_text", "Set by Display Text",
           "Select an item by its visible text",
           params=(Param("text", "Display text", hint="Text shown in dropdown"),),
           types=("GuiComboBox",)),

    # ── Window
    Action("maximize",    "Maximize",       "Maximize the window",
           types=("GuiFrameWindow", "GuiMainWindow", "GuiModalWindow")),
    Action("minimize",    "Minimize",       "Minimize the window",
           types=("GuiFrameWindow", "GuiMainWindow")),
    Action("restore",     "Restore",        "Restore window to normal size",
           types=("GuiFrameWindow", "GuiMainWindow")),
    Action("close",       "Close",          "Close this window",
           types=("GuiFrameWindow", "GuiMainWindow", "GuiModalWindow")),
    Action("press_enter", "Press Enter",    "Send VKey 0 (Enter key)",
           types=("GuiFrameWindow", "GuiMainWindow", "GuiModalWindow")),
    Action("send_vkey",   "Send VKey",
           "Send a virtual key by number",
           params=(Param("vkey", "VKey number", hint=_VKEY_HINT, default="0"),),
           types=("GuiFrameWindow", "GuiMainWindow", "GuiModalWindow")),

    # ── Table (GuiTable)
    Action("table_row_count", "Get Row Count",    "Return RowCount",
           types=("GuiTable",)),
    Action("table_get_cell",  "Get Cell Value",   "Read a cell by row + col index",
           params=(Param("row", "Row (0-based)", default="0"),
                   Param("col", "Column (0-based)", default="0")),
           types=("GuiTable",)),
    Action("table_set_current", "Set Current Cell", "Move cursor to row + col",
           params=(Param("row", "Row (0-based)", default="0"),
                   Param("col", "Column (0-based)", default="0")),
           types=("GuiTable",)),
    Action("table_select_all",   "Select All Rows", "selectAllRows()",
           types=("GuiTable",)),
    Action("table_clear_select", "Clear Selection", "clearSelection()",
           types=("GuiTable",)),

    # ── GridView (GuiGridView)
    Action("grid_row_count", "Get Row Count", "Return RowCount",
           types=("GuiGridView",)),
    Action("grid_get_cell",  "Get Cell Value",
           "Read a cell (column addressed by name)",
           params=(Param("row", "Row (0-based)", default="0"),
                   Param("col", "Column name", hint="e.g. BUKRS")),
           types=("GuiGridView",)),
    Action("grid_set_cell",  "Set Cell Value",
           "Write into a cell via modifyCell()",
           params=(Param("row", "Row (0-based)", default="0"),
                   Param("col", "Column name"),
                   Param("value", "New value")),
           types=("GuiGridView",)),
    Action("grid_set_current", "Set Current Cell",
           "setCurrentCell(row, col)",
           params=(Param("row", "Row (0-based)", default="0"),
                   Param("col", "Column name")),
           types=("GuiGridView",)),
    Action("grid_click",        "Click Current Cell",  "clickCurrentCell()",
           types=("GuiGridView",)),
    Action("grid_select_all",   "Select All Cells",    "selectAllCells()",
           types=("GuiGridView",)),
    Action("grid_clear_select", "Clear Selection",     "clearSelection()",
           types=("GuiGridView",)),
    Action("grid_toolbar_btn",  "Press Toolbar Button",
           "pressToolbarButton(id) — for ALV toolbar",
           params=(Param("btn_id", "Function code", hint="e.g. &MB_EXPORT"),),
           types=("GuiGridView",)),

    # ── Tree (GuiTree)
    Action("tree_expand",       "Expand Node",
           params=(Param("node_key", "Node key"),), types=("GuiTree",)),
    Action("tree_collapse",      "Collapse Node",
           params=(Param("node_key", "Node key"),), types=("GuiTree",)),
    Action("tree_select",        "Select Node",
           params=(Param("node_key", "Node key"),), types=("GuiTree",)),
    Action("tree_get_text",      "Get Node Text",
           params=(Param("node_key", "Node key"),), types=("GuiTree",)),
    Action("tree_hier_select",   "Hierarchical Select",
           "hierarchicalSelectItem(nodeKey)",
           params=(Param("node_key", "Node key"),), types=("GuiTree",)),

    # ── Tab / menu
    Action("select_tab",  "Select (Activate)", "Call select() on this tab",
           types=("GuiTab",)),
    Action("select_menu", "Select (Click)",    "Activate this menu item",
           types=("GuiMenuItem",)),

    # ── Status bar
    Action("get_status_text",    "Get Message Text",    "Return Text",
           types=("GuiStatusBar",)),
    Action("get_status_type",    "Get Message Type",    "Return MessageType (S/W/E/A/I)",
           types=("GuiStatusBar",)),
    Action("get_status_message", "Get Full Message",    "Return type + text + IDs",
           types=("GuiStatusBar",)),

    # ── Toolbar
    Action("toolbar_press", "Press Button",
           "pressButton(id)",
           params=(Param("btn_id", "Button ID", hint="e.g. &F0001"),),
           types=("GuiToolbar",)),

    # ── Universal (handled separately in get_actions_for_type)
    Action("set_focus", "Set Focus",
           "Move keyboard focus to this element",
           types=()),
]


# ---------------------------------------------------------------------------
# Type → actions lookup
# ---------------------------------------------------------------------------

def get_actions_for_type(type_str: str) -> list[Action]:
    """Return applicable actions for a given SAP element type string."""
    matched: list[Action] = []
    seen: set[str] = set()
    for action in ACTIONS:
        if action.key == "set_focus":
            continue
        for t in action.types:
            if t in type_str:
                if action.key not in seen:
                    matched.append(action)
                    seen.add(action.key)
                break
    if type_str.startswith("Gui"):
        focus = next(a for a in ACTIONS if a.key == "set_focus")
        matched.append(focus)
    return matched


# ---------------------------------------------------------------------------
# Live COM dispatcher
# ---------------------------------------------------------------------------

def execute_action(app, elem_id: str, action_key: str,
                   params: dict[str, str]) -> str:
    """Execute *action_key* on the element *elem_id*.

    *app* must be the live GuiApplication (call from a CoInitialize'd
    thread).  An absolute ID (``/app/con[N]/ses[M]/...``) is resolved in the
    session it belongs to, so actions work in any open session.
    Returns a human-readable result string; raises on error.
    """
    from core.sap_com import find_element
    elem = find_element(app, elem_id)

    if action_key == "get_text":
        return f"Text = {elem.Text!r}"
    if action_key == "set_text":
        elem.Text = params["value"]
        return f"Done — Text set to {params['value']!r}"
    if action_key == "clear_text":
        elem.Text = ""
        return "Done — Text cleared"
    if action_key == "press":
        elem.press()
        return "Done — pressed"
    if action_key == "check":
        elem.Selected = True
        return "Done — Selected = True"
    if action_key == "uncheck":
        elem.Selected = False
        return "Done — Selected = False"
    if action_key == "get_selected":
        return f"Selected = {elem.Selected}"
    if action_key == "get_combo":
        return f"Key = {elem.Key!r}   Text = {elem.Text!r}"
    if action_key == "set_combo_key":
        elem.Key = params["key"]
        return f"Done — Key = {params['key']!r}"
    if action_key == "set_combo_text":
        elem.Text = params["text"]
        return f"Done — Text = {params['text']!r}"
    if action_key == "maximize":
        elem.maximize()
        return "Done — maximized"
    if action_key == "minimize":
        elem.minimize()
        return "Done — minimized"
    if action_key == "restore":
        elem.restore()
        return "Done — restored"
    if action_key == "close":
        elem.close()
        return "Done — closed"
    if action_key == "press_enter":
        elem.sendVKey(0)
        return "Done — Enter sent"
    if action_key == "send_vkey":
        vkey = int(params.get("vkey", "0"))
        elem.sendVKey(vkey)
        return f"Done — VKey {vkey} sent"
    if action_key == "table_row_count":
        return f"RowCount = {elem.RowCount}"
    if action_key == "table_get_cell":
        row = int(params.get("row", "0"))
        col = int(params.get("col", "0"))
        return f"Cell({row},{col}).Text = {elem.getCell(row, col).Text!r}"
    if action_key == "table_set_current":
        elem.setCurrentCell(int(params.get("row", "0")), int(params.get("col", "0")))
        return "Done"
    if action_key == "table_select_all":
        elem.selectAllRows()
        return "Done — all rows selected"
    if action_key == "table_clear_select":
        elem.clearSelection()
        return "Done — selection cleared"
    if action_key == "grid_row_count":
        return f"RowCount = {elem.RowCount}"
    if action_key == "grid_get_cell":
        row = int(params.get("row", "0"))
        col = params.get("col", "")
        return f"Cell({row}, {col!r}) = {elem.getCellValue(row, col)!r}"
    if action_key == "grid_set_cell":
        elem.modifyCell(
            int(params.get("row", "0")),
            params.get("col", ""),
            params.get("value", ""),
        )
        return "Done"
    if action_key == "grid_set_current":
        elem.setCurrentCell(int(params.get("row", "0")), params.get("col", ""))
        return "Done"
    if action_key == "grid_click":
        elem.clickCurrentCell()
        return "Done"
    if action_key == "grid_select_all":
        elem.selectAllCells()
        return "Done"
    if action_key == "grid_clear_select":
        elem.clearSelection()
        return "Done"
    if action_key == "grid_toolbar_btn":
        elem.pressToolbarButton(params.get("btn_id", ""))
        return "Done"
    if action_key == "tree_expand":
        elem.expandNode(params.get("node_key", ""))
        return "Done"
    if action_key == "tree_collapse":
        elem.collapseNode(params.get("node_key", ""))
        return "Done"
    if action_key == "tree_select":
        elem.selectNode(params.get("node_key", ""))
        return "Done"
    if action_key == "tree_get_text":
        return f"Text = {elem.getNodeTextByKey(params.get('node_key', ''))!r}"
    if action_key == "tree_hier_select":
        elem.hierarchicalSelectItem(params.get("node_key", ""))
        return "Done"
    if action_key == "select_tab":
        elem.select()
        return "Done — tab selected"
    if action_key == "select_menu":
        elem.select()
        return "Done — menu item clicked"
    if action_key == "get_status_text":
        return f"Text = {elem.Text!r}"
    if action_key == "get_status_type":
        return f"MessageType = {elem.MessageType!r}"
    if action_key == "get_status_message":
        return (
            f"[{elem.MessageType}]  {elem.Text}"
            f"   (Id={elem.MessageId}  No.{elem.MessageNumber})"
        )
    if action_key == "toolbar_press":
        elem.pressButton(params.get("btn_id", ""))
        return "Done"
    if action_key == "set_focus":
        elem.setFocus()
        return "Done — focus set"
    raise ValueError(f"Unknown action key: {action_key!r}")
