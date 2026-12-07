"""
Static SAP GUI Scripting API reference database.

Each entry in SAP_TYPES maps a type name to a dict with:
  desc        – human-readable description
  type_number – value of typeAsNumber (-1 for abstract / unknown)
  base        – name of the parent type, or None
  category    – display category for the tree view
  properties  – list of {name, type, access ("r"|"rw"), desc}
  methods     – list of {name, params, returns, desc}

Data derived from the SAP GUI Scripting API Reference (SAP Help Portal).
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Type database
# ---------------------------------------------------------------------------

SAP_TYPES: dict[str, dict] = {

    # ── Application layer ──────────────────────────────────────────────────

    "GuiApplication": {
        "desc": (
            "Top-level object of the SAP GUI Scripting API. "
            "Obtained via SapGuiAuto.GetScriptingEngine. "
            "Represents the SAP GUI application process and gives access to "
            "all open connections."
        ),
        "type_number": 10,
        "base": "GuiContainer",
        "category": "Application Layer",
        "properties": [
            {"name": "ActiveSession",    "type": "GuiSession",    "access": "r",  "desc": "Currently active session window"},
            {"name": "Children",         "type": "GuiCollection", "access": "r",  "desc": "Collection of open GuiConnection objects"},
            {"name": "HistoryEnabled",   "type": "Boolean",       "access": "rw", "desc": "Enable or disable input field history. Set False before scripts, restore in finally."},
            {"name": "MajorVersion",     "type": "Integer",       "access": "r",  "desc": "SAP GUI major version number"},
            {"name": "MinorVersion",     "type": "Integer",       "access": "r",  "desc": "SAP GUI minor version number"},
            {"name": "PatchLevel",       "type": "Integer",       "access": "r",  "desc": "SAP GUI patch level"},
            {"name": "Revision",         "type": "Integer",       "access": "r",  "desc": "SAP GUI build revision"},
            {"name": "Utils",            "type": "GuiUtils",      "access": "r",  "desc": "Utility object with helper methods"},
        ],
        "methods": [
            {"name": "openConnection",                  "params": "description: String [, sync: Boolean = True]",  "returns": "GuiConnection","desc": "Open a new connection by logon description"},
            {"name": "openConnectionByConnectionString","params": "connectionString: String [, sync: Boolean]",    "returns": "GuiConnection","desc": "Open a connection using a SAP connection string"},
        ],
    },

    "GuiConnection": {
        "desc": (
            "Represents one SAP system connection. A connection can host "
            "multiple sessions (logon windows). Access via "
            "application.Children(index)."
        ),
        "type_number": 11,
        "base": "GuiContainer",
        "category": "Application Layer",
        "properties": [
            {"name": "Children",          "type": "GuiCollection", "access": "r",  "desc": "Collection of open GuiSession objects for this connection"},
            {"name": "Description",       "type": "String",        "access": "r",  "desc": "Human-readable connection description"},
            {"name": "DisabledByServer",  "type": "Boolean",       "access": "r",  "desc": "True if the SAP server has disabled scripting for this connection"},
            {"name": "Sessions",          "type": "Integer",       "access": "r",  "desc": "Number of currently open sessions"},
        ],
        "methods": [
            {"name": "closeConnection", "params": "",             "returns": "",          "desc": "Close this connection and all its sessions"},
            {"name": "openSession",     "params": "",             "returns": "GuiSession","desc": "Open a new session (logon window) on this connection"},
            {"name": "closeSession",    "params": "id: String",   "returns": "",          "desc": "Close the session identified by the given ID"},
        ],
    },

    "GuiSession": {
        "desc": (
            "Represents one SAP logon session (a single SAPGUI window). "
            "This is the primary object used in scripts. "
            "Access via connection.Children(index)."
        ),
        "type_number": 12,
        "base": "GuiContainer",
        "category": "Application Layer",
        "properties": [
            {"name": "ActiveWindow",      "type": "GuiFrameWindow", "access": "r",  "desc": "The currently active (focused) frame window"},
            {"name": "Busy",              "type": "Boolean",        "access": "r",  "desc": "True while SAP is processing a request — wait until False before scripting"},
            {"name": "Children",          "type": "GuiCollection",  "access": "r",  "desc": "Top-level frame windows of this session"},
            {"name": "Info",              "type": "GuiSessionInfo", "access": "r",  "desc": "Session metadata (system, user, transaction, screen, …)"},
            {"name": "IsActive",          "type": "Boolean",        "access": "r",  "desc": "True if this session is the active one in SAP GUI"},
            {"name": "ProgressPercent",   "type": "Integer",        "access": "r",  "desc": "Percentage of a long-running operation (0–100)"},
            {"name": "Record",            "type": "Boolean",        "access": "rw", "desc": "Set True to record user interaction to RecordFile as VBScript; set False to stop"},
            {"name": "RecordFile",        "type": "String",         "access": "rw", "desc": "Path of the VBScript file written while Record is True"},
            {"name": "ShowDropdown",      "type": "Boolean",        "access": "rw", "desc": "Show the transaction field history dropdown"},
        ],
        "methods": [
            {"name": "findById",        "params": "id: String [, raise: Boolean = True]", "returns": "GuiComponent", "desc": "Locate any element in the screen hierarchy by its full ID path"},
            {"name": "sendCommand",     "params": "command: String",                      "returns": "",             "desc": "Send a command to the OK-code field (equivalent to typing in the command field)"},
            {"name": "startTransaction","params": "transaction: String",                  "returns": "",             "desc": "Navigate to a transaction (equivalent to /N<TCode>)"},
        ],
    },

    "GuiSessionInfo": {
        "desc": (
            "Read-only session metadata. Accessed as session.Info. "
            "Provides system ID, user, transaction, screen number, timings, and more."
        ),
        "type_number": 20,
        "base": None,
        "category": "Application Layer",
        "properties": [
            {"name": "Client",               "type": "String",  "access": "r", "desc": "SAP client number"},
            {"name": "Codepage",             "type": "Integer", "access": "r", "desc": "SAP system codepage"},
            {"name": "Flushes",              "type": "Integer", "access": "r", "desc": "Number of network roundtrips in the last request"},
            {"name": "Group",                "type": "String",  "access": "r", "desc": "Logon group name"},
            {"name": "GuiCodePage",          "type": "Integer", "access": "r", "desc": "GUI codepage"},
            {"name": "I18NMode",             "type": "Boolean", "access": "r", "desc": "True if internationalization mode is active"},
            {"name": "InterpretationTime",   "type": "Integer", "access": "r", "desc": "Client-side script interpretation time in ms"},
            {"name": "IsLowSpeedConnection", "type": "Boolean", "access": "r", "desc": "True on low-bandwidth connections — check before scripting"},
            {"name": "Language",             "type": "String",  "access": "r", "desc": "Logon language (e.g. EN, DE)"},
            {"name": "MessageServer",        "type": "String",  "access": "r", "desc": "Message server host name"},
            {"name": "Mode",                 "type": "Integer", "access": "r", "desc": "Session mode number (0-based window index)"},
            {"name": "Program",              "type": "String",  "access": "r", "desc": "Currently running ABAP program name"},
            {"name": "ResponseTime",         "type": "Integer", "access": "r", "desc": "Server response time for the last request in ms"},
            {"name": "RoundTrips",           "type": "Integer", "access": "r", "desc": "Number of network round-trips in the last request"},
            {"name": "ScreenNumber",         "type": "Integer", "access": "r", "desc": "Current ABAP dynpro screen number"},
            {"name": "SessionHandle",        "type": "Integer", "access": "r", "desc": "Internal session handle (deprecated)"},
            {"name": "SystemName",           "type": "String",  "access": "r", "desc": "SAP system ID (e.g. PRD, QAS, DEV)"},
            {"name": "SystemNumber",         "type": "Integer", "access": "r", "desc": "SAP system instance number"},
            {"name": "SystemSessionId",      "type": "String",  "access": "r", "desc": "Unique session identifier on the server"},
            {"name": "Transaction",          "type": "String",  "access": "r", "desc": "Currently active transaction code (e.g. SE80, MM60)"},
            {"name": "UI_GUIDELINE",         "type": "String",  "access": "r", "desc": "UI guideline in use (e.g. Belize, Quartz)"},
            {"name": "User",                 "type": "String",  "access": "r", "desc": "Currently logged-on SAP user name"},
        ],
        "methods": [],
    },

    # ── Windows ────────────────────────────────────────────────────────────

    "GuiFrameWindow": {
        "desc": (
            "Base class for all SAP GUI top-level windows. "
            "Extends GuiVContainer. Provides window management methods "
            "(maximize, minimize, close) and keyboard injection via sendVKey."
        ),
        "type_number": 20,
        "base": "GuiVContainer",
        "category": "Windows",
        "properties": [
            {"name": "GuiLabel",     "type": "String",  "access": "r",  "desc": "Window title bar text"},
            {"name": "IsMaximized",  "type": "Boolean", "access": "r",  "desc": "True if the window is currently maximized"},
            {"name": "IsMinimized",  "type": "Boolean", "access": "r",  "desc": "True if the window is currently minimized"},
        ],
        "methods": [
            {"name": "close",            "params": "",                                  "returns": "", "desc": "Close the window (equivalent to Alt+F4)"},
            {"name": "maximize",         "params": "",                                  "returns": "", "desc": "Maximize the window"},
            {"name": "minimize",         "params": "",                                  "returns": "", "desc": "Minimize the window to the taskbar"},
            {"name": "restore",          "params": "",                                  "returns": "", "desc": "Restore the window from maximized or minimized state"},
            {"name": "sendVKey",         "params": "vkey: Integer",                     "returns": "", "desc": "Send a virtual key (0=Enter, 3=F3/Back, 12=F12/Cancel, …)"},
            {"name": "setFocus",         "params": "",                                  "returns": "", "desc": "Set focus to this window"},
            {"name": "resizeWorkingPane","params": "width, height [, usePercent: Boolean]","returns":"","desc": "Resize the working area of the window"},
            {"name": "pressEnter",       "params": "",                                  "returns": "", "desc": "Equivalent to sendVKey(0) — press Enter"},
        ],
    },

    "GuiMainWindow": {
        "desc": (
            "The primary SAP GUI window hosting a dynpro. "
            "Extends GuiFrameWindow and adds toolbar, menubar, and status bar access. "
            "Typically accessed as session.findById('wnd[0]')."
        ),
        "type_number": 21,
        "base": "GuiFrameWindow",
        "category": "Windows",
        "properties": [
            {"name": "ButtonbarVisible", "type": "Boolean",       "access": "rw", "desc": "Show or hide the standard toolbar"},
            {"name": "StatusBar",        "type": "GuiStatusBar",  "access": "r",  "desc": "Status bar at the bottom of the window"},
            {"name": "SystemMenu",       "type": "GuiMenu",       "access": "r",  "desc": "System menu (top-left window icon menu)"},
            {"name": "TitleBarHeight",   "type": "Integer",       "access": "r",  "desc": "Height of the title bar in pixels"},
            {"name": "Toolbar",          "type": "GuiToolbar",    "access": "r",  "desc": "Standard toolbar with function buttons"},
        ],
        "methods": [],
    },

    "GuiModalWindow": {
        "desc": (
            "A modal dialog window (pop-up). Blocks interaction with the parent window. "
            "Extends GuiFrameWindow. Access via session.ActiveWindow when a dialog is open."
        ),
        "type_number": 22,
        "base": "GuiFrameWindow",
        "category": "Windows",
        "properties": [],
        "methods": [],
    },

    "GuiDialogShell": {
        "desc": (
            "Container shell for dialog windows. Used for floating dialogs "
            "that are not standard dynpro pop-ups."
        ),
        "type_number": 12,
        "base": "GuiVContainer",
        "category": "Windows",
        "properties": [],
        "methods": [],
    },

    # ── Text controls ──────────────────────────────────────────────────────

    "GuiTextField": {
        "desc": (
            "An editable text field on a SAP screen. The most common control. "
            "Set Text to populate the field. Inherits GuiVComponent."
        ),
        "type_number": 31,
        "base": "GuiVComponent",
        "category": "Text Controls",
        "properties": [
            {"name": "CaretPosition",  "type": "Integer", "access": "rw", "desc": "Cursor position within the field text"},
            {"name": "DisplayedText",  "type": "String",  "access": "r",  "desc": "The text visually shown (may differ from Text for formatted fields)"},
            {"name": "Highlighted",    "type": "Boolean", "access": "r",  "desc": "True if the field content is currently selected/highlighted"},
            {"name": "IsHotspot",      "type": "Boolean", "access": "r",  "desc": "True if clicking this field triggers a navigation action"},
            {"name": "IsListElement",  "type": "Boolean", "access": "r",  "desc": "True if this field is part of a list control"},
            {"name": "IsPassword",     "type": "Boolean", "access": "r",  "desc": "True if the field masks its content (password field)"},
            {"name": "IsRequired",     "type": "Boolean", "access": "r",  "desc": "True if the field is mandatory"},
            {"name": "MaxLength",      "type": "Integer", "access": "r",  "desc": "Maximum number of characters accepted"},
            {"name": "Numerical",      "type": "Boolean", "access": "r",  "desc": "True if the field accepts only numeric input"},
            {"name": "Text",           "type": "String",  "access": "rw", "desc": "The field's current text value — set this to populate the field"},
        ],
        "methods": [
            {"name": "setFocus", "params": "", "returns": "", "desc": "Move input focus to this field"},
        ],
    },

    "GuiPasswordField": {
        "desc": (
            "A password entry field. Extends GuiTextField. "
            "The Text property always returns an empty string for security — "
            "you can write to it but not read back the value."
        ),
        "type_number": 32,
        "base": "GuiTextField",
        "category": "Text Controls",
        "properties": [],
        "methods": [],
    },

    "GuiLabel": {
        "desc": (
            "A read-only text label on a SAP screen. "
            "Can be a hotspot (clickable link) in some screens."
        ),
        "type_number": 30,
        "base": "GuiVComponent",
        "category": "Text Controls",
        "properties": [
            {"name": "CaretPosition", "type": "Integer", "access": "r",  "desc": "Cursor position (read-only for labels)"},
            {"name": "DisplayedText", "type": "String",  "access": "r",  "desc": "The text displayed on screen"},
            {"name": "IsHotspot",     "type": "Boolean", "access": "r",  "desc": "True if the label acts as a clickable link"},
            {"name": "IsListElement", "type": "Boolean", "access": "r",  "desc": "True if this label is part of a list"},
            {"name": "MaxLength",     "type": "Integer", "access": "r",  "desc": "Maximum character length of the label"},
            {"name": "Text",          "type": "String",  "access": "r",  "desc": "Label text (read-only)"},
        ],
        "methods": [
            {"name": "setFocus", "params": "", "returns": "", "desc": "Set focus to this label (useful for hotspot labels)"},
        ],
    },

    "GuiOkCodeField": {
        "desc": (
            "The transaction code / command field (OK-code field) in the standard toolbar. "
            "Typically accessed as session.findById('wnd[0]/tbar[0]/okcd')."
        ),
        "type_number": 35,
        "base": "GuiVComponent",
        "category": "Text Controls",
        "properties": [
            {"name": "Text",         "type": "String",  "access": "rw", "desc": "Current text — set to a transaction code (e.g. /nSE80) then press Enter"},
            {"name": "ShowDropdown", "type": "Boolean", "access": "rw", "desc": "Show the transaction history dropdown"},
        ],
        "methods": [
            {"name": "setFocus", "params": "", "returns": "", "desc": "Set focus to the command field"},
        ],
    },

    # ── Button controls ────────────────────────────────────────────────────

    "GuiButton": {
        "desc": (
            "A push button. Clicking it triggers the associated function code. "
            "Use press() to simulate a click."
        ),
        "type_number": 40,
        "base": "GuiVComponent",
        "category": "Button Controls",
        "properties": [
            {"name": "Text", "type": "String", "access": "r", "desc": "Button label text"},
        ],
        "methods": [
            {"name": "press",    "params": "", "returns": "", "desc": "Simulate a click on this button"},
            {"name": "setFocus", "params": "", "returns": "", "desc": "Set input focus to this button"},
        ],
    },

    "GuiCheckBox": {
        "desc": (
            "A check box control. Extends GuiButton. "
            "Toggle its Selected property to check or uncheck it."
        ),
        "type_number": 42,
        "base": "GuiButton",
        "category": "Button Controls",
        "properties": [
            {"name": "Selected", "type": "Boolean", "access": "rw", "desc": "True if the checkbox is checked"},
        ],
        "methods": [],
    },

    "GuiRadioButton": {
        "desc": (
            "A radio button within a group. Extends GuiButton. "
            "Select it by setting Selected = True; other buttons in the group deselect automatically."
        ),
        "type_number": 41,
        "base": "GuiButton",
        "category": "Button Controls",
        "properties": [
            {"name": "Selected", "type": "Boolean", "access": "rw", "desc": "True if this radio button is selected"},
        ],
        "methods": [],
    },

    # ── List and combo controls ────────────────────────────────────────────

    "GuiComboBox": {
        "desc": (
            "A dropdown select field. Use Key or Value to read or set the selected option. "
            "Entries contains the available choices."
        ),
        "type_number": 34,
        "base": "GuiVComponent",
        "category": "List Controls",
        "properties": [
            {"name": "Entries",   "type": "GuiCollection", "access": "r",  "desc": "Collection of available options (GuiComboBoxEntry objects)"},
            {"name": "Key",       "type": "String",        "access": "rw", "desc": "Internal key of the selected item — set this to change the selection"},
            {"name": "Required",  "type": "Boolean",       "access": "r",  "desc": "True if a selection is mandatory"},
            {"name": "ShowKey",   "type": "Boolean",       "access": "r",  "desc": "True if the key is displayed alongside the value"},
            {"name": "Text",      "type": "String",        "access": "rw", "desc": "Display text of the selected item"},
            {"name": "Value",     "type": "String",        "access": "rw", "desc": "Visible value of the selected item (alias for Text)"},
        ],
        "methods": [
            {"name": "setFocus", "params": "", "returns": "", "desc": "Set input focus to this field"},
        ],
    },

    "GuiListBox": {
        "desc": (
            "A list box (select list) that shows multiple items at once. "
            "Supports single and multiple selection."
        ),
        "type_number": 36,
        "base": "GuiVComponent",
        "category": "List Controls",
        "properties": [
            {"name": "Entries",        "type": "GuiCollection", "access": "r",  "desc": "All entries in the list"},
            {"name": "SelectedEntry",  "type": "GuiListBoxEntry","access": "r",  "desc": "Currently selected entry (single-selection mode)"},
            {"name": "SelectedEntries","type": "GuiCollection", "access": "r",  "desc": "All selected entries (multi-selection mode)"},
        ],
        "methods": [
            {"name": "setFocus", "params": "", "returns": "", "desc": "Set input focus"},
        ],
    },

    # ── Table controls ─────────────────────────────────────────────────────

    "GuiTable": {
        "desc": (
            "Classic ABAP table control (TC). Each row is a GuiTableRow, "
            "each cell is accessed via getCell(row, col). "
            "Scroll the table by modifying FirstVisibleRow."
        ),
        "type_number": 80,
        "base": "GuiVContainer",
        "category": "Grid & Table",
        "properties": [
            {"name": "Columns",          "type": "GuiCollection", "access": "r",  "desc": "Column descriptor objects"},
            {"name": "ColumnOrder",      "type": "Variant",       "access": "rw", "desc": "Array of column indices defining display order"},
            {"name": "CurrentRow",       "type": "Integer",       "access": "rw", "desc": "Zero-based index of the currently active row"},
            {"name": "FirstVisibleRow",  "type": "Integer",       "access": "r",  "desc": "Index of the first visible row (use to detect scroll state)"},
            {"name": "RowCount",         "type": "Integer",       "access": "r",  "desc": "Total number of data rows"},
            {"name": "RowsLeft",         "type": "Integer",       "access": "r",  "desc": "Rows not yet scrolled into view"},
            {"name": "Rows",             "type": "GuiCollection", "access": "r",  "desc": "Collection of visible GuiTableRow objects"},
            {"name": "TableFieldName",   "type": "String",        "access": "r",  "desc": "ABAP field name of the table control"},
            {"name": "VisibleRowCount",  "type": "Integer",       "access": "r",  "desc": "Number of rows currently visible on screen"},
        ],
        "methods": [
            {"name": "clearSelection",         "params": "",                             "returns": "",           "desc": "Deselect all rows"},
            {"name": "deleteRows",             "params": "selection",                    "returns": "",           "desc": "Delete the given row selection"},
            {"name": "deSelectAllRows",        "params": "",                             "returns": "",           "desc": "Deselect all rows"},
            {"name": "getCell",                "params": "row: Integer, column: Integer","returns": "GuiVComponent","desc": "Return the cell at the given row and column indices"},
            {"name": "getData",                "params": "",                             "returns": "",           "desc": "Trigger a data-refresh of the table"},
            {"name": "insertRows",             "params": "selection",                    "returns": "",           "desc": "Insert rows at the given selection"},
            {"name": "pressToolbarButton",     "params": "id: String",                  "returns": "",           "desc": "Press a table toolbar button by ID"},
            {"name": "pressToolbarContextButton","params": "id: String",                "returns": "",           "desc": "Press a table toolbar context button"},
            {"name": "selectAllRows",          "params": "",                             "returns": "",           "desc": "Select all rows"},
            {"name": "setCurrentCell",         "params": "row: Integer, col: Integer",  "returns": "",           "desc": "Move the cursor to the specified cell"},
        ],
    },

    "GuiGridView": {
        "desc": (
            "ALV grid view (used in most modern SAP reports). "
            "Supports sorting, filtering, row selection, and cell editing. "
            "Cell access uses (row: Integer, column: String) addressing."
        ),
        "type_number": 101,
        "base": "GuiVContainer",
        "category": "Grid & Table",
        "properties": [
            {"name": "ColumnCount",      "type": "Integer", "access": "r",  "desc": "Total number of columns"},
            {"name": "ColumnOrder",      "type": "Variant", "access": "rw", "desc": "Array of column names in display order"},
            {"name": "CurrentCellColumn","type": "String",  "access": "rw", "desc": "Column name of the currently active cell"},
            {"name": "CurrentCellRow",   "type": "Integer", "access": "rw", "desc": "Row index of the currently active cell"},
            {"name": "FirstVisibleRow",  "type": "Integer", "access": "rw", "desc": "Index of the first visible row — set to scroll the grid"},
            {"name": "FrozenColumnCount","type": "Integer", "access": "r",  "desc": "Number of columns frozen on the left (not scrolled horizontally)"},
            {"name": "RowCount",         "type": "Integer", "access": "r",  "desc": "Total number of data rows"},
            {"name": "SelectedRows",     "type": "Variant", "access": "rw", "desc": "Array of selected row indices"},
            {"name": "VisibleRowCount",  "type": "Integer", "access": "r",  "desc": "Number of rows currently visible on screen"},
        ],
        "methods": [
            {"name": "clearSelection",         "params": "",                                       "returns": "",     "desc": "Clear all row selections"},
            {"name": "clickCurrentCell",        "params": "",                                       "returns": "",     "desc": "Click the currently active cell"},
            {"name": "doubleClickCell",         "params": "row: Integer, column: String",           "returns": "",     "desc": "Double-click a cell to trigger its action"},
            {"name": "getCellValue",            "params": "row: Integer, column: String",           "returns": "String","desc": "Return the text value of a cell"},
            {"name": "getCellType",             "params": "row: Integer, column: String",           "returns": "String","desc": "Return the type name of a cell's content"},
            {"name": "getCellTooltip",          "params": "row: Integer, column: String",           "returns": "String","desc": "Return the tooltip text for a cell"},
            {"name": "getColumnTitles",         "params": "",                                       "returns": "Array","desc": "Return an array of all column header titles"},
            {"name": "modifyCell",              "params": "row: Integer, column: String, value: String","returns":"",  "desc": "Set the value of an editable cell"},
            {"name": "pressToolbarButton",      "params": "id: String",                             "returns": "",     "desc": "Press an ALV toolbar button by its function code ID"},
            {"name": "pressToolbarContextButton","params": "id: String",                            "returns": "",     "desc": "Press a toolbar split/context button"},
            {"name": "selectAllCells",          "params": "",                                       "returns": "",     "desc": "Select all cells in the grid"},
            {"name": "selectColumn",            "params": "column: String",                         "returns": "",     "desc": "Select an entire column by name"},
            {"name": "setCurrentCell",          "params": "row: Integer, column: String",           "returns": "",     "desc": "Move the cursor to the specified cell"},
            {"name": "getSelectedRows",         "params": "",                                       "returns": "Array","desc": "Return an array of currently selected row indices"},
            {"name": "getToolbarButtonCount",   "params": "",                                       "returns": "Integer","desc": "Number of buttons in the ALV toolbar"},
            {"name": "getToolbarButtonId",      "params": "index: Integer",                         "returns": "String","desc": "Function code ID of a toolbar button"},
            {"name": "getToolbarButtonText",    "params": "index: Integer",                         "returns": "String","desc": "Label text of a toolbar button"},
        ],
    },

    "GuiTableRow": {
        "desc": "One row within a GuiTable. Access its cells via the row's Children collection.",
        "type_number": 81,
        "base": "GuiContainer",
        "category": "Grid & Table",
        "properties": [
            {"name": "Selected", "type": "Boolean", "access": "rw", "desc": "True if this row is selected"},
        ],
        "methods": [],
    },

    # ── Tree control ────────────────────────────────────────────────────────

    "GuiTree": {
        "desc": (
            "A hierarchical tree control (used in object browsers, org structures, etc.). "
            "Nodes are addressed by their unique nodeKey string."
        ),
        "type_number": 90,
        "base": "GuiVContainer",
        "category": "Tree",
        "properties": [
            {"name": "CharHeight",          "type": "Integer", "access": "r",  "desc": "Height of one character in the tree font"},
            {"name": "CharWidth",           "type": "Integer", "access": "r",  "desc": "Width of one character in the tree font"},
            {"name": "HierarchicalColumns", "type": "Variant", "access": "r",  "desc": "Names of columns in a column tree variant"},
            {"name": "NodeCount",           "type": "Integer", "access": "r",  "desc": "Total number of nodes in the tree"},
            {"name": "SelectedNode",        "type": "String",  "access": "rw", "desc": "nodeKey of the currently selected node"},
            {"name": "TopNode",             "type": "String",  "access": "rw", "desc": "nodeKey of the topmost visible node"},
        ],
        "methods": [
            {"name": "collapseNode",         "params": "nodeKey: String",            "returns": "",     "desc": "Collapse a tree node to hide its children"},
            {"name": "defaultAction",        "params": "nodeKey: String",            "returns": "",     "desc": "Execute the default action for a node (e.g. double-click)"},
            {"name": "doubleClickItem",      "params": "nodeKey, fieldName",         "returns": "",     "desc": "Double-click a specific item within a node"},
            {"name": "expandNode",           "params": "nodeKey: String",            "returns": "",     "desc": "Expand a tree node to reveal its children"},
            {"name": "findNodeKeyByPath",    "params": "path: String",              "returns": "String","desc": "Find a node's key by its path string"},
            {"name": "getNodeChildrenCount", "params": "nodeKey: String",            "returns": "Integer","desc": "Return the number of direct children of a node"},
            {"name": "getNodeFirstChildKey", "params": "nodeKey: String",            "returns": "String","desc": "Return the nodeKey of the first child"},
            {"name": "getNodeNextSiblingKey","params": "nodeKey: String",            "returns": "String","desc": "Return the nodeKey of the next sibling"},
            {"name": "getNodeTextByKey",     "params": "nodeKey: String",            "returns": "String","desc": "Return the display text of a node"},
            {"name": "hierarchicalSelectItem","params": "nodeKey: String",           "returns": "",     "desc": "Select a node in hierarchical tree mode"},
            {"name": "pressButton",          "params": "nodeKey, fieldName",         "returns": "",     "desc": "Press a button within a tree node"},
            {"name": "selectItem",           "params": "nodeKey: String, fieldName: String","returns":"","desc": "Select a specific item within a column-tree node"},
            {"name": "selectNode",           "params": "nodeKey: String",            "returns": "",     "desc": "Select a node by its nodeKey"},
            {"name": "setCheckboxState",     "params": "nodeKey, fieldName, state",  "returns": "",     "desc": "Set a checkbox within a tree node"},
        ],
    },

    # ── Containers ─────────────────────────────────────────────────────────

    "GuiTabStrip": {
        "desc": "A tab control containing multiple GuiTab pages. Each tab is a child container.",
        "type_number": 91,
        "base": "GuiVContainer",
        "category": "Containers",
        "properties": [
            {"name": "Children",          "type": "GuiCollection", "access": "r",  "desc": "Collection of GuiTab objects"},
            {"name": "SelectedTab",       "type": "GuiTab",        "access": "r",  "desc": "Currently active tab"},
            {"name": "SelectedTabIndex",  "type": "Integer",       "access": "rw", "desc": "Zero-based index of the active tab — set to switch tabs programmatically"},
        ],
        "methods": [],
    },

    "GuiTab": {
        "desc": "One page (tab) within a GuiTabStrip. Call select() to activate it.",
        "type_number": 92,
        "base": "GuiVContainer",
        "category": "Containers",
        "properties": [
            {"name": "Text", "type": "String", "access": "r", "desc": "Label text shown on the tab header"},
        ],
        "methods": [
            {"name": "select", "params": "", "returns": "", "desc": "Activate (switch to) this tab"},
        ],
    },

    "GuiContainerShell": {
        "desc": "A generic container shell that groups child controls. Used for custom container layouts.",
        "type_number": 51,
        "base": "GuiVContainer",
        "category": "Containers",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Child elements within this container"},
        ],
        "methods": [],
    },

    "GuiScrollContainer": {
        "desc": "A scrollable container. Provides horizontal and vertical scrollbars around its content.",
        "type_number": 52,
        "base": "GuiVContainer",
        "category": "Containers",
        "properties": [
            {"name": "Children",            "type": "GuiCollection", "access": "r", "desc": "Child elements"},
            {"name": "HorizontalScrollbar", "type": "GuiScrollbar", "access": "r", "desc": "Horizontal scrollbar object"},
            {"name": "VerticalScrollbar",   "type": "GuiScrollbar", "access": "r", "desc": "Vertical scrollbar object"},
        ],
        "methods": [],
    },

    "GuiSimpleContainer": {
        "desc": "A lightweight container with no scrollbars. Groups child controls logically.",
        "type_number": 53,
        "base": "GuiVContainer",
        "category": "Containers",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Child elements within this container"},
        ],
        "methods": [],
    },

    "GuiSplitterShell": {
        "desc": "A splitter container that divides its area into resizable panes.",
        "type_number": 54,
        "base": "GuiVContainer",
        "category": "Containers",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Pane child elements"},
            {"name": "PanCount", "type": "Integer",       "access": "r", "desc": "Number of splitter panes"},
        ],
        "methods": [],
    },

    # ── Navigation & chrome ────────────────────────────────────────────────

    "GuiStatusBar": {
        "desc": (
            "The status bar at the bottom of a GuiMainWindow. "
            "Shows system messages. MessageType indicates severity: "
            "S=success, W=warning, E=error, A=aborted, I=information."
        ),
        "type_number": 36,
        "base": "GuiVComponent",
        "category": "Navigation & Chrome",
        "properties": [
            {"name": "MessageAsPopup",  "type": "Boolean", "access": "rw", "desc": "When True, messages are shown as pop-ups instead of in the status bar"},
            {"name": "MessageId",       "type": "String",  "access": "r",  "desc": "SAP message class ID"},
            {"name": "MessageNumber",   "type": "String",  "access": "r",  "desc": "SAP message number within the class"},
            {"name": "MessageParameter","type": "String",  "access": "r",  "desc": "First message substitution parameter"},
            {"name": "MessageType",     "type": "String",  "access": "r",  "desc": "Message type: S(uccess) W(arning) E(rror) A(borted) I(nfo)"},
            {"name": "Text",            "type": "String",  "access": "r",  "desc": "Full text of the current status message"},
        ],
        "methods": [],
    },

    "GuiMenubar": {
        "desc": "The menu bar at the top of a GuiMainWindow. Contains GuiMenu children.",
        "type_number": 111,
        "base": "GuiVContainer",
        "category": "Navigation & Chrome",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Top-level menu items (GuiMenu objects)"},
        ],
        "methods": [],
    },

    "GuiMenu": {
        "desc": "A menu or sub-menu. Can contain GuiMenuItem and further GuiMenu children.",
        "type_number": 112,
        "base": "GuiVContainer",
        "category": "Navigation & Chrome",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Child items and sub-menus"},
            {"name": "Text",     "type": "String",        "access": "r", "desc": "Menu label text"},
        ],
        "methods": [],
    },

    "GuiMenuItem": {
        "desc": "A single menu item. Call select() to activate it (equivalent to clicking it).",
        "type_number": 113,
        "base": "GuiVComponent",
        "category": "Navigation & Chrome",
        "properties": [
            {"name": "Accelerator", "type": "String",  "access": "r", "desc": "Keyboard shortcut (e.g. Ctrl+F1)"},
            {"name": "IsEnabled",   "type": "Boolean", "access": "r", "desc": "True if this menu item is currently enabled"},
            {"name": "Separator",   "type": "Boolean", "access": "r", "desc": "True if this is a separator line rather than an item"},
            {"name": "Text",        "type": "String",  "access": "r", "desc": "Menu item label"},
        ],
        "methods": [
            {"name": "select", "params": "", "returns": "", "desc": "Activate (click) this menu item"},
        ],
    },

    "GuiToolbar": {
        "desc": "The standard toolbar of a GuiMainWindow. Provides access to function buttons.",
        "type_number": 114,
        "base": "GuiVContainer",
        "category": "Navigation & Chrome",
        "properties": [
            {"name": "ButtonCount", "type": "Integer", "access": "r", "desc": "Total number of buttons in this toolbar"},
        ],
        "methods": [
            {"name": "getButtonId",      "params": "index: Integer", "returns": "String", "desc": "Function code ID of the button at the given index"},
            {"name": "getButtonText",    "params": "index: Integer", "returns": "String", "desc": "Label text of the button at the given index"},
            {"name": "getButtonTooltip", "params": "index: Integer", "returns": "String", "desc": "Tooltip text of the button at the given index"},
            {"name": "getButtonType",    "params": "index: Integer", "returns": "String", "desc": "Type string of the button (button, menu-button, toggle, separator)"},
            {"name": "pressButton",      "params": "id: String",     "returns": "",       "desc": "Press a toolbar button by its function code ID"},
            {"name": "pressContextButton","params": "id: String",    "returns": "",       "desc": "Open the context menu of a split-button by ID"},
        ],
    },

    # ── Base / abstract types ──────────────────────────────────────────────

    "GuiComponent": {
        "desc": (
            "Abstract base class for all SAP GUI Scripting objects. "
            "Every element in the session hierarchy inherits these properties."
        ),
        "type_number": -1,
        "base": None,
        "category": "Base Classes",
        "properties": [
            {"name": "ContainerType", "type": "Boolean",      "access": "r", "desc": "True if this object can contain child elements"},
            {"name": "Id",            "type": "String",       "access": "r", "desc": "Full path ID used in findById, e.g. wnd[0]/usr/txtField"},
            {"name": "Name",          "type": "String",       "access": "r", "desc": "Short element name (last segment of Id)"},
            {"name": "Parent",        "type": "GuiComponent", "access": "r", "desc": "The parent element in the object hierarchy"},
            {"name": "Type",          "type": "String",       "access": "r", "desc": "Type name string, e.g. GuiTextField"},
            {"name": "TypeAsNumber",  "type": "Integer",      "access": "r", "desc": "Numeric type code — useful for type-switch logic"},
        ],
        "methods": [],
    },

    "GuiVComponent": {
        "desc": (
            "Abstract base class for all visual (on-screen) elements. "
            "Adds position, size, text, tooltip, and focus capabilities to GuiComponent."
        ),
        "type_number": -1,
        "base": "GuiComponent",
        "category": "Base Classes",
        "properties": [
            {"name": "Changeable",     "type": "Boolean",        "access": "r",  "desc": "True if the element accepts user input"},
            {"name": "DefaultTooltip", "type": "String",         "access": "r",  "desc": "Tooltip from the ABAP field documentation"},
            {"name": "Height",         "type": "Integer",        "access": "r",  "desc": "Element height in pixels"},
            {"name": "IsListElement",  "type": "Boolean",        "access": "r",  "desc": "True if this element is part of a list/table control"},
            {"name": "Left",           "type": "Integer",        "access": "r",  "desc": "Left edge position relative to the parent container"},
            {"name": "Modified",       "type": "Boolean",        "access": "r",  "desc": "True if the user has modified the element's value"},
            {"name": "ParentFrame",    "type": "GuiFrameWindow", "access": "r",  "desc": "The owning frame window"},
            {"name": "ScreenLeft",     "type": "Integer",        "access": "r",  "desc": "Absolute screen X coordinate of the left edge"},
            {"name": "ScreenTop",      "type": "Integer",        "access": "r",  "desc": "Absolute screen Y coordinate of the top edge"},
            {"name": "Text",           "type": "String",         "access": "r",  "desc": "Display text (overridden as rw in editable subclasses)"},
            {"name": "Tooltip",        "type": "String",         "access": "r",  "desc": "Tooltip string shown on hover"},
            {"name": "Top",            "type": "Integer",        "access": "r",  "desc": "Top edge position relative to the parent container"},
            {"name": "Visible",        "type": "Boolean",        "access": "r",  "desc": "True if the element is currently visible on screen"},
            {"name": "Width",          "type": "Integer",        "access": "r",  "desc": "Element width in pixels"},
        ],
        "methods": [
            {"name": "setFocus",  "params": "",              "returns": "", "desc": "Set keyboard input focus to this element"},
            {"name": "dumpState", "params": "filename: String", "returns": "", "desc": "Deprecated — write element state to a file"},
        ],
    },

    "GuiContainer": {
        "desc": (
            "Abstract base class for non-visual container types "
            "(GuiApplication, GuiConnection, GuiSession). "
            "Adds the Children collection and findByName."
        ),
        "type_number": -1,
        "base": "GuiComponent",
        "category": "Base Classes",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Collection of direct child objects"},
        ],
        "methods": [],
    },

    "GuiVContainer": {
        "desc": (
            "Abstract base class for visual containers (windows, tab strips, container shells). "
            "Combines GuiVComponent (visual attributes) with GuiContainer (children). "
            "Adds findByName for locating nested elements."
        ),
        "type_number": -1,
        "base": "GuiVComponent",
        "category": "Base Classes",
        "properties": [
            {"name": "Children", "type": "GuiCollection", "access": "r", "desc": "Direct child elements of this container"},
        ],
        "methods": [
            {"name": "findByName",   "params": "name: String, type: String",   "returns": "GuiComponent", "desc": "Find a child element by its Name and Type"},
            {"name": "findByNameEx", "params": "name: String, type: String",   "returns": "GuiComponent", "desc": "Extended find — searches the entire subtree"},
        ],
    },

    "GuiCollection": {
        "desc": (
            "A read-only ordered collection of SAP GUI Scripting objects. "
            "Access elements by index via (i) or by ID string. "
            "Returned by Children properties throughout the API."
        ),
        "type_number": -1,
        "base": None,
        "category": "Base Classes",
        "properties": [
            {"name": "Count", "type": "Integer", "access": "r", "desc": "Number of elements in the collection"},
        ],
        "methods": [
            {"name": "Item",      "params": "index: Integer",  "returns": "GuiComponent", "desc": "Return the element at the given 0-based index"},
            {"name": "ElementAt", "params": "index: Integer",  "returns": "GuiComponent", "desc": "Alias for Item(index)"},
        ],
    },
}


# ---------------------------------------------------------------------------
# Category grouping (order is display order in the tree)
# ---------------------------------------------------------------------------

CATEGORIES: list[tuple[str, list[str]]] = [
    ("Application Layer", [
        "GuiApplication", "GuiConnection", "GuiSession", "GuiSessionInfo",
    ]),
    ("Windows", [
        "GuiFrameWindow", "GuiMainWindow", "GuiModalWindow", "GuiDialogShell",
    ]),
    ("Text Controls", [
        "GuiTextField", "GuiPasswordField", "GuiLabel", "GuiOkCodeField",
    ]),
    ("Button Controls", [
        "GuiButton", "GuiCheckBox", "GuiRadioButton",
    ]),
    ("List Controls", [
        "GuiComboBox", "GuiListBox",
    ]),
    ("Grid & Table", [
        "GuiTable", "GuiTableRow", "GuiGridView",
    ]),
    ("Tree", [
        "GuiTree",
    ]),
    ("Containers", [
        "GuiTabStrip", "GuiTab",
        "GuiContainerShell", "GuiScrollContainer",
        "GuiSimpleContainer", "GuiSplitterShell",
    ]),
    ("Navigation & Chrome", [
        "GuiStatusBar", "GuiMenubar", "GuiMenu", "GuiMenuItem", "GuiToolbar",
    ]),
    ("Base Classes", [
        "GuiComponent", "GuiVComponent",
        "GuiContainer", "GuiVContainer", "GuiCollection",
    ]),
]
