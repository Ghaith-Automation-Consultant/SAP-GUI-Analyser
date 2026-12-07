"""
SAP GUI COM bridge.

All public functions that touch COM must be called from a thread that has
already called pythoncom.CoInitialize() (STA).  The caller is responsible
for that setup.  Functions return only plain Python objects so results are
safe to hand to the Qt main thread.
"""

from __future__ import annotations

import re

import pythoncom
import win32com.client
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class SapElement:
    """Pure-Python snapshot of one SAP GUI scripting object."""
    id: str
    name: str
    type: str
    type_number: int
    text: str
    tooltip: str
    changeable: bool
    left: int
    top: int
    width: int
    height: int
    screen_left: int
    screen_top: int
    # Extra details available on some types
    description: str = ""
    # Children (only present for container types)
    children: List[SapElement] = field(default_factory=list)

    @property
    def label(self) -> str:
        """Human-readable label for the tree view."""
        return self.text or self.name or self.type


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get(obj, attr: str, default=None):
    try:
        v = getattr(obj, attr)
        return v if v is not None else default
    except Exception:
        return default


def _int(v, default: int = 0) -> int:
    try:
        return int(v)
    except Exception:
        return default


def _walk(com_obj) -> Optional[SapElement]:
    """Recursively snapshot a COM object and all its children."""
    try:
        elem = SapElement(
            id=_get(com_obj, "Id", ""),
            name=_get(com_obj, "Name", ""),
            type=_get(com_obj, "Type", ""),
            type_number=_int(_get(com_obj, "TypeAsNumber", -1), -1),
            text=_get(com_obj, "Text", ""),
            tooltip=_get(com_obj, "Tooltip", ""),
            changeable=bool(_get(com_obj, "Changeable", False)),
            left=_int(_get(com_obj, "Left", 0)),
            top=_int(_get(com_obj, "Top", 0)),
            width=_int(_get(com_obj, "Width", 0)),
            height=_int(_get(com_obj, "Height", 0)),
            screen_left=_int(_get(com_obj, "ScreenLeft", 0)),
            screen_top=_int(_get(com_obj, "ScreenTop", 0)),
            description=_get(com_obj, "DefaultTooltip", ""),
        )
    except Exception:
        return None

    # Walk children if this is a container
    try:
        coll = com_obj.Children
        count = coll.Count
        for i in range(count):
            child = _walk(coll(i))
            if child is not None:
                elem.children.append(child)
    except Exception:
        pass

    return elem


def _snapshot_session(session_com) -> Optional[SapElement]:
    """
    Wrap a GuiSession with richer info (system name, user, client) at the
    top level, then recurse into its children.
    """
    elem = _walk(session_com)
    if elem is None:
        return None

    # Enrich with session.Info data
    try:
        info = session_com.Info
        sys_name = _get(info, "SystemName", "")
        client = _get(info, "Client", "")
        user = _get(info, "User", "")
        prog = _get(info, "Program", "")
        tcode = _get(info, "Transaction", "")
        screen = _get(info, "ScreenNumber", "")
        extra = []
        if sys_name:
            extra.append(sys_name)
        if client:
            extra.append(f"CLT {client}")
        if user:
            extra.append(user)
        if tcode:
            extra.append(tcode)
        if extra:
            elem.text = " | ".join(extra)
        elem.description = f"Program: {prog}  Screen: {screen}"
    except Exception:
        pass

    return elem


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_sap_tree() -> Tuple[bool, str, List[SapElement]]:
    """
    Connect to the running SAP GUI and return a list of session element trees.

    Must be called from a COM-initialised thread.

    Returns
    -------
    (ok, message, sessions)
        ok      – True on success
        message – human-readable status or error
        sessions – list of SapElement (one per open SAP session)
    """
    try:
        sap_gui_auto = win32com.client.GetObject("SAPGUI")
    except Exception as exc:
        return False, f"SAP GUI not running or scripting disabled: {exc}", []

    try:
        app = sap_gui_auto.GetScriptingEngine
    except Exception as exc:
        return False, f"Cannot get scripting engine: {exc}", []

    sessions: List[SapElement] = []
    try:
        conn_coll = app.Children
        for i in range(conn_coll.Count):
            conn = conn_coll(i)
            try:
                sess_coll = conn.Children
                for j in range(sess_coll.Count):
                    elem = _snapshot_session(sess_coll(j))
                    if elem is not None:
                        sessions.append(elem)
            except Exception:
                pass
    except Exception as exc:
        return False, f"Error walking sessions: {exc}", []

    if not sessions:
        return False, "No open SAP sessions found", []

    return True, f"{len(sessions)} session(s) found", sessions


