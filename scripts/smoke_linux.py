"""Exercise the Linux download from a clean folder without game files or a system Python."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

UI_CHECK = ("import sys; sys.path.insert(0, sys.argv[1]); from deadlock_tools import bundled_assets; "
            "print('UnityPy', bundled_assets.load_asset_tools()[0].__version__)")


def main():
    with TemporaryDirectory(prefix="Deadlock Tools test ") as tmp:
        tmp = Path(tmp)
        with tarfile.open(sys.argv[1]) as archive:
            archive.extractall(tmp, filter="tar")
        folder = tmp / "DeadlockTools"
        app = str(folder / "DeadlockTools")
        # Only the basic shell tools are on PATH: the download must not fall back to an installed Python.
        tools = tmp / "bin"
        tools.mkdir()
        for name in ("sh", "dirname", "readlink"):
            (tools / name).symlink_to(Path("/usr/bin") / name)
        env = {"PATH": str(tools), "HOME": str(tmp / "home"), "LANG": "C.UTF-8", "PYTHONPATH": "/nonexistent"}
        os.mkdir(env["HOME"])

        def run(*command):
            subprocess.run(command, cwd=tmp, env=env, check=True, timeout=120)

        run(app, "weapons", "-h")
        run(app, "config", "--work", str(tmp / "mod work"))
        assert Path(json.loads((folder / "deadlock.json").read_text())["work"]) == tmp / "mod work"
        run(str(folder / "python/bin/python3"), "-c", UI_CHECK, str(folder / "deadlock.pyz"))
        run(app, "dllbuild", "check")                         # with its own compiler and Mono: none on PATH
        run(app, "gui", "--install-launcher")
        entry = (tmp / "home/.local/share/applications/deadlock-tools.desktop").read_text()
        assert str(folder / "python/bin/python3") in entry, entry

        port = 18765
        with subprocess.Popen([app, "gui", "--no-browser", "--port", str(port)], cwd=tmp, env=env) as gui:
            try:
                opener = build_opener(ProxyHandler({}))
                deadline = time.monotonic() + 60
                while True:
                    try:
                        with opener.open(f"http://127.0.0.1:{port}/", timeout=2) as page:
                            assert b"Deadlock Ship Editor" in page.read()
                        with opener.open(f"http://127.0.0.1:{port}/api/config", timeout=2) as response:
                            assert Path(json.load(response)["work"]) == tmp / "mod work"
                        break
                    except URLError:
                        if gui.poll() is not None or time.monotonic() > deadline:
                            raise RuntimeError("the editor did not respond") from None
                        time.sleep(0.5)
            finally:
                gui.kill()
    print("Linux download OK")


if __name__ == "__main__":
    main()
