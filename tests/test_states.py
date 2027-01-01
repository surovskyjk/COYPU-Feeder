"""Messages above the work and the words of lists that have nothing to show."""

import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import pytest
import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import (
    QApplication, QListWidget, QPushButton, QTableWidget, QWidget,
)

from gui import theme
from gui.app import S_CROSSSEC, S_EXPORT, S_VERTICAL, App
from gui.states import OUTDATED, EmptyNote, MessageBar, settle, tell


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    # As in main.py: the style is set before the first widget exists. Setting
    # it later repaints widgets of earlier tests that are half gone.
    theme.manager()
    return app


@pytest.fixture()
def host(qapp):
    window = QWidget()
    window.message_bar = MessageBar(window)
    window.inner = QWidget(window)
    return window


def test_no_window_stops_the_work_for_information():
    """A window opens only for a decision (gui/window.py)."""
    for path in SRC.rglob("*.py"):
        assert "QMessageBox" not in path.read_text(encoding="utf-8"), path


def test_a_hint_replaces_the_last_one_and_a_failure_stays(host):
    tell(host.inner, "error", "The search failed.", key="search")
    tell(host.inner, "warning", "First")
    tell(host.inner, "warning", "Second")
    bar = host.message_bar
    assert bar.message() == "Second" and bar.message("search")
    settle(host.inner)
    assert bar.message() == "" and bar.message("search")
    settle(host.inner, "search")
    assert not bar.isVisibleTo(host)


def test_a_message_says_its_level_in_words_and_keeps_the_details(host):
    tell(host.inner, "error", "No server answered.\nhost a: 504\nhost b: 429")
    row = host.message_bar.row()
    assert row.accessibleName().startswith("Error: ")
    assert row.label.text() == "No server answered."
    assert "host b: 429" in row.label.toolTip()
    assert not row._sign.pixmap().isNull()


def test_the_action_may_replace_its_own_message(host):
    calls = []

    def again():
        calls.append(1)
        settle(host.inner, "x")
    tell(host.inner, "error", "Failed.", key="x", action=("Try again", again))
    host.message_bar.row("x").action.click()
    assert calls == [1] and host.message_bar.row("x") is None


def test_a_deleted_message_does_not_take_its_window_along(qapp):
    """The action often calls a method of the window. Deleting the message
    released the last hold on it, and the window deleted the message again."""
    window = QWidget()
    window.message_bar = MessageBar(window)
    tell(window, "error", "Failed.", key="x",
         action=("Try again", lambda: settle(window, "x")))
    window.message_bar.row("x").action.click()
    del window
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def test_without_a_main_window_nothing_happens(qapp):
    alone = QWidget()
    tell(alone, "warning", "x")
    settle(alone)


def test_an_empty_list_says_why(qapp):
    for make, fill in ((QListWidget, lambda v: v.addItem("a")),
                       (lambda: QTableWidget(0, 1), lambda v: v.setRowCount(1))):
        view = make()
        note = EmptyNote(view, "Nothing yet.")
        assert note.isVisibleTo(view)
        fill(view)
        assert not note.isVisibleTo(view)
        view.setRowHidden(0, True)
        note.say("Nothing matches.")
        assert note.isVisibleTo(view) and note.text() == "Nothing matches."
        # The list goes with its last name, not when Python tidies up later
        gone = []
        view.destroyed.connect(lambda: gone.append(1))
        del view, note
        assert gone


# ---------------------------------------------------------------------------
# In the app. `App()` cannot be made offscreen, so its methods run unbound.
# ---------------------------------------------------------------------------

def _app(**more):
    base = dict(message_bar=MessageBar(), log_panel=MagicMock(),
                step8_vertical=MagicMock(), _tracks=["t"], _elements=[], _profile=None,
                _on_save_project_as=MagicMock(), _on_open_project=MagicMock(),
                _collect_state=dict, _set_dirty=MagicMock(), _push_recent=MagicMock(),
                statusBar=MagicMock())
    base.update(more)
    app = SimpleNamespace(**base)
    app._heights_are_old = lambda: App._heights_are_old(app)
    return app


def test_nothing_to_save_is_a_hint(qapp):
    app = _app(_tracks=[])
    assert App._save_project(app, "x.coypuf") is False
    assert "Load a line first" in app.message_bar.message()