_SESSION_PREFIX_RE = re.compile(r"^/app/con\[(\d+)\]/ses\[(\d+)\]")
_WINDOW_PREFIX_RE = re.compile(r"^(/app/con\[\d+\]/ses\[\d+\]/wnd\[\d+\])")


def get_scripting_engine():
    """Return the live GuiApplication.  Call from a COM-initialised thread."""
    return win32com.client.GetObject("SAPGUI").GetScriptingEngine


def session_for_id(app, elem_id: str = ""):
    """
    Return the live GuiSession that owns *elem_id*.

    Element IDs read from the ``Id`` property are absolute
    (``/app/con[N]/ses[M]/wnd[0]/...``), so the owning session is taken
    from that prefix.  For relative or empty IDs, fall back to the active
    session, then to the first session of the first connection.
    """
    m = _SESSION_PREFIX_RE.match(elem_id or "")
    if m:
        return app.Children(int(m.group(1))).Children(int(m.group(2)))
    try:
        sess = app.ActiveSession
        if sess is not None:
            return sess
    except Exception:
        pass
    return app.Children(0).Children(0)


def find_element(app, elem_id: str):
    """Resolve an absolute or session-relative element ID to a live object.

    The owning session is picked from the ID, then the lookup uses the
    session-relative form (``wnd[0]/...``), which every SAP GUI Scripting
    implementation accepts.
    """
    sess = session_for_id(app, elem_id)
    rel = relative_id(elem_id)
    return sess.findById(rel) if rel else sess


def window_id_for(elem_id: str) -> str:
    """Return the absolute ID of the window containing *elem_id*."""
    m = _WINDOW_PREFIX_RE.match(elem_id or "")
    if m:
        return m.group(1)
    m = _SESSION_PREFIX_RE.match(elem_id or "")
    if m:
        return m.group(0) + "/wnd[0]"
    m = re.match(r"^(wnd\[\d+\])", elem_id or "")
    return m.group(1) if m else "wnd[0]"


def relative_id(elem_id: str) -> str:
    """Strip ``/app/con[N]/ses[M]/`` so the ID works with ``session.findById``."""
    return _SESSION_PREFIX_RE.sub("", elem_id or "").lstrip("/")


def get_element_properties(elem: SapElement) -> List[Tuple[str, str]]:
    """Return all displayable property pairs for a SapElement.

    Text fields are shown whenever they are non-empty, so a field whose
    value really is "0" or "No" still appears.  Numeric and flag fields are
    skipped when they hold their default (0, -1, not changeable).
    """
    text_props = [
        ("ID", elem.id),
        ("Name", elem.name),
        ("Type", elem.type),
        ("Text", elem.text),
        ("Tooltip", elem.tooltip),
        ("Description", elem.description),
    ]
    value_props = [
        ("Type Number", elem.type_number, -1),
        ("Changeable", elem.changeable, False),
        ("Left", elem.left, 0),
        ("Top", elem.top, 0),
        ("Width", elem.width, 0),
        ("Height", elem.height, 0),
        ("Screen Left", elem.screen_left, 0),
        ("Screen Top", elem.screen_top, 0),
        ("Children", len(elem.children), 0),
    ]
    out = [(k, str(v)) for k, v in text_props if v]
    for k, v, default in value_props:
        if v != default:
            out.append((k, "Yes" if v is True else str(v)))
    # Keep the original display order: Type Number right after Type.
    order = ["ID", "Name", "Type", "Type Number", "Text", "Tooltip",
             "Description", "Changeable", "Left", "Top", "Width", "Height",
             "Screen Left", "Screen Top", "Children"]
    return sorted(out, key=lambda kv: order.index(kv[0]))
