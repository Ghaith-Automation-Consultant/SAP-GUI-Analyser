"""
SAP GUI recording engine.

Responsibilities
----------------
- Extract the action payload from a SAP VBS recording (skip the boilerplate
  ``If Not IsObject`` block that SAP prepends).
- Convert each VBS line to valid Python win32com syntax (parens on method
  calls, comment conversion).
- Wrap in the Python template that mirrors the Snippets.xml Python/SAPGUI
  "Main" boilerplate.
- Raw VBScript mode: return the file content unchanged.

Threading note
--------------
``start_recording`` and ``stop_recording`` take a live GuiSession and must be
called from a thread that has already called ``pythoncom.CoInitialize()``.
The ``RecorderWidget`` owns that thread; this module contains only pure
functions and the two COM helpers.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from typing import List


# ── SAP VBS boilerplate detection ──────────────────────────────────────────

# Lines that belong to the SAP recorder header/footer we always strip.
_BOILERPLATE_RE = re.compile(
    r"""
    IsObject\s*\(               |   # If Not IsObject(...) / WScript.Visible
    ^Set\s+SapGuiAuto           |
    ^Set\s+application          |
    ^Set\s+connection           |
    ^Set\s+session              |
    ^Set\s+WScript              |
    WScript\.Visible            |
    ^\s*End\s+If                |
    ^\s*$                           # blank lines (we add our own spacing)
    """,
    re.IGNORECASE | re.VERBOSE,
)


def _join_continuations(lines: List[str]) -> List[str]:
    """Join VBScript lines that end with the `` _`` continuation marker."""
    out: List[str] = []
    pending = ""
    for line in lines:
        s = line.rstrip()
        m = re.match(r"^(.*?)(?:^|\s)_$", s.strip())
        if m and not _in_string_at_end(m.group(1)):
            pending += m.group(1).strip() + " "
            continue
        out.append((pending + s.strip()) if pending else line)
        pending = ""
    if pending:
        out.append(pending.rstrip())
    return out


def _in_string_at_end(code: str) -> bool:
    """True if *code* ends inside an unterminated VBScript string literal."""
    return code.count('"') % 2 == 1


def _extract_actions(vbs_code: str) -> List[str]:
    """
    Return only the action lines from a SAP VBS recording.

    The SAP built-in recorder prepends a boilerplate block that checks
    whether SapGuiAuto / application / connection / session already exist;
    we skip everything up to the first ``session.findById`` (or similar)
    call and then collect the remaining non-boilerplate lines.
    """
    lines = _join_continuations(vbs_code.splitlines())
    actions: List[str] = []
    past_header = False

    for line in lines:
        s = line.strip()
        if not past_header:
            # Wait for the first actual scripting action
            if s.startswith("session.") or (
                s.startswith("application.") and "HistoryEnabled" not in s
            ):
                past_header = True
                actions.append(s)
        else:
            if not _BOILERPLATE_RE.search(s):
                actions.append(s)

    return actions


# ── VBS → Python line converter ────────────────────────────────────────────

_STR_RE = re.compile(r'"(?:[^"]|"")*"')
_MARK = "\x00{}\x00"
_MARK_RE = re.compile(r"\x00(\d+)\x00")


def _py_string(vbs_literal: str) -> str:
    r"""Turn a VBScript string literal into an equivalent Python literal.

    VBScript has no backslash escapes (``"C:\temp"`` is literal) and embeds
    a quote by doubling it; json.dumps produces a literal that Python reads
    back as exactly the same text.
    """
    return json.dumps(vbs_literal[1:-1].replace('""', '"'), ensure_ascii=False)


def _vbs_to_py_line(line: str) -> str:
    """
    Convert one SAP VBS recording line to its Python win32com equivalent.

    String literals are masked first so nothing inside them (``=``, ``&``,
    ``'``, spaces) is mistaken for code, then restored as Python literals.

    Rules (applied to the masked line)
    ----------------------------------
    1.  Empty → empty string; leading ``'`` comment → ``# …``.
    2.  Trailing ``' comment`` → ``  # comment``.
    3.  ``&`` (string concatenation) → ``+``; leading ``Call`` dropped.
    4.  Property assignment (``…prop = value``) → kept; win32com handles
        COM property sets transparently.
    5.  Method call without parens (``obj.method arg1, arg2``) →
        ``obj.method(arg1, arg2)``.
    6.  Bare trailing ``.method`` → ``.method()``.
    """
    s = line.strip()
    if not s:
        return ""
    if s.startswith("'"):
        return "# " + s[1:].lstrip()

    literals: List[str] = []

    def _mask(m: re.Match) -> str:
        literals.append(_py_string(m.group(0)))
        return _MARK.format(len(literals) - 1)

    code = _STR_RE.sub(_mask, s)

    comment = ""
    if "'" in code:
        code, _, rest = code.partition("'")
        code = code.rstrip()
        comment = "  # " + _MARK_RE.sub(lambda m: literals[int(m.group(1))], rest).strip()

    code = re.sub(r"^Call\s+", "", code, flags=re.IGNORECASE)
    code = re.sub(r"\s*&\s*", " + ", code)

    if re.match(r"^[^\s=]+\s*=(?!=)", code):
        pass                                            # rule 4
    else:
        m = re.match(r"^(\S*\.\w+)\s+(\S.*)$", code)
        if m:                                           # rule 5
            code = f"{m.group(1)}({m.group(2)})"
        elif re.match(r"^\S*\.\w+$", code):          # rule 6
            code += "()"

    code = _MARK_RE.sub(lambda m: literals[int(m.group(1))], code)
    return code + comment


# ── Python script template (matches Snippets.xml Python/SAPGUI "Main") ──────

_PY_HEADER = """\
#-Begin-----------------------------------------------------------------

import sys
import win32com.client


#-Sub Main--------------------------------------------------------------
def Main():

    try:

        SapGuiAuto = win32com.client.GetObject("SAPGUI")
        if not type(SapGuiAuto) == win32com.client.CDispatch:
            return

        application = SapGuiAuto.GetScriptingEngine
        if not type(application) == win32com.client.CDispatch:
            SapGuiAuto = None
            return

        application.HistoryEnabled = False

        connection = application.Children(0)
        if not type(connection) == win32com.client.CDispatch:
            application = None
            SapGuiAuto = None
            return

        if connection.DisabledByServer == True:
            return

        session = connection.Children(0)
        if not type(session) == win32com.client.CDispatch:
            return

        if session.Busy == True:
            return

        if session.Info.IsLowSpeedConnection == True:
            return

        #>Recorded actions<----------------------------------------------
"""

_PY_FOOTER = """\
        #>End of recording<---------------------------------------------

    except:
        print(sys.exc_info()[0])

    finally:
        application.HistoryEnabled = True
        session = None
        connection = None
        application = None
        SapGuiAuto = None


#-Main------------------------------------------------------------------
Main()

#-End-------------------------------------------------------------------
"""


def vbs_to_python(vbs_code: str) -> str:
    """
    Convert a SAP GUI VBScript recording to a ready-to-run Python script.

    The output template mirrors the Python/SAPGUI "Main" snippet from
    Snippets.xml verbatim (try/except/finally, null-checks, history flag).
    """
    actions = _extract_actions(vbs_code)
    body_lines: List[str] = []
    for a in actions:
        converted = _vbs_to_py_line(a)
        body_lines.append(("        " + converted) if converted else "")
    body = "\n".join(body_lines)
    return _PY_HEADER + body + "\n" + _PY_FOOTER


# ── COM recording control (call from a CoInitialize'd thread) ──────────────

def start_recording(session, tmp_file: str) -> None:
    """
    Start SAP's built-in recorder on *session*, writing VBScript to *tmp_file*.

    Recording is a per-session feature of the scripting API: set
    ``GuiSession.RecordFile`` and then ``GuiSession.Record = True``.
    GuiApplication has no record method.  Raises on failure.
    Must be called from a COM STA-initialised thread.
    """
    session.RecordFile = tmp_file
    session.Record = True


def stop_recording(session) -> None:
    """Stop recording on *session* (``GuiSession.Record = False``)."""
    session.Record = False


def default_temp_file() -> str:
    """Return the standard temp path used for recordings."""
    return os.path.join(tempfile.gettempdir(), "sap_st_recording.vbs")
