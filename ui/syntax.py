"""Syntax highlighters for the code editor panels."""

from __future__ import annotations

import re
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat


def _fmt(color: str, bold: bool = False, italic: bool = False) -> QTextCharFormat:
    f = QTextCharFormat()
    f.setForeground(QColor(color))
    if bold:
        f.setFontWeight(QFont.Weight.Bold)
    if italic:
        f.setFontItalic(True)
    return f


class PythonHighlighter(QSyntaxHighlighter):
    """Catppuccin-tinted Python syntax highlighter."""

    _KEYWORDS = (
        r"\b(?:import|from|as|def|class|return|if|elif|else|not|None|True|False|"
        r"try|except|finally|raise|for|in|while|and|or|is|with|yield|pass|"
        r"break|continue|lambda|global|nonlocal|assert|del)\b"
    )
    _BUILTINS = r"\b(?:print|type|isinstance|len|str|int|float|bool|list|dict|set|tuple|open|range|enumerate)\b"
    _DECO    = r"@\w+"
    _TRIPLE_DQ = r'"""[\s\S]*?"""'
    _TRIPLE_SQ = r"'''[\s\S]*?'''"
    _STRING_DQ = r'"[^"\\]*(?:\\.[^"\\]*)*"'
    _STRING_SQ = r"'[^'\\]*(?:\\.[^'\\]*)*'"
    _COMMENT   = r"#[^\n]*"
    _NUMBER    = r"\b\d+\.?\d*\b"

    def __init__(self, document):
        super().__init__(document)
        self._rules = [
            (self._TRIPLE_DQ, _fmt("#a6e3a1")),          # strings (green)
            (self._TRIPLE_SQ, _fmt("#a6e3a1")),
            (self._STRING_DQ, _fmt("#a6e3a1")),
            (self._STRING_SQ, _fmt("#a6e3a1")),
            (self._COMMENT,   _fmt("#585b70", italic=True)),  # comments (grey)
            (self._KEYWORDS,  _fmt("#89b4fa", bold=True)),    # keywords (blue)
            (self._BUILTINS,  _fmt("#cba6f7")),               # builtins (purple)
            (self._DECO,      _fmt("#cba6f7")),
            (self._NUMBER,    _fmt("#fab387")),               # numbers (peach)
        ]
        self._compiled = [
            (QRegularExpression(pat), fmt) for pat, fmt in self._rules
        ]

    def highlightBlock(self, text: str):
        for rx, fmt in self._compiled:
            it = rx.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)


class VBScriptHighlighter(QSyntaxHighlighter):
    """Catppuccin-tinted VBScript syntax highlighter."""

    _KEYWORDS = (
        r"\b(?:If|Then|Else|ElseIf|End|Sub|Function|Set|Dim|ReDim|Const|"
        r"Not|IsObject|IsNull|GetObject|CreateObject|Call|Exit|On|Error|"
        r"Resume|Next|Do|While|Loop|For|Each|In|To|Step|With|"
        r"Select|Case|WScript|Nothing|Empty|Null|True|False)\b"
    )
    _STRING  = r'"[^"]*"'
    _COMMENT = r"'[^\n]*"
    _NUMBER  = r"\b\d+\.?\d*\b"

    def __init__(self, document):
        super().__init__(document)
        self._rules = [
            (self._STRING,  _fmt("#a6e3a1")),
            (self._COMMENT, _fmt("#585b70", italic=True)),
            (self._KEYWORDS, _fmt("#89b4fa", bold=True)),
            (self._NUMBER,  _fmt("#fab387")),
        ]
        self._compiled = [
            (QRegularExpression(pat, QRegularExpression.PatternOption.CaseInsensitiveOption), fmt)
            for pat, fmt in self._rules
        ]

    def highlightBlock(self, text: str):
        for rx, fmt in self._compiled:
            it = rx.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)
