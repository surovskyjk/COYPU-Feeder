"""
Shared QSS builders for the few widgets the application stylesheet can't reach.

Nearly everything is styled centrally in ``theme_manager.buildStyleSheet``: the
one main action of a step carries ``primary``, a small button ``compact``, a
heading ``role="title"`` and a caption ``role="note"``. What is left over here
are the emphases whose colour changes as results arrive. Building them from
tokens in one place guarantees they all restyle together on a theme switch.
"""

from __future__ import annotations


def compact(button):
    """A small button inside a table or a tool row."""
    button.setProperty("compact", True)
    return button


def shrinkable(combo):
    """Let a combo box with long entries be narrower than its longest one, so
    it does not push the panel over its edge. The open list shows it whole."""
    from PySide6.QtWidgets import QComboBox
    combo.setSizeAdjustPolicy(
        QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    combo.setMinimumContentsLength(14)
    return combo


ICON_PROPERTY = "iconName"


def set_icon(button, name: str):
    """Put a line icon on *button* and remember it for the next theme switch."""
    from gui import icons
    button.setProperty(ICON_PROPERTY, name)
    button.setIcon(icons.makeIcon(name))
    return button


def panel_frame(t: dict) -> str:
    """A grouped read-out panel (metrics block)."""
    return (
        "QFrame {"
        f" background:{t['sunken']};"
        f" border:1px solid {t['line']};"
        f" border-radius:{t['radius']['panel']}px; }}"
    )


# ---------------------------------------------------------------------------
# Label colours
# ---------------------------------------------------------------------------

def _label(t: dict, colour: str, size: str) -> str:
    return f"color:{t[colour]}; font-size:{t['size'][size]}px;"


def muted_label(t: dict, size: str = "note") -> str:
    """Small caption text. *size* is a name from the manual."""
    return _label(t, "inkSoft", size)


def value_label(t: dict, size: str = "note") -> str:
    """A read-out value: normal text colour."""
    return _label(t, "ink", size)


def ok_label(t: dict, size: str = "note") -> str:
    return _label(t, "ok", size)


# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------

# From this step up the text is the heading of a panel.
TITLE_DELTA = 3


def bold_font(widget, delta: int = 0):
    """Bold *widget*. A label at least TITLE_DELTA larger than its text gets
    the title size of the manual, which has no sizes in between."""
    from PySide6.QtWidgets import QLabel
    if delta >= TITLE_DELTA and isinstance(widget, QLabel):
        widget.setProperty("role", "title")
        return widget
    f = widget.font()
    f.setBold(True)
    widget.setFont(f)
    return widget


# ---------------------------------------------------------------------------
# Semantic label roles
# ---------------------------------------------------------------------------

# Labels whose colour is re-set as results arrive (a deviation read-out, a
# pass/fail indicator) can't be registered with ThemedPanel.themed() - that
# would grow the registry on every update. They carry their meaning in a
# Qt dynamic property instead, so applyTheme can re-derive the colour.
ROLE_TOKEN = {
    "value":     "ink",
    "muted":     "inkSoft",
    "ok":        "ok",
    "warn":      "warning",
    "error":     "error",
    "title":     "ink",
    "separator": "line",
}

ROLE_PROPERTY = "colorRole"


def role_style(role: str, t: dict) -> str:
    """The stylesheet for a semantic role under the given tokens."""
    return f"color:{t[ROLE_TOKEN.get(role, 'ink')]};"


def set_role(widget, role: str, extra: str = ""):
    """Colour *widget* by role and remember the role for later restyling."""
    from gui.theme import current_tokens
    widget.setProperty(ROLE_PROPERTY, role)
    if extra:
        widget.setProperty("colorRoleExtra", extra)
    widget.setStyleSheet(role_style(role, current_tokens()) + extra)
    return widget


def set_state(field, state: str):
    """Mark a field "warning" or "error" the way the shared look draws it,
    "" takes the mark off."""
    if (field.property("state") or "") != state:
        field.setProperty("state", state)
        field.style().unpolish(field)
        field.style().polish(field)


# ---------------------------------------------------------------------------
# Live retheming
# ---------------------------------------------------------------------------

class ThemedPanel:
    """Mixin giving a panel an ``applyTheme`` built from registered widgets.

    Step panels create most of their captions as locals, so there is no
    attribute to reach for when the theme changes. ``themed()`` keeps the
    reference alongside the builder that produced its stylesheet, which is all
    ``applyTheme`` needs to restyle everything the panel owns.

    Mix in before the Qt base class::

        class Step1Find(ThemedPanel, QWidget):
            ...
            self.themed(hint, style_kit.muted_label)
    """

    def bolded(self, widget, delta: int = 0):
        """Bold *widget* now and again whenever the base font changes."""
        registry = self.__dict__.setdefault("_bolded_widgets", [])
        registry.append((widget, delta))
        return bold_font(widget, delta)

    def themed(self, widget, builder):
        """Style *widget* from the active tokens now, and again on every switch."""
        from gui.theme import current_tokens
        registry = self.__dict__.setdefault("_themed_widgets", [])
        registry.append((widget, builder))
        widget.setStyleSheet(builder(current_tokens()))
        return widget

    def _apply_registries(self, t: dict):
        """Re-run this panel's own registered builders. No recursion."""
        for widget, delta in self.__dict__.get("_bolded_widgets", ()):
            try:
                bold_font(widget, delta)
            except RuntimeError:
                pass

        for widget, builder in self.__dict__.get("_themed_widgets", ()):
            try:
                widget.setStyleSheet(builder(t))
            except RuntimeError:
                pass    # the underlying C++ widget is already gone

    def applyTheme(self, isDark=None, tokens: dict | None = None):
        """Restyle every registered widget (COYPU's dock convention)."""
        from gui.theme import current_tokens
        from PySide6.QtWidgets import QWidget
        t = tokens or current_tokens()

        self._apply_registries(t)

        for child in self.findChildren(QWidget):
            # Nested panels (the candidate cards inside Step 4, say) keep their
            # own registries, which this walk would otherwise never reach.
            if isinstance(child, ThemedPanel):
                child._apply_registries(t)

            # A cached QIcon is a pixmap in the old ink.
            icon_name = child.property(ICON_PROPERTY)
            if icon_name:
                set_icon(child, icon_name)

            # Role-tagged widgets restyle from their property, so labels that
            # are recoloured as results arrive stay correct too.
            role = child.property(ROLE_PROPERTY)
            if not role:
                continue
            try:
                extra = child.property("colorRoleExtra") or ""
                child.setStyleSheet(role_style(role, t) + extra)
            except RuntimeError:
                pass
