# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

**SAP-GUI-Analyser** — an open-source Python + PyQt6 IDE for SAP GUI scripting by Ghaith ABDESSALEM. It lets users browse live SAP screen elements, record scripts, save element libraries, test scripting actions, and run automation code. The `reference app/` directory contains closed-source reference binaries (read-only).

## Running the tool

```powershell
pip install -r requirements.txt
python main.py
```

Requires: Python 3.10+, Windows, SAP GUI for Windows with scripting enabled.

## Project structure

```
main.py                   Entry point
core/
  sap_com.py              COM bridge: SapElement dataclass + get_sap_tree()
  actions.py              Action catalogue (Param/Action) + execute_action() dispatcher
  recorder.py             VBScript recording engine + VBS→Python converter
  sap_api_data.py         Static SAP GUI Scripting API reference database
ui/
  main_window.py          QMainWindow, tab container
  analyzer_widget.py      Analyzer tab — element tree, properties, actions panel
  elements_widget.py      Element Library tab — save/organise elements, generate code
  recorder_widget.py      Recorder tab — SAP built-in recorder + code editor
  api_viewer_widget.py    API Viewer tab — browsable SAP scripting API reference
  comparator_widget.py    Comparator tab — code diff + screen element diff
  settings_widget.py      Settings tab — theme switcher, about
  themes.py               Dark / Light / SAP Blue Qt stylesheets
  syntax.py               QSyntaxHighlighter for Python and VBScript
reference app/            Closed-source reference binaries (read-only)
```

## Architecture

### Threading model

All COM calls live in a `QThread` subclass (`_SapWalker`) that calls `pythoncom.CoInitialize()` at start and `CoUninitialize()` on exit. The worker converts every COM object into a plain `SapElement` dataclass before emitting results back to the Qt main thread. **Never pass `win32com` dispatch objects across thread boundaries** — COM STA rules prohibit it.

### Data flow

```
QThread (_SapWalker)
  pythoncom.CoInitialize()
  get_sap_tree()           → walks COM hierarchy → List[SapElement]
  emit done(ok, msg, sessions)
→ AnalyzerWidget._on_data()  (Qt main thread)
  _build_tree_item()       → QTreeWidgetItem tree
  QTreeWidget populated
```

### SapElement

Pure-Python dataclass in `core/sap_com.py`. All fields are scalars (no COM refs). `get_element_properties()` returns the subset of fields worth displaying: text fields whenever non-empty, numeric/flag fields only when not at their default (0, -1, not changeable).

### Element IDs and sessions

`SapElement.id` comes from the COM `Id` property and is **absolute** (`/app/con[N]/ses[M]/wnd[0]/...`). Never hard-code `Children(0).Children(0)`; use the helpers in `core/sap_com.py` (call them from a COM-initialised thread):

- `get_scripting_engine()` — the live GuiApplication
- `session_for_id(app, id)` — session owning an absolute ID; else the active session; else the first
- `find_element(app, id)` — picks the owning session, then calls `session.findById(relative_id(id))`; the relative form works on real SAP GUI and on GUI Sandbox (which has no application-level `findById` or `ActiveSession`)
- `window_id_for(id)` — absolute ID of the containing window
- `relative_id(id)` — strips `/app/con[N]/ses[M]/`; use it for any generated code, since generated scripts call `session.findById("wnd[0]/...")`

`core.actions.execute_action(app, elem_id, ...)` takes the application, not a session.

### Recording

SAP recording is per session: `session.RecordFile = path` then `session.Record = True`; stop with `session.Record = False` (`core/recorder.py`). GuiApplication has no record method. `vbs_to_python()` masks VBScript string literals before converting a line (so `=`, `&`, `'` inside strings are safe), re-emits them as Python literals (VBScript has no backslash escapes), turns `&` into `+`, joins ` _` continuations, and parenthesises any method called without brackets.

### Highlight overlay

SAP's `ScreenLeft/ScreenTop/Width/Height` are physical pixels; Qt geometry is device-independent. `_native_to_logical()` in `ui/analyzer_widget.py` converts per monitor — keep it when touching the overlay.

### QThreads

Don't reassign a `self._*_thread` attribute while the old thread is still running (Qt aborts when a running QThread is destroyed); return early if `isRunning()`.

### Settings

Always get the settings store from `app_settings()` in `ui/settings_widget.py` (the registry by default). It honours `QSettings.defaultFormat()`, so tests must call `QSettings.setDefaultFormat(IniFormat)` and `setPath(...)` to a temp folder to keep the user's registry untouched. The Element Library is stored in `~/.sap_gui_analyser/elements.json`; tests must not call `_save_data()` against it.

### Screenshots

`docs/assets/screenshots/` holds the README images. They are captured by running the app against GUI Sandbox (a local SAP GUI simulator, `python main.py --env NL` in that repo) and grabbing each tab with `QWidget.grab()`. Use fictional sandbox data only — never screenshots of a live SAP system.

`docs/assets/videos/` holds the README clips (GIF for the page, MP4 at full resolution). Each frame puts the sandbox window (captured with `PrintWindow`, never the desktop) beside the Analyser (`QWidget.grab()`), with the Analyser driven step by step and the result values coming from the real calls.

### Filter

`AnalyzerWidget._apply_filter()` hides tree items that don't match (or whose subtree doesn't match) the filter string. Matching is checked against `id`, `text`, `name`, and `type` (case-insensitive).

## SAP GUI scripting conventions

All SAP GUI scripts follow the same object chain:

```
GetObject("SAPGUI")          → SapGuiAuto
  .GetScriptingEngine        → application   (set HistoryEnabled = False here)
    .Children(connIdx)       → connection    (check DisabledByServer)
      .Children(sessIdx)     → session       (check Busy, Info.IsLowSpeedConnection)
```

Generated scripts check each level before proceeding and restore `HistoryEnabled = True` in a `finally` block (see `_PY_HEADER` / `_PY_FOOTER` in `core/recorder.py`).

## Reference app (`reference app/`)

Closed-source binaries of the original "Tracker" tool, kept for reference only. **Read-only — not part of this Python project and not used at runtime.** It includes `Tracker.exe`, `Recorder.exe`, `Snippets.xml` (multi-language snippet library; the Python/SAPGUI "Main" snippet is the template for generated scripts), `COM.ps1`, C#/VB compile scripts, `Tracker.ini` and `Tracker.pdf` (manual). Consult it for behaviour to mirror; don't edit or build it.
