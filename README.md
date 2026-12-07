# SAP-GUI-Analyser

An open-source Python + PyQt6 IDE for SAP GUI scripting by **Ghaith ABDESSALEM**. Browse live screen elements, test scripting actions, save an element library, record interactions, and run automation scripts — all from a single desktop tool.

## Requirements

- Windows 10/11
- Python 3.10+
- SAP GUI for Windows with scripting enabled
- An active SAP session (for Analyzer, Recorder, and Comparator features)

## Installation

Using a virtual environment is recommended:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Or without activating the venv:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Features

### Analyzer
Browse the live SAP GUI element tree for every open session. Select an element to see all its properties and test scripting actions against the live SAP session.

- Filter tree by ID, name, text, or type
- F5 / Refresh to re-scan all open sessions
- Red-border overlay highlights the selected element on screen
- **☆ Save to Library** — save any element to the Element Library tab
- **Actions panel** — pick an action applicable to the selected element type, fill in parameters, and click Execute to run it live (read text, set values, press buttons, send VKeys, grid/table/tree operations, and more)

### Element Library
A UiPath-style element catalogue. Save elements from the Analyzer to build a reusable library.

- Organise elements into named groups (create, rename, delete)
- Right-click context menu: Copy ID, Copy Code, Move to Group, Rename, Delete
- Double-click any element to copy its ID to the clipboard
- **Generated code** pane shows ready-to-paste Python snippets for the selected element
- Edit-in-place notes per element
- Export / Import library as JSON

### Recorder
Capture SAP GUI interactions and get a ready-to-run Python script.

1. Click **Start Recording** — SAP's built-in recorder captures every action.
2. Perform your steps in SAP (navigate, type, click, press Enter, …).
3. Click **Stop** — the converted Python code appears immediately.
4. Switch the **Language** dropdown between **Python** and **VBScript (raw)**.
5. **+ Session Info** inserts a comment with the current transaction, program, and screen.
6. **Run** executes the script in a new process. **Save** writes it to disk.

### API Viewer
Searchable reference browser for the entire SAP GUI Scripting API — 30+ types with all properties (name, type, read/write access) and methods (signature, return type, description). Filter by type name, property name, or method name.

### Comparator
Two modes:

- **Code Diff** — side-by-side unified diff between two script files or pasted code.
- **Screen Diff** — capture two SAP session snapshots and compare element trees; added (green), removed (red), and changed (amber) elements are listed with property-level diffs.

### Settings
Choose between three colour themes (Dark / Light / SAP Blue); the change applies instantly.

## Enabling SAP GUI scripting

In SAP GUI: **Options → Accessibility & Scripting → Scripting** — enable "Enable scripting" and "Notify when a script attaches".

On the server side, an administrator must set `sapgui/user_scripting = TRUE`.

## Architecture

**COM threading** — all COM calls run inside `QThread` subclasses that call `pythoncom.CoInitialize()` on entry and `CoUninitialize()` on exit. Only plain Python dataclasses (`SapElement`) are passed back to the Qt main thread via signals. COM dispatch objects never cross thread boundaries.

**Action execution** — `core/actions.py` defines a catalogue of `Action` objects keyed by type. `get_actions_for_type(type_str)` returns the subset relevant to any element. `execute_action(sess, elem_id, key, params)` runs a single action and returns a result string, called from `_ActionThread` in the Analyzer.

**VBS → Python conversion** — SAP's recorder outputs VBScript; `core/recorder.py` converts method calls (which need no parentheses in VBScript) to valid Python COM syntax and wraps action lines in the standard template.

**Element Library persistence** — saved elements are stored in `~/.sap_gui_analyser/elements.json` and loaded on startup.

## Project structure

```
main.py
requirements.txt
core/
  sap_com.py          COM bridge — SapElement dataclass, get_sap_tree()
  actions.py          Action catalogue + execute_action() dispatcher
  recorder.py         VBS→Python converter, recording helpers
  sap_api_data.py     Static API reference database
ui/
  main_window.py      QMainWindow, tab container
  analyzer_widget.py  Analyzer tab — tree, properties, action panel
  elements_widget.py  Element Library tab
  recorder_widget.py  Recorder tab
  api_viewer_widget.py API Viewer tab
  comparator_widget.py Comparator tab
  settings_widget.py  Settings tab
  themes.py           Dark / Light / SAP Blue Qt stylesheets
  syntax.py           QSyntaxHighlighter (Python + VBScript)
reference app/        Closed-source reference binaries (read-only)
```

## License

Open-source. The `reference app/` directory contains third-party binaries not covered by this project's license.
