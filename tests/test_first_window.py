"""The first window stays inside the screen, whatever the scaling."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QRect

from gui.window import FRAME_HEIGHT, FRAME_WIDTH, first_window


# Full HD without the taskbar at 100, 125, 150 and 200 %, and a second screen
@pytest.mark.parametrize("screen", [
    QRect(0, 0, 1920, 1032), QRect(0, 0, 1536, 816), QRect(0, 0, 1280, 672),
    QRect(0, 0, 960, 492), QRect(-1536, 40, 1536, 816),
])
def test_the_frame_is_inside_the_screen(screen):
    first = first_window(screen, 1340, 820)
    frame = first.adjusted(0, 0, FRAME_WIDTH, FRAME_HEIGHT)
    assert screen.contains(frame)


def test_a_large_screen_keeps_the_usual_size():
    first = first_window(QRect(0, 0, 1920, 1032), 1340, 820)
    assert (first.width(), first.height()) == (1340, 820)
