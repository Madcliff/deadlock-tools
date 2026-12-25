#!/usr/bin/env python3
"""Build dist/DeadlockTools-Linux-x64.tar.gz: the combined editor with its own Python, so nothing needs installing.

    python3 scripts/build_linux.py PYTHON_DIR

PYTHON_DIR is a relocatable CPython (python-build-standalone), for example from:

    uv python install 3.12.16 --install-dir DIR --no-bin

dist/deadlock.pyz is built with that same Python first, so its bundled UnityPy always matches the packed one.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
NAME = "DeadlockTools"
UNUSED = ("test", "idlelib", "tkinter", "turtledemo", "ensurepip", "site-packages", "config-3.*")
START = """#!/bin/sh
# Deadlock Tools with its own Python. Without arguments it opens the editor in your browser.
here=$(dirname "$(readlink -f "$0")")
unset PYTHONHOME PYTHONPATH
[ $# -gt 0 ] || set -- gui --reuse
exec "$here/python/bin/python3" "$here/deadlock.pyz" "$@"
"""


def copy_python(source, target):
    """The interpreter and its standard library, without tests, Tk, pip and headers."""
    version = subprocess.check_output([str(source / "bin/python3"), "-c",
                                       "import sys; print('python%d.%d' % sys.version_info[:2])"], text=True).strip()
    (target / "bin").mkdir(parents=True)
    shutil.copy2((source / "bin" / version).resolve(), target / "bin" / version)
    (target / "bin/python3").symlink_to(version)
    shutil.copytree(source / "lib" / version, target / "lib" / version, symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__", *UNUSED))


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    source = Path(sys.argv[1]).resolve()
    subprocess.run([str(source / "bin/python3"), str(ROOT / "scripts/build_pyz.py")], check=True)
    archive = DIST / "DeadlockTools-Linux-x64.tar.gz"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / NAME
        copy_python(source, folder / "python")
        shutil.copy2(DIST / "deadlock.pyz", folder)
        shutil.copy2(ROOT / "LICENSE", folder)
        shutil.copy2(DIST / "dll-tools/LICENSES.txt", folder / "LICENSES-mono.txt")
        (folder / NAME).write_text(START, encoding="utf-8")
        (folder / NAME).chmod(0o755)
        with tarfile.open(archive, "w:gz") as output:
            output.add(folder, NAME, filter=lambda item: item.replace(uid=0, gid=0, uname="", gname="", deep=False))
    print("wrote", archive, "(%d KB)" % (archive.stat().st_size // 1024))


if __name__ == "__main__":
    main()
