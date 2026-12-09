"""Topo Cleaner style module: every colour, font, space and rule in one place.

Nothing outside this module names a colour. The dialog asks for a token
(``color("accent")``), a role font (``font("body")``) or a spacing step
(``space("m")``), and the stylesheet is generated from the active theme, so a
theme switch reaches the whole dialog at once.

Four themes ship: ``light`` (the default, the palette Topo Cleaner has always
used), ``sand`` (warm light), ``midnight`` (dark slate) and ``contrast`` (black
ground, bright ink, for field use). Every theme defines every token;
``validate()`` checks that.

The module imports no Qt at import time. Qt is imported inside the helpers that
need it, so the palette and the stylesheet can be inspected without a
QApplication.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Scales. One spacing scale and one type scale for the whole dialog.
# ---------------------------------------------------------------------------

SPACE_SCALE = {"xs": 4, "s": 6, "m": 10, "l": 14, "xl": 20, "xxl": 28}

#: Pixel sizes. 96 dpi: 8pt is about 11px, 9.5pt about 13px, 19pt about 25px.
TYPE_SCALE = {
    "micro": 11,      # captions, table headers, chips
    "small": 11,      # hints, notes
    "body": 13,       # labels, inputs, body copy
    "lead": 15,       # card titles
    "title": 25,      # header title
    "stat": 24,       # stat card number
    "badge": 12,      # card number badge
}

SPACING = {
    "page": SPACE_SCALE["xl"],      # dialog margin
    "gap": SPACE_SCALE["l"],        # between cards
    "tight": SPACE_SCALE["s"],      # inside a row
    "card": SPACE_SCALE["l"],       # card padding
    "radius": 12,                   # card corner
    "radius_small": 7,              # input corner
}

TEXT_FAMILIES = (
    "Inter", "Noto Sans", "Segoe UI", "DejaVu Sans", "Helvetica Neue", "Arial", "sans-serif",
)
NUMERAL_FAMILIES = ("DejaVu Sans Mono", "Noto Sans Mono", "Menlo", "Consolas", "Liberation Mono")

# ---------------------------------------------------------------------------
# Tokens
# ---------------------------------------------------------------------------

TOKEN_NAMES: Tuple[str, ...] = (
    "window",          # dialog background
    "surface",         # cards, panels
    "surface_alt",     # inputs, table header
    "surface_sunken",  # sunken ground
    "surface_raised",  # hover / pressed
    "border",
    "border_strong",
    "text",
    "muted",
    "dim",
    "accent",          # the teal the plugin is built around
    "accent_text",
    "accent_soft",
    "deep",            # the navy secondary button
    "deep_text",
    "deep_hover",
    "danger",
    "danger_text",
    "danger_border",
    "danger_soft",
    "header_from",     # header gradient start
    "header_to",       # header gradient end
    "header_text",
    "header_muted",
    "header_dim",
    "ver_bg",          # version tag
    "ver_text",
    "badge_bg",        # card number badge
    "badge_text",
    "success",
    "success_soft",
    "warning",
    "warning_soft",
    "error",
    "error_soft",
    "info",
    "info_soft",
    "grid",
    "focus",
    "selection_bg",
    "selection_text",
    "scroll_handle",
    "scroll_hover",
    "row_line",        # table row separator
    "header_row_bg",
    "header_row_fg",
    "chip_change_bg",  # WILL CHANGE chip
    "chip_change_fg",
    "chip_neutral_bg",  # NO CHANGE chip
    "chip_neutral_fg",
    "chip_skip_bg",    # SKIPPED chip
    "chip_skip_fg",
)

THEMES: Dict[str, Dict[str, str]] = {
    # Default: the palette Topo Cleaner has always used, tuned to sit beside
    # QGIS's own light interface.
    "light": {
        "window": "#F3F6FA",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "surface_sunken": "#EEF2F7",
        "surface_raised": "#F1F5F9",
        "border": "#E2E8F0",
        "border_strong": "#CBD5E1",
        "text": "#0F172A",
        "muted": "#475569",
        "dim": "#64748B",
        "accent": "#0F766E",
        "accent_text": "#FFFFFF",
        "accent_soft": "#E6F4F2",
        "deep": "#0B1F3A",
        "deep_text": "#FFFFFF",
        "deep_hover": "#12325A",
        "danger": "#B91C1C",
        "danger_text": "#FFFFFF",
        "danger_border": "#FCA5A5",
        "danger_soft": "#FEF2F2",
        "header_from": "#0B1F3A",
        "header_to": "#0F5E7A",
        "header_text": "#FFFFFF",
        "header_muted": "#A9C4D8",
        "header_dim": "#8FB3CC",
        "ver_bg": "#5EEAD4",
        "ver_text": "#0B1F3A",
        "badge_bg": "#0F766E",
        "badge_text": "#FFFFFF",
        "success": "#15803D",
        "success_soft": "#DCFCE7",
        "warning": "#B45309",
        "warning_soft": "#FEF3C7",
        "error": "#B91C1C",
        "error_soft": "#FEE2E2",
        "info": "#1D4ED8",
        "info_soft": "#E0E7FF",
        "grid": "#F1F5F9",
        "focus": "#0F766E",
        "selection_bg": "#CCFBF1",
        "selection_text": "#0F172A",
        "scroll_handle": "#CBD5E1",
        "scroll_hover": "#94A3B8",
        "row_line": "#F1F5F9",
        "header_row_bg": "#F8FAFC",
        "header_row_fg": "#475569",
        "chip_change_bg": "#DCFCE7",
        "chip_change_fg": "#166534",
        "chip_neutral_bg": "#F1F5F9",
        "chip_neutral_fg": "#475569",
        "chip_skip_bg": "#FEF3C7",
        "chip_skip_fg": "#92400E",
    },
    # Warm light: paper rather than screen.
    "sand": {
        "window": "#F5EFE3",
        "surface": "#FFFDF7",
        "surface_alt": "#FBF6EC",
        "surface_sunken": "#F3ECDD",
        "surface_raised": "#F7EDDC",
        "border": "#DED2BD",
        "border_strong": "#C4B498",
        "text": "#2B2419",
        "muted": "#6B5F4D",
        "dim": "#75684F",
        "accent": "#8A5A12",
        "accent_text": "#FFFDF7",
        "accent_soft": "#F6E8CD",
        "deep": "#3A2A14",
        "deep_text": "#FFFDF7",
        "deep_hover": "#4E3A1D",
        "danger": "#9B1C1C",
        "danger_text": "#FFFDF7",
        "danger_border": "#D8A79F",
        "danger_soft": "#F8E3DD",
        "header_from": "#3A2A14",
        "header_to": "#7A5218",
        "header_text": "#FFFDF7",
        "header_muted": "#D8C6A6",
        "header_dim": "#C0AC8A",
        "ver_bg": "#F2C14E",
        "ver_text": "#2B2419",
        "badge_bg": "#8A5A12",
        "badge_text": "#FFFDF7",
        "success": "#3F6B2B",
        "success_soft": "#E9F2E0",
        "warning": "#8A5A00",
        "warning_soft": "#FBEFD4",
        "error": "#9B1C1C",
        "error_soft": "#F8E3DD",
        "info": "#255E78",
        "info_soft": "#E3EDF1",
        "grid": "#E6DBC7",
        "focus": "#B07C1F",
        "selection_bg": "#F2E3C6",
        "selection_text": "#3A2D16",
        "scroll_handle": "#CDBD9F",
        "scroll_hover": "#B5A281",
        "row_line": "#EFE6D5",
        "header_row_bg": "#F7EFE0",
        "header_row_fg": "#6B5F4D",
        "chip_change_bg": "#E9F2E0",
        "chip_change_fg": "#2F5A20",
        "chip_neutral_bg": "#F1EADC",
        "chip_neutral_fg": "#6B5F4D",
        "chip_skip_bg": "#FBEFD4",
        "chip_skip_fg": "#7A4E00",
    },
    # Dark, neutral slate.
    "midnight": {
        "window": "#0E1217",
        "surface": "#151B21",
        "surface_alt": "#1B222A",
        "surface_sunken": "#090C10",
        "surface_raised": "#212B34",
        "border": "#2A333C",
        "border_strong": "#3F4B57",
        "text": "#E6EAEE",
        "muted": "#9AA5B1",
        "dim": "#7F8B97",
        "accent": "#4FB3A2",
        "accent_text": "#07110F",
        "accent_soft": "#20363A",
        "deep": "#2E4250",
        "deep_text": "#EAF2F6",
        "deep_hover": "#3A5464",
        "danger": "#E0736A",
        "danger_text": "#180B0A",
        "danger_border": "#7A3B36",
        "danger_soft": "#351D1C",
        "header_from": "#0B1014",
        "header_to": "#16303A",
        "header_text": "#E6EAEE",
        "header_muted": "#9AA5B1",
        "header_dim": "#7F8B97",
        "ver_bg": "#4FB3A2",
        "ver_text": "#07110F",
        "badge_bg": "#2F8F80",
        "badge_text": "#04100E",
        "success": "#6ECF9F",
        "success_soft": "#163027",
        "warning": "#E3B34A",
        "warning_soft": "#332A12",
        "error": "#E0736A",
        "error_soft": "#351D1C",
        "info": "#6FB2D8",
        "info_soft": "#162A35",
        "grid": "#232B33",
        "focus": "#4FB3A2",
        "selection_bg": "#26404A",
        "selection_text": "#EAF4F2",
        "scroll_handle": "#3D4854",
        "scroll_hover": "#4E5B69",
        "row_line": "#212930",
        "header_row_bg": "#1B222A",
        "header_row_fg": "#9AA5B1",
        "chip_change_bg": "#163027",
        "chip_change_fg": "#8FE3BC",
        "chip_neutral_bg": "#1B222A",
        "chip_neutral_fg": "#9AA5B1",
        "chip_skip_bg": "#332A12",
        "chip_skip_fg": "#F0C869",
    },
    # Black ground, bright ink: a laptop in the field.
    "contrast": {
        "window": "#000000",
        "surface": "#0B0D0F",
        "surface_alt": "#12161A",
        "surface_sunken": "#000000",
        "surface_raised": "#1A2026",
        "border": "#4A525A",
        "border_strong": "#6D767F",
        "text": "#FFFFFF",
        "muted": "#C9D1D9",
        "dim": "#9AA3AC",
        "accent": "#FFD166",
        "accent_text": "#000000",
        "accent_soft": "#332A10",
        "deep": "#1A2026",
        "deep_text": "#FFFFFF",
        "deep_hover": "#2A333C",
        "danger": "#FF6B6B",
        "danger_text": "#000000",
        "danger_border": "#FF6B6B",
        "danger_soft": "#3A0B0B",
        "header_from": "#000000",
        "header_to": "#1F1F1F",
        "header_text": "#FFFFFF",
        "header_muted": "#C9D1D9",
        "header_dim": "#9AA3AC",
        "ver_bg": "#FFD166",
        "ver_text": "#000000",
        "badge_bg": "#FFD166",
        "badge_text": "#000000",
        "success": "#7BFFB0",
        "success_soft": "#052E1A",
        "warning": "#FFD166",
        "warning_soft": "#332A05",
        "error": "#FF6B6B",
        "error_soft": "#3A0B0B",
        "info": "#7CC4FF",
        "info_soft": "#062434",
        "grid": "#3A424A",
        "focus": "#FFD166",
        "selection_bg": "#3A424A",
        "selection_text": "#FFFFFF",
        "scroll_handle": "#6D767F",
        "scroll_hover": "#9AA3AC",
        "row_line": "#2A333C",
        "header_row_bg": "#12161A",
        "header_row_fg": "#C9D1D9",
        "chip_change_bg": "#052E1A",
        "chip_change_fg": "#7BFFB0",
        "chip_neutral_bg": "#12161A",
        "chip_neutral_fg": "#FFFFFF",
        "chip_skip_bg": "#332A05",
        "chip_skip_fg": "#FFD166",
    },
}

THEME_ORDER: Tuple[str, ...] = ("light", "sand", "midnight", "contrast")
DEFAULT_THEME = "light"

THEME_LABELS = {
    "light": "Light",
    "sand": "Sand",
    "midnight": "Midnight",
    "contrast": "High contrast",
}

THEME_HINTS = {
    "light": "Light: matches the QGIS light interface.",
    "sand": "Sand: warm paper tones.",
    "midnight": "Midnight: dark slate.",
    "contrast": "High contrast: black ground, bright ink, for the field.",
}


class ThemeError(ValueError):
    """Raised when a theme is incomplete or unknown."""


def missing_tokens(key: str) -> List[str]:
    """Return the tokens a theme does not define (empty when it is complete)."""
    theme = THEMES.get(key)
    if theme is None:
        return ["<theme %s>" % key]
    return [name for name in TOKEN_NAMES if not theme.get(name)]


def validate() -> None:
    """Raise :class:`ThemeError` unless every theme defines every token."""
    problems = []
    for key in THEME_ORDER:
        for name in missing_tokens(key):
            problems.append("%s: %s" % (key, name))
    if set(THEMES) != set(THEME_ORDER):
        problems.append("THEME_ORDER does not match THEMES")
    if DEFAULT_THEME not in THEMES:
        problems.append("DEFAULT_THEME is not defined")
    if problems:
        raise ThemeError("; ".join(problems))


validate()

_active = DEFAULT_THEME


def theme_keys() -> Tuple[str, ...]:
    """Return the theme keys in display order."""
    return THEME_ORDER


def theme_label(key: str) -> str:
    """Return the display name of a theme."""
    return THEME_LABELS.get(key, key)


def theme_hint(key: str) -> str:
    """Return the tooltip of a theme."""
    return THEME_HINTS.get(key, "")


def current_key() -> str:
    """Return the active theme key."""
    return _active


def set_theme(key: str) -> None:
    """Make ``key`` the active theme.

    Raises:
        ThemeError: When the key is unknown.
    """
    global _active
    if key not in THEMES:
        raise ThemeError("unknown theme: %s" % key)
    _active = key


def is_valid(key: str) -> bool:
    """Return True when ``key`` names a complete theme."""
    return key in THEMES and not missing_tokens(key)


def tokens() -> Dict[str, str]:
    """Return the active theme's token table."""
    return THEMES[_active]


