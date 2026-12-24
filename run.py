"""Run one program of the book from the root of this repository.

    python run.py                      list the programs
    python run.py ch12_savings         run a program
    python run.py ch22_check 5         arguments are passed on
    python run.py --compare ch12_savings    run and compare with the book
    python run.py --flat my_folder     copy everything into one flat folder
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {p.stem: p for p in sorted(ROOT.glob("programs/*/*.py"))}


def environment():
    """programs import each other by name, whatever folder they are in"""
    folders = sorted({str(p.parent) for p in FILES.values()})
    old = os.environ.get("PYTHONPATH")
    return {**os.environ, "PYTHONIOENCODING": "utf8",
            "PYTHONPATH": os.pathsep.join(folders + ([old] if old else []))}


def run(name, *args, **options):
    return subprocess.run([sys.executable, str(FILES[name]), *args],
                          cwd=ROOT, env=environment(), **options)


def flat(target):
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    for p in [*FILES.values(), *ROOT.glob("outputs/*.out")]:
        shutil.copy2(p, target)
    for name in ("data", "proofs"):
        shutil.copytree(ROOT / name, target / name, dirs_exist_ok=True)
    print("copied to", target.resolve())


def main(args):
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        for folder in sorted({p.parent for p in FILES.values()}):
            print(folder.name)
            print("   ", "  ".join(p.stem for p in sorted(folder.glob("*.py"))))
        return 0
    if args[0] == "--flat" and len(args) == 2:
        flat(args[1])
        return 0
    compare = args[0] == "--compare"
    name, *rest = args[1:] if compare else args
    name = Path(name).stem
    if name not in FILES:
        print(f"no program called {name}; 'python run.py' lists them all")
        return 2
    if not compare:
        return run(name, *rest).returncode
    book = ROOT / "outputs" / f"{name}.out"
    if not book.exists():
        print("the book prints no output of this program")
        return 2
    mine = run(name, stdout=subprocess.PIPE, text=True, encoding="utf8").stdout
    print(mine)
    same = mine.split() == book.read_text(encoding="utf8").split()
    print("same as the book" if same else
          "different from the book (seconds and time limits may differ)")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
