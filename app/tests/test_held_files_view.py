"""The files a session holds are read as they are, a table with none waits, a file that cannot be read says why (`held_files_view`; Eve 2026-12-06, D-0970)."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import polars as pl

from app.modules.held_files_view import PREVIEW_ROWS, WAITING_LINE, held_file_blocks


class _Frame:
    def __init__(self, cols, rows):
        self.columns, self._rows, self.height = cols, rows, len(rows)

    def head(self, n):
        return _Frame(self.columns, self._rows[:n])

    def rows(self):
        return self._rows


class _Lazy:
    def __init__(self, frame):
        self.frame = frame

    def collect(self):
        return self.frame

    def head(self, n):
        return _Lazy(self.frame.head(n))

    def select(self, _expr):
        return SimpleNamespace(collect=lambda: SimpleNamespace(item=lambda: self.frame.height))


class _Orchestrator:
    def __init__(self, held, reads):
        self._held, self._reads = held, reads

    def session_files(self, recipe_id):
        return self._held

    def read_source(self, recipe_id, table):
        value = self._reads[table]
        if isinstance(value, Exception):
            raise value
        return _Lazy(value)


def _file(name):
    return SimpleNamespace(path=Path("/s/data/abc.tsv"), original_name=name)


def test_a_held_file_is_read_a_missing_one_waits_and_a_broken_one_says_why():
    many = _Frame(["a", "b"], [(i, None) for i in range(PREVIEW_ROWS + 5)])
    orch = _Orchestrator({"hamming": _file("h.tsv"), "bad": _file("b.tsv")}, {"hamming": many, "bad": ValueError("Source table 'bad' could not be read: x")})
    held, bad, waiting = held_file_blocks(orch, "r", ["hamming", "bad", "info"])
    assert held.file_name == "h.tsv" and held.columns == ("a", "b") and len(held.rows) == PREVIEW_ROWS and held.total_rows == PREVIEW_ROWS + 5
    assert held.rows[0] == ("0", "")      # a missing value is shown as an empty cell, never as the word None
    assert bad.file_name == "b.tsv" and "could not be read" in bad.problem and not bad.rows
    assert waiting.file_name is None and waiting.problem == WAITING_LINE


def test_no_file_held_gives_only_waiting_lines():
    blocks = held_file_blocks(_Orchestrator({}, {}), "r", ["x", "y"])
    assert [b.file_name for b in blocks] == [None, None] and all(b.problem == WAITING_LINE for b in blocks)


def test_a_real_tsv_gives_eight_rows_and_the_true_count_through_the_lazy_reader(tmp_path):
    tsv = tmp_path / "h.tsv"
    tsv.write_text("a\tb\n" + "".join(f"{i}\t{i * 2}\n" for i in range(PREVIEW_ROWS + 22)))

    class _Real(_Orchestrator):
        def read_source(self, recipe_id, table):
            return pl.scan_csv(tsv, separator="\t")

    (block,) = held_file_blocks(_Real({"t": SimpleNamespace(path=tsv, original_name="h.tsv")}, {}), "r", ["t"])
    assert block.total_rows == PREVIEW_ROWS + 22 and len(block.rows) == PREVIEW_ROWS and block.rows[0] == ("0", "0") and block.columns == ("a", "b")