def color(name: str) -> str:
    """Return one colour token as ``#rrggbb``."""
    value = THEMES[_active].get(name)
    if not isinstance(value, str):
        raise KeyError("no colour token named %r" % name)
    return value


def space(step: str) -> int:
    """Return a spacing step in pixels."""
    return SPACE_SCALE[step]


def _luminance(hex_colour: str) -> float:
    base = hex_colour.lstrip("#")
    red, green, blue = int(base[0:2], 16), int(base[2:4], 16), int(base[4:6], 16)
    return 0.299 * red + 0.587 * green + 0.114 * blue


def is_dark() -> bool:
    """Return True when the active theme is a dark one."""
    return _luminance(color("window")) < 128


def status_colors(status: str) -> Tuple[str, str]:
    """Return the (background, ink) pair for a preview status chip."""
    pairs = {
        "CHANGE": (color("chip_change_bg"), color("chip_change_fg")),
        "NO_CHANGE": (color("chip_neutral_bg"), color("chip_neutral_fg")),
        "SKIPPED": (color("chip_skip_bg"), color("chip_skip_fg")),
    }
    return pairs.get(status, (color("surface_alt"), color("text")))


# ---------------------------------------------------------------------------
# Qt helpers. Qt is imported here, not at module import.
# ---------------------------------------------------------------------------

