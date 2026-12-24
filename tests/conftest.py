"""Run every test from the root; programs import each other by name."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
for folder in sorted({p.parent for p in ROOT.rglob("*.py")
                      if p.stem in ("sepidar", "race") or p.stem[:2] == "ch"}):
    sys.path.insert(0, str(folder))


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: takes more than a minute")


def pytest_runtest_logreport(report):
    """on GitHub, show the reason of a failure on the summary page"""
    if report.failed and os.environ.get("GITHUB_ACTIONS"):
        text = str(report.longrepr)[-1500:]
        for old, new in (("%", "%25"), ("\r", "%0D"), ("\n", "%0A")):
            text = text.replace(old, new)
        print(f"\n::error title={report.nodeid}::{text}")