def test_a_failed_save_stays_until_it_works(qapp, monkeypatch):
    import project_io
    app = _app()

    def full(path, state):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(project_io, "save_project", full)
    assert App._save_project(app, "/x/y.coypuf") is False
    said = app.message_bar.message("save")
    assert "was not saved to /x/y.coypuf. No space left on device." in said
    app.message_bar.row("save").action.click()
    app._on_save_project_as.assert_called_once()
    app.message_bar.settle()
    assert app.message_bar.message("save")
    monkeypatch.setattr(project_io, "save_project", lambda path, state: None)
    assert App._save_project(app, "/x/y.coypuf") is True
    assert app.message_bar.message("save") == ""


def test_a_missing_project_is_said_above_the_work(qapp):
    app = _app()
    App._load_project(app, "/nowhere/x.coypuf")
    assert "/nowhere/x.coypuf" in app.message_bar.message("open")


def test_old_heights_are_marked_where_they_are_used(qapp):
    import numpy as np
    from geometry.profile import make_default_profile
    line = {"type": "Line", "start": [0.0, 0.0], "end": [100.0, 0.0],
            "length": 100.0, "sta_start": 0.0, "direction_rad": 0.0}
    profile = make_default_profile([line], {})
    profile.s, profile.z_raw = np.array([0.0, 100.0]), np.array([200.0, 201.0])
    app = _app(_elements=[line], _profile=profile)
    App._show_old_heights(app, S_VERTICAL)
    assert app.message_bar.message(OUTDATED) == ""
    app._elements = [dict(line, length=120.0)]
    App._show_old_heights(app, S_VERTICAL)
    assert app.message_bar.message(OUTDATED).startswith("Out of date")
    App._show_old_heights(app, S_EXPORT)
    assert "old heights" in app.message_bar.message(OUTDATED)
    App._show_old_heights(app, S_CROSSSEC)
    assert app.message_bar.message(OUTDATED) == ""


# ---------------------------------------------------------------------------
# In the steps
# ---------------------------------------------------------------------------

@pytest.fixture()
def find(host):
    from gui.steps.step1_find import Step1Find
    host.step = Step1Find()
    host.step.setParent(host)
    return host.step


def test_the_button_ignores_a_list_that_is_gone(qapp, capsys):
    from gui.steps.step1_find import _needs_a_line
    button, lines = QPushButton(), QListWidget()
    _needs_a_line(button, lines)
    lines.addItem("092")
    lines.setCurrentRow(0)
    assert button.isEnabled()
    lines.clear()
    assert not button.isEnabled()
    shiboken6.delete(lines)
    assert "already deleted" not in capsys.readouterr().err


def test_a_failed_fetch_offers_another_try(host, find, monkeypatch):
    asked = []
    monkeypatch.setattr(find, "_do_fetch", asked.append)
    find._on_fetch_failed(3128446, "No server answered.\nhost: 504")
    host.message_bar.row("fetch").action.click()
    assert asked == [3128446]


def test_a_wrong_relation_id_marks_the_field(host, find):
    find._rel_edit.setText("abc")
    find._fetch_by_relation()
    assert find._rel_edit.property("state") == "error"
    assert "whole number" in host.message_bar.message()
    find._rel_edit.textEdited.emit("1")
    assert find._rel_edit.property("state") == ""


def test_fetch_waits_for_a_selected_line_and_says_so(find):
    assert not find._fetch_btn.isEnabled() and find._fetch_btn.toolTip()
    find._on_search_results([{"id": 1, "name": "092"}])
    find._results_list.setCurrentRow(0)
    assert find._fetch_btn.isEnabled() and not find._fetch_btn.toolTip()
    find._on_search_results([])
    assert not find._fetch_btn.isEnabled()
    assert find._results_empty.text().startswith("No line found")


def test_export_without_a_file_marks_the_field(host):
    from gui.steps.step7_export import Step7Export
    host.step = step = Step7Export()
    step.setParent(host)
    step._start_export()
    assert step._path_edit.property("state") == "error"
    step._path_edit.setText("a.xml")
    step._on_failed("Permission denied.")
    assert "a.xml failed. Permission denied." in host.message_bar.message("export")
    assert step._start_btn.isEnabled()