def qcolor(name: str):
    """Return a :class:`QColor` for a token name or a literal colour string."""
    from qgis.PyQt.QtGui import QColor

    if name.startswith("#"):
        return QColor(name)
    return QColor(color(name))


def _font_weight(bold: bool):
    """Weight for the running Qt: QFont.Weight in Qt6, flat members in Qt5.

    Both are looked up by name; naming either one directly breaks the other.
    """
    from qgis.PyQt.QtGui import QFont

    name = "DemiBold" if bold else "Normal"
    group = getattr(QFont, "Weight", None)
    weight = getattr(group, name, None) if group is not None else None
    if weight is not None:
        return weight
    legacy = getattr(QFont, name, None)
    if legacy is not None:
        return legacy
    return 63 if bold else 50  # numeric fallback, same values as QFont


def font(role: str = "body", bold: bool = False):
    """Return the QFont for a type-scale role."""
    from qgis.PyQt.QtGui import QFont

    size = TYPE_SCALE.get(role, TYPE_SCALE["body"])
    result = QFont()
    families = NUMERAL_FAMILIES if role == "stat" else TEXT_FAMILIES
    if hasattr(result, "setFamilies"):
        result.setFamilies([f for f in families if f != "sans-serif"])
    else:  # pragma: no cover - Qt5 without setFamilies
        result.setFamily(families[0])
    result.setPixelSize(int(size))
    result.setWeight(_font_weight(bold))
    return result


