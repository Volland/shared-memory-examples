"""Check that this machine can run every example in the book.

Run from the repository root:  python3 examples/doctor.py
Uses only the standard library, so it runs before anything is installed.
"""
import importlib.util
import shutil
import subprocess
import sys

CHECKED_TG = "0.31.0"
CHECKED_TIRAMEMSU = "0.14.0"


def version_of(command):
    try:
        out = subprocess.run(command, capture_output=True, text=True, timeout=20)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return None


def main():
    rows, missing = [], []

    ok = sys.version_info >= (3, 9)
    rows.append(("Python 3.9+", ok, sys.version.split()[0],
                 "install Python 3.9 or later"))

    tg = version_of(["tg", "--version"]) if shutil.which("tg") else None
    rows.append(("Typed Graph CLI (tg)", tg is not None, tg or "not found",
                 f"npm install -g @typedgraph/cli@{CHECKED_TG}"))

    found = importlib.util.find_spec("tiramemsu") is not None
    version = "not found"
    if found:
        from importlib.metadata import version as package_version
        version = package_version("tiramemsu")
    rows.append(("Tiramemsu (Python)", found, version,
                 "python3 -m pip install -r requirements.txt"))

    for label, ok, detail, fix in rows:
        print(f"{'ok     ' if ok else 'MISSING'} {label:<24} {detail}")
        if not ok:
            missing.append(fix)

    print("\nOptional, for a live agent session:")
    for label, command, fix in [
        ("tiramemsu-mcp", "tiramemsu-mcp", "cargo install tiramemsu-mcp"),
        ("tm (Tiramemsu CLI)", "tm", "cargo install tiramemsu-cli"),
        ("Claude Code", "claude", "see https://claude.com/claude-code"),
    ]:
        state = "ok     " if shutil.which(command) else "absent "
        print(f"{state} {label:<24} {'' if shutil.which(command) else fix}")

    if missing:
        print("\nTo fix:")
        for fix in missing:
            print(f"  {fix}")
        return 1
    if tg and CHECKED_TG not in tg:
        print(f"\nNote: the book's output was checked with tg {CHECKED_TG}.")
    if version not in ("not found", CHECKED_TIRAMEMSU):
        print(f"\nNote: the book's output was checked with tiramemsu {CHECKED_TIRAMEMSU}.")
    print("\nReady. Run: make check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
