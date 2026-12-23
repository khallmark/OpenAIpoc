#!/usr/bin/env python3
"""The city comparison must catch a changed run and ignore where the player looked."""

import zipfile
from pathlib import Path

import oa_city_compare as compare

TRACE = ["tick=10 rng=1,2 v1=5,5,2", "tick=14 rng=1,2 v1=5,6,2", "tick=18 rng=1,2 v1=5,7,2"]


def save(path: Path, body: str) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("gamestate.xml", f"<state>{body}</state>")
    return path


def test_traces():
    assert compare.compare_traces(TRACE, list(TRACE)) is None
    extra_draw = [TRACE[0], TRACE[1].replace("rng=1,2", "rng=1,3"), TRACE[2]]
    difference = compare.compare_traces(TRACE, extra_draw)
    assert "last matching tick 10" in difference and "rng: 1,2 | 1,3" in difference
    assert "v1" not in difference
    assert "lengths differ" in compare.compare_traces(TRACE, TRACE[:2])


def test_saves(tmp_path):
    view = "<cityViewScreenCenter>{}</cityViewScreenCenter><fuel>{}</fuel>"
    a = save(tmp_path / "a", view.format(1, 7))
    assert compare.compare_saves(a, save(tmp_path / "b", view.format(2, 7))) is None
    assert "fuel" in compare.compare_saves(a, save(tmp_path / "c", view.format(1, 8)))
