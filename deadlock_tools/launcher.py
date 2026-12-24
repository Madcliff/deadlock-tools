"""Start the graphical editor by clicking it on Linux: the application-menu entry, and finding a running editor."""
import http.client
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from deadlock_tools import config

FILE_NAME = "deadlock-tools.desktop"
CLICKABLE_NAME = "Deadlock Tools.desktop"


def supported():
    return sys.platform.startswith("linux") and not getattr(sys, "frozen", False)


def clicked():
    """True when the .pyz was started without a terminal, as a file manager does."""
    return bool(config.ZIPAPP) and supported() and not any(
        stream is not None and stream.isatty() for stream in (sys.stdin, sys.stdout, sys.stderr))


def command():
    program = [config.ZIPAPP] if config.ZIPAPP else ["-m", "deadlock_tools"]
    return [sys.executable, *program, "gui", "--reuse"]


def value(text):
    """Escape a desktop-entry string value."""
    if any(char in text for char in "\n\r\t"):
        raise ValueError("The editor's path contains a line break or tab; move it to another folder.")
    return text.replace("\\", "\\\\")


def exec_argument(text):
    """Quote one Exec argument (freedesktop.org Desktop Entry Specification, "The Exec key")."""
    for char in '\\"`$':
        text = text.replace(char, "\\" + char)
    return '"' + text.replace("%", "%%") + '"'


def desktop_entry():
    return "\n".join([
        "[Desktop Entry]", "Type=Application", "Version=1.0", "Name=Deadlock Tools",
        "Comment=Edit Battlestar Galactica: Deadlock ships, weapons and commanders",
        "Exec=" + value(" ".join(exec_argument(part) for part in command())),
        "Path=" + value(config.PROJECT_DIR),
        "Icon=applications-engineering", "Terminal=false", "Categories=Development;", "",
    ])


def install():
    """Write the application-menu entry and, for the .pyz, a clickable copy beside it. Returns the paths."""
    if not supported():
        raise ValueError("The application-menu launcher is for Linux. On Windows, double-click DeadlockTools.exe.")
    data = os.environ.get("XDG_DATA_HOME", "")
    folder = Path(data if os.path.isabs(data) else os.path.expanduser("~/.local/share")) / "applications"
    paths = [folder / FILE_NAME]
    if config.ZIPAPP:
        paths.append(Path(config.PROJECT_DIR) / CLICKABLE_NAME)
    text = desktop_entry()
    folder.mkdir(parents=True, exist_ok=True)
    for path in paths:
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755)
    if shutil.which("update-desktop-database"):
        subprocess.run(["update-desktop-database", str(folder)], capture_output=True)
    return [str(path) for path in paths]


def program():
    """What is running: the standalone executable, the .pyz or the package folder."""
    return sys.executable if getattr(sys, "frozen", False) else config.ZIPAPP or config.PACKAGE_DIR


def build_stamp():
    path = Path(program())
    return max(os.stat(file).st_mtime_ns for file in (path.glob("*.py") if path.is_dir() else [path]))


def identity():
    """Which editor this is. A rebuilt .pyz has another stamp, so a click never reopens the old version."""
    return {"app": "deadlock-tools", "program": program(), "build": str(build_stamp())}


def find_running(ports, wanted):
    """URL of the editor already running with this identity, or None. Other programs on the ports are ignored."""
    for port in ports:
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
        try:
            connection.request("GET", "/api/instance")
            response = connection.getresponse()
            if response.status == 200 and json.loads(response.read(4096)) == wanted:
                return "http://127.0.0.1:%d" % port
        except (OSError, ValueError, http.client.HTTPException):
            pass
        finally:
            connection.close()
    return None
