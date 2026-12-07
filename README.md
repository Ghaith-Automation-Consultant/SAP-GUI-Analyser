<div align="center">

# SAP-GUI-Analyser

### See every element on an SAP GUI screen, try it live, and turn what you do into Python.

A desktop IDE for SAP GUI Scripting, written in Python and PyQt6.<br>
Browse the live element tree, test actions on one control, record a flow, and keep the IDs you need.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-2a78d6)](#quick-start)
[![Platform: Windows](https://img.shields.io/badge/platform-Windows-2a78d6)](#quick-start)
[![UI: PyQt6](https://img.shields.io/badge/UI-PyQt6-2a78d6)](requirements.txt)
[![Try it without SAP](https://img.shields.io/badge/try%20it-without%20SAP-1baf7a)](#try-it-without-an-sap-system)

<img src="docs/assets/screenshots/analyzer.png" alt="Analyzer tab: the element tree of an SE16 results screen, the properties of the selected ALV grid, and a Get Cell Value action that returned 'SX'" width="860">

<sub>The Analyzer reading a live session: the ALV grid is selected and <b>Get Cell Value</b> has just returned row 0 of column <code>CARRID</code>.</sub>

</div>

> **Independent project.** SAP-GUI-Analyser is not affiliated with, endorsed by, or sponsored by SAP SE. SAP and SAP GUI are trademarks of SAP SE, used here only to describe interoperability.

## Why SAP-GUI-Analyser?

Writing an SAP GUI script usually means recording a flow, reading the generated VBScript, guessing the right element ID, and re-running everything to test one line. SAP-GUI-Analyser lets you look at the screen as the scripting API sees it, and try one element at a time.

| | SAP GUI's built-in recorder | SAP-GUI-Analyser |
|---|---|---|
| **Element IDs** | Only the ones your recording touched | The full live tree of every open session, with properties |
| **Testing one step** | Re-run the whole script | Pick an element and an action, click **Execute** |
| **Output** | VBScript | Python, or the raw VBScript |
| **Reusing IDs** | Copy them out of old scripts | A grouped Element Library with ready-to-paste code |
| **API reference** | SAP Help Portal, in a browser | Built in and searchable: 37 types, 154 properties, 78 methods |
| **What changed on screen** | Compare by eye | Screen Diff of two snapshots, property by property |

## What you get

- 🔍 **Analyzer:** every open session as a tree, with each element's ID, type, text, and position. Filter by ID, name, text, or type, and press F5 to refresh.
- ▶️ **Live actions:** 41 actions for 20 control types: read or set text, press buttons, tick checkboxes, pick combo-box entries, send virtual keys, and read or edit cells in tables, ALV grids, and trees. Each one runs against the element's own session.
- 🎯 **On-screen highlight:** a red frame marks the selected element on the SAP window, positioned correctly on scaled (high-DPI) displays.
- 📚 **Element Library:** save elements in named groups, add notes, export or import them as JSON, and copy generated Python for each one.
- ⏺️ **Recorder:** start SAP's own recorder from the app, then get the recording as clean Python: string literals, `&` joins, `_` line continuations, and method calls are all converted. Run or save the result.
- 📖 **API Viewer:** the SAP GUI Scripting API as a searchable reference, with read/write access, method signatures, and return types.
- 🔀 **Comparator:** a side-by-side diff of two scripts, or a Screen Diff of two captures that lists added, removed, and changed elements.
- 🎨 **Three themes:** Dark, Light, and SAP Blue, remembered between runs.

## See it in action

Each clip shows SAP-GUI-Analyser (right) working on a live session of [GUI Sandbox](#try-it-without-an-sap-system) (left), a local SAP GUI simulator with fictional data. Nothing in the sandbox is clicked by hand: every change comes from the Analyser.

**Inspect a screen, then drive it.** Refresh the tree, set the table name, send F7 and F8, and read a cell from the results grid.

<img src="docs/assets/videos/inspect-and-drive.gif" alt="The Analyzer reads the SE16 screen of GUI Sandbox, writes SFLIGHT into the table-name field, sends F7 and F8, then reads row 0 of column CARRID from the results grid: 'SX'" width="860">

<sub>Full resolution: <a href="docs/assets/videos/inspect-and-drive.mp4">inspect-and-drive.mp4</a></sub>

**Screen Diff.** Capture the selection screen, press F8, capture the results screen, and compare.

<img src="docs/assets/videos/screen-diff.gif" alt="Screen Diff: capture A on the SE16 selection screen, F8 in the sandbox, capture B on the results screen, then a list of added, removed and changed elements" width="860">

<sub>Full resolution: <a href="docs/assets/videos/screen-diff.mp4">screen-diff.mp4</a></sub>

**Run a converted recording.** The Recorder's Python runs in a new process and drives the session from SAP Easy Access to the flight list.

<img src="docs/assets/videos/run-a-script.gif" alt="The Recorder tab runs a converted SE16 recording; GUI Sandbox goes from Easy Access to the SFLIGHT results list" width="860">

<sub>Full resolution: <a href="docs/assets/videos/run-a-script.mp4">run-a-script.mp4</a></sub>

## Take a look

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/recorder.png" alt="Recorder tab showing a converted SE16 recording as Python"><br><b>Recorder</b>: an SE16 recording converted to Python, ready to run or save</td>
    <td width="50%"><img src="docs/assets/screenshots/element-library.png" alt="Element Library tab with two groups of saved elements and generated code for an ALV grid"><br><b>Element Library</b>: saved elements in groups, with generated code</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/api-viewer.png" alt="API Viewer showing the properties and methods of GuiGridView"><br><b>API Viewer</b>: properties and methods of <code>GuiGridView</code></td>
    <td width="50%"><img src="docs/assets/screenshots/comparator.png" alt="Screen Diff listing elements added and removed between the SE16 selection and results screens"><br><b>Screen Diff</b>: what changed between the SE16 selection and results screens</td>
  </tr>
</table>

<table>
  <tr>
    <td width="33%"><img src="docs/assets/screenshots/theme-dark.png" alt="Analyzer in the Dark theme"><br><b>Dark</b></td>
    <td width="33%"><img src="docs/assets/screenshots/theme-light.png" alt="Analyzer in the Light theme"><br><b>Light</b></td>
    <td width="33%"><img src="docs/assets/screenshots/theme-sap-blue.png" alt="Analyzer in the SAP Blue theme"><br><b>SAP Blue</b></td>
  </tr>
</table>

## How it works

All COM calls run on background threads. Each thread turns the live objects into plain Python snapshots before handing them to the UI, so the interface never blocks and COM objects never cross threads.

```mermaid
flowchart LR
    SAP["SAP GUI<br>GetObject SAPGUI"]

    subgraph workers["Background threads (COM)"]
        WALK["Tree walker"]
        ACT["Action runner"]
        REC["Recorder"]
    end

    SNAP[("SapElement<br>snapshots")]

    subgraph ui["PyQt6 desktop app"]
        AN["Analyzer"]
        LIB["Element Library"]
        RECT["Recorder tab"]
        CMP["Comparator"]
    end

    SAP --> WALK --> SNAP
    SNAP --> AN
    SNAP --> CMP
    AN --> LIB
    AN -- "element ID + action" --> ACT --> SAP
    REC -- "session.Record" --> SAP
    REC -- "VBScript → Python" --> RECT
```

## Quick start

```bash
git clone https://github.com/Ghaith-Automation-Consultant/SAP-GUI-Analyser.git
cd SAP-GUI-Analyser
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

You need Windows, Python 3.10 or later, and either SAP GUI for Windows with scripting enabled or [GUI Sandbox](#try-it-without-an-sap-system).

1. Open an SAP session, then press **Refresh (F5)** in the Analyzer.
2. Select an element to see its properties and highlight it on screen.
3. Pick an action, fill in its parameters, and click **Execute**.
4. Double-click an element to copy its ID, or click **Save to Library**.

### Enable SAP GUI scripting

- **In SAP GUI:** Options → Accessibility & Scripting → Scripting. Tick **Enable scripting**. Leave **Notify when a script attaches** on if you want to see each connection.
- **On the server:** an administrator sets the profile parameter `sapgui/user_scripting = TRUE`.

## Try it without an SAP system

[GUI Sandbox](https://github.com/Ghaith-Automation-Consultant/GUI_Sandbox) is a local simulator of the SAP GUI Scripting object model. It registers as `SAPGUI`, so SAP-GUI-Analyser connects to it exactly as it would to SAP GUI. Every screenshot and clip on this page was made that way, against fictional sample data.

```bash
# Terminal 1: start the sandbox (close SAP Logon first)
git clone https://github.com/Ghaith-Automation-Consultant/GUI_Sandbox.git
cd GUI_Sandbox
pip install -r requirements.txt
python main.py --env NL

# Terminal 2: start SAP-GUI-Analyser and press F5
python main.py
```

In the sandbox, open `SE16`, enter `SFLIGHT`, and press F7 then F8. In the Analyzer, select the results grid, choose **Get Cell Value**, and read row `0`, column `CARRID`.

GUI Sandbox doesn't implement recording, window handles or real screen coordinates, so use a real SAP GUI to try recording, the **Show** button and the on-screen highlight. Running a script from the Recorder works on both.

## From recording to Python

SAP's recorder writes VBScript. The Recorder tab converts each line and wraps it in a script that checks the connection and session first and restores input history at the end.

<table>
<tr><th>Recorded VBScript</th><th>Generated Python</th></tr>
<tr><td>

```vb
session.findById("wnd[0]").sendVKey 0
session.findById("wnd[0]/usr/ctxtP_FILE").text = "C:\temp\out.txt"
session.findById("wnd[0]/usr/txtNAME").text = "A" & _
    "B"
session.findById("wnd[0]/usr/cntlGRID1/shellcont/shell").setCurrentCell -1,"MATNR"
```

</td><td>

```python
session.findById("wnd[0]").sendVKey(0)
session.findById("wnd[0]/usr/ctxtP_FILE").text = "C:\\temp\\out.txt"
session.findById("wnd[0]/usr/txtNAME").text = "A" + "B"
session.findById("wnd[0]/usr/cntlGRID1/shellcont/shell").setCurrentCell(-1,"MATNR")
```

</td></tr>
</table>

## By the numbers

<table>
  <tr>
    <td align="center"><h3>6</h3>tools in one window</td>
    <td align="center"><h3>41</h3>live actions</td>
    <td align="center"><h3>37</h3>API types documented</td>
    <td align="center"><h3>3</h3>themes</td>
  </tr>
</table>

## Status and roadmap

**Works today**

- [x] Live element tree for every open session, with filter and properties
- [x] 41 actions, each run in the element's own session
- [x] Element Library with groups, notes, JSON import and export, and generated code
- [x] Recording through SAP's per-session recorder, converted to Python
- [x] Searchable API reference
- [x] Script diff and screen diff
- [x] Three themes, remembered between runs

**Coming next**

- [ ] Show a script's output and errors in the Recorder after **Run**
- [ ] Type colours in the Analyzer that adapt to the Light theme
- [ ] Automated tests and a packaged Windows build

## Project structure

```
main.py                 Entry point
core/
  sap_com.py            COM bridge: SapElement snapshots, session and ID helpers
  actions.py            Action catalogue and live dispatcher
  recorder.py           Per-session recording and the VBScript → Python converter
  sap_api_data.py       SAP GUI Scripting API reference data
ui/
  main_window.py        Main window and tabs
  analyzer_widget.py    Analyzer: tree, properties, actions, on-screen highlight
  elements_widget.py    Element Library
  recorder_widget.py    Recorder and code editor
  api_viewer_widget.py  API Viewer
  comparator_widget.py  Code diff and screen diff
  settings_widget.py    Theme choice and About
  themes.py             Dark, Light and SAP Blue stylesheets
  syntax.py             Python and VBScript highlighting
```

The Element Library is stored in `~/.sap_gui_analyser/elements.json`.

## Acknowledgements

Inspired by [Scripting Tracker](https://community.sap.com/t5/technology-blog-posts-by-members/scripting-tracker-development-tool-for-sap-gui-scripting/ba-p/13282144) by Stefan Schnell. The Python script template follows the structure of its Python/SAP GUI snippet.

## Author

**Ghaith ABDESSALEM** · [GitHub](https://github.com/Ghaith-Automation-Consultant)

## License

No license has been chosen yet. Until one is added, all rights are reserved by the author.