# ---------------------------------------------------------------------------
# Stylesheet
# ---------------------------------------------------------------------------

_TEMPLATE = """
/* ---------------------------------------------------------------- base */
QDialog#TopoDlg {
    background: %(window)s;
    color: %(text)s;
}
QWidget { color: %(text)s; }
QLabel { color: %(text)s; background: transparent; font-size: %(body)spx; }

/* ---------------------------------------------------------------- header */
QFrame#header {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 %(header_from)s, stop:1 %(header_to)s);
    border: none;
}
QLabel#appTitle { color: %(header_text)s; font-size: %(title)spx; font-weight: 700; }
QLabel#appSub   { color: %(header_muted)s; font-size: %(body)spx; }
QLabel#authorCap { color: %(header_dim)s; font-size: %(micro)spx; font-weight: 600; letter-spacing: 1px; }
QLabel#authorName { color: %(header_text)s; font-size: %(lead)spx; font-weight: 700; }
QLabel#verTag {
    color: %(ver_text)s; background: %(ver_bg)s; border-radius: 9px;
    font-size: %(micro)spx; font-weight: 700; padding: 2px 9px;
}

/* ---------------------------------------------------------------- cards */
QFrame#card {
    background: %(surface)s; border: 1px solid %(border)s;
    border-radius: %(radius)spx;
}
QLabel#badge {
    background: %(badge_bg)s; color: %(badge_text)s; border-radius: 12px;
    font-weight: 700; font-size: %(badge)spx;
}
QLabel#cardTitle { font-size: %(lead)spx; font-weight: 700; color: %(text)s; }
QLabel#fieldLabel { color: %(muted)s; font-size: %(small)spx; font-weight: 600; }
QLabel#hint { color: %(dim)s; font-size: %(small)spx; }
QLabel#warn { color: %(warning)s; font-size: %(small)spx; font-weight: 600; }

/* ---------------------------------------------------------------- inputs */
QComboBox, QLineEdit, QDoubleSpinBox {
    background: %(surface_alt)s; border: 1px solid %(border_strong)s;
    border-radius: %(radius_small)spx; padding: 6px 9px; color: %(text)s;
    min-height: 20px; font-size: %(body)spx;
    selection-background-color: %(accent)s; selection-color: %(accent_text)s;
}
QComboBox:hover, QLineEdit:hover, QDoubleSpinBox:hover { border-color: %(accent)s; }
QComboBox:focus, QLineEdit:focus, QDoubleSpinBox:focus {
    border: 1px solid %(focus)s; background: %(surface)s;
}
QComboBox QAbstractItemView {
    background: %(surface)s; color: %(text)s; border: 1px solid %(border_strong)s;
    selection-background-color: %(selection_bg)s; selection-color: %(selection_text)s;
}
QCheckBox, QRadioButton { color: %(text)s; font-size: %(body)spx; spacing: 8px; }

/* Qt6 collapses the spin box text field when ButtonSymbols.NoButtons is set,
   so the arrows are removed here instead and the edit field keeps its width.
   Do not remove this rule, and keep QDoubleSpinBox out of any rule that sets a
   width on the inner edit field. */
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    width: 0px; height: 0px; border: none; padding: 0px; margin: 0px;
}

/* ---------------------------------------------------------------- theme switch */
QLabel#themeCap {
    color: %(header_dim)s; font-size: %(micro)spx; font-weight: 600; letter-spacing: 1px;
}
QComboBox#themeCombo {
    background: %(header_from)s; color: %(header_text)s;
    border: 1px solid %(header_muted)s; border-radius: %(radius_small)spx;
    padding: 4px 8px; min-height: 20px; font-size: %(small)spx; font-weight: 600;
}
QComboBox#themeCombo:hover { border-color: %(ver_bg)s; }
QComboBox#themeCombo QAbstractItemView {
    background: %(surface)s; color: %(text)s; border: 1px solid %(border_strong)s;
    selection-background-color: %(selection_bg)s; selection-color: %(selection_text)s;
}

/* ---------------------------------------------------------------- buttons */
QPushButton {
    background: %(surface)s; color: %(text)s; border: 1px solid %(border_strong)s;
    border-radius: 8px; padding: 8px 18px; font-weight: 600; font-size: %(body)spx;
}
QPushButton:hover { background: %(surface_raised)s; border-color: %(accent)s; }
QPushButton:pressed { background: %(accent_soft)s; }
QPushButton:disabled { background: %(surface_raised)s; color: %(dim)s; border-color: %(border)s; }
QPushButton#primary {
    background: %(accent)s; color: %(accent_text)s; border: 1px solid %(accent)s;
}
QPushButton#primary:hover { background: %(focus)s; border-color: %(focus)s; }
QPushButton#primary:pressed { background: %(accent_soft)s; color: %(text)s; }
QPushButton#primary:disabled {
    background: %(surface_raised)s; border-color: %(border)s; color: %(dim)s;
}
QPushButton#accent {
    background: %(deep)s; color: %(deep_text)s; border: 1px solid %(deep)s;
}
QPushButton#accent:hover { background: %(deep_hover)s; border-color: %(deep_hover)s; }
QPushButton#accent:disabled {
    background: %(surface_raised)s; border-color: %(border)s; color: %(dim)s;
}
QPushButton#danger { color: %(danger)s; border: 1px solid %(danger_border)s; background: %(surface)s; }
QPushButton#danger:hover { background: %(danger_soft)s; }
QPushButton#danger:disabled {
    color: %(dim)s; border-color: %(border)s; background: %(surface_raised)s;
}
QPushButton#flat { background: transparent; border: none; color: %(accent)s; padding: 8px 12px; }
QPushButton#flat:hover { background: %(accent_soft)s; }

/* ---------------------------------------------------------------- stat chips */
QFrame#stat {
    background: %(surface)s; border: 1px solid %(border)s; border-radius: 10px;
}
QLabel#statTitle { color: %(dim)s; font-size: %(micro)spx; font-weight: 700; letter-spacing: 1px; }
QLabel#statVal { font-size: %(stat)spx; font-weight: 700; color: %(text)s; }
QLabel#statValChange { font-size: %(stat)spx; font-weight: 700; color: %(success)s; }
QLabel#statValSkip { font-size: %(stat)spx; font-weight: 700; color: %(warning)s; }
QLabel#statValClean { font-size: %(stat)spx; font-weight: 700; color: %(muted)s; }

/* ---------------------------------------------------------------- progress */
QProgressBar {
    background: %(grid)s; border: none; border-radius: 3px;
    max-height: 6px; min-height: 6px;
}
QProgressBar::chunk { background: %(accent)s; border-radius: 3px; }

/* ---------------------------------------------------------------- table */
QTableWidget {
    background: %(surface)s; border: 1px solid %(border)s; border-radius: 10px;
    gridline-color: %(grid)s; color: %(text)s; font-size: %(body)spx;
    selection-background-color: %(selection_bg)s; selection-color: %(selection_text)s;
    alternate-background-color: %(surface_alt)s;
}
QTableWidget::item { padding: 6px 8px; border-bottom: 1px solid %(row_line)s; }
QTableWidget::item:selected {
    background: %(selection_bg)s; color: %(selection_text)s;
}
QHeaderView::section {
    background: %(header_row_bg)s; color: %(header_row_fg)s; border: none;
    border-bottom: 1px solid %(border)s; padding: 9px 8px;
    font-weight: 700; font-size: %(small)spx;
}
/* Status chips: the word carries the meaning, the colour reinforces it.
   The chip is a QLabel cell widget so the fill is drawn by the stylesheet in
   every theme instead of by the item delegate. */
QLabel#statusChip {
    border-radius: 9px; padding: 2px 8px; margin: 4px 6px;
    font-weight: 700; font-size: %(micro)spx;
}
QLabel#statusChip[tsStatus="CHANGE"] {
    background: %(chip_change_bg)s; color: %(chip_change_fg)s;
}
QLabel#statusChip[tsStatus="NO_CHANGE"] {
    background: %(chip_neutral_bg)s; color: %(chip_neutral_fg)s;
}
QLabel#statusChip[tsStatus="SKIPPED"] {
    background: %(chip_skip_bg)s; color: %(chip_skip_fg)s;
}
QTableCornerButton::section { background: %(header_row_bg)s; border: none; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: %(scroll_handle)s; border-radius: 4px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: %(scroll_hover)s; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: %(scroll_handle)s; border-radius: 4px; min-width: 28px; }
QScrollBar::handle:horizontal:hover { background: %(scroll_hover)s; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollArea { background: transparent; border: none; }
QWidget#leftPane { background: transparent; }

/* ---------------------------------------------------------------- footer */
QFrame#footer { background: %(surface)s; border-top: 1px solid %(border)s; }
QLabel#footText { color: %(dim)s; font-size: %(small)spx; }
QLabel#footAuthor { color: %(text)s; font-size: %(small)spx; font-weight: 700; }
QLabel#status { color: %(muted)s; font-size: %(body)spx; }
"""


def stylesheet() -> str:
    """Return the stylesheet for the active theme."""
    values: Dict[str, object] = {name: color(name) for name in TOKEN_NAMES}
    for name, size in TYPE_SCALE.items():
        values[name] = size
    values["radius"] = SPACING["radius"]
    values["radius_small"] = SPACING["radius_small"]
    return _TEMPLATE % values


def font_families_css() -> str:
    """Return the font stack as a CSS font-family list."""
    return ", ".join('"%s"' % name for name in TEXT_FAMILIES if name != "sans-serif") + ", sans-serif"
