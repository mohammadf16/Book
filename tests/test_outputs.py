"""The printed outputs of the book are the outputs of these programs."""
import os
import re
import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
TIMED = {                      # print seconds, or depend on the time limit
    "ch02_growth", "ch07_subtour",
    "ch05_log", "ch12_race", "ch13_race", "ch14_race", "ch15_race",
    "ch17_four", "ch17_race", "ch18_label", "ch19_arcs", "ch19_bucket", "ch19_speed",
    "ch20_cuts", "ch21_tree", "ch22_check", "ch22_enum", "ch22_growth",
    "ch23_dynamic", "ch23_learning", "ch24_bench", "ch24_ortools",
    "ch24_pyvrp"}
TIES = {"ch10_vrptw"}           # several plans of equal length: compare values
BOOK = {p.stem: p for p in ROOT.rglob("ch*.out")}
NAMES = sorted(set(BOOK) - TIMED)


@pytest.mark.parametrize("name", NAMES)
def test_output(name):
    runner = ["run.py", name] if (ROOT / "run.py").exists() else [name + ".py"]
    run = subprocess.run([sys.executable, *runner], cwd=ROOT, timeout=300,
                         capture_output=True, text=True, encoding="utf8",
                         env={**os.environ, "PYTHONIOENCODING": "utf8"})
    assert run.returncode == 0, run.stderr[-500:]
    mine, book = run.stdout, BOOK[name].read_text(encoding="utf8")
    if name in TIES:
        mine, book = (re.sub(r"\[\[.*\]\]", "", text) for text in (mine, book))
    assert mine.split() == book.split()
