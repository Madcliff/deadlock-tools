"""Starting the editor with a click: menu entry, reusing a running editor, quitting."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import urllib.request

from deadlock_tools import config, launcher

ROOT = Path(__file__).resolve().parent.parent


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux launcher")
class LauncherTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_install_writes_menu_entry_and_clickable_copy(self):
        folder = self.root / "my 100% $tools"
        folder.mkdir()
        program = str(folder / "deadlock.pyz")
        with patch.dict(os.environ, XDG_DATA_HOME=str(self.root / "data")), \
                patch.object(config, "ZIPAPP", program), patch.object(config, "PROJECT_DIR", str(folder)):
            paths = launcher.install()
        self.assertEqual(paths, [str(self.root / "data/applications/deadlock-tools.desktop"),
                                 str(folder / "Deadlock Tools.desktop")])
        text = Path(paths[0]).read_text()
        self.assertIn('/my 100%% \\\\$tools/deadlock.pyz" "gui" "--reuse"\n', text)
        self.assertIn(f"Path={folder}\n", text)
        self.assertTrue(all(os.access(path, os.X_OK) for path in paths))

    def test_only_a_start_without_a_terminal_counts_as_a_click(self):
        with patch.object(config, "ZIPAPP", "/x/deadlock.pyz"), patch.object(launcher, "sys") as system:
            system.platform, system.frozen = "linux", False
            for stream in (system.stdin, system.stdout, system.stderr):
                stream.isatty.return_value = False
            self.assertTrue(launcher.clicked())
            system.stdout.isatty.return_value = True
            self.assertFalse(launcher.clicked())

    def test_the_standalone_executable_is_identified_by_its_own_file(self):
        # the packed app has no .py files on disk, and its package folder is a new temporary one on each start
        program = self.root / "DeadlockTools.exe"
        program.write_bytes(b"app")
        with patch.object(sys, "frozen", True, create=True), patch.object(sys, "executable", str(program)), \
                patch.object(config, "PACKAGE_DIR", str(self.root / "missing")):
            identity = launcher.identity()
        self.assertEqual((identity["program"], identity["build"]), (str(program), str(program.stat().st_mtime_ns)))

    def free_port(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            return probe.getsockname()[1]

    def test_second_start_reuses_the_editor_and_quit_stops_it(self):
        port = self.free_port()
        # An empty HOME and no saved paths: the editor only has to serve its page.
        runner = "import sys; from deadlock_tools import config, editor; config.SETTINGS_FILE = sys.argv.pop(1); " \
                 "config.OLD_SETTINGS_FILE = config.SETTINGS_FILE; editor.main()"
        command = [sys.executable, "-c", runner, str(self.root / "deadlock.json"), "gui", "--reuse",
                   "--no-browser", "--port", str(port)]
        first = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(lambda: (first.poll() is None and first.kill(), first.wait()))
        url = None
        for _ in range(100):
            url = launcher.find_running(range(port, port + 20), launcher.identity())
            if url or first.poll() is not None:
                break
            time.sleep(0.1)
        self.assertIsNotNone(url)
        self.assertIsNone(launcher.find_running(range(port, port + 20), {**launcher.identity(), "build": "older"}))
        second = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("already running at " + url, second.stdout)
        request = urllib.request.Request(url + "/api/quit", json.dumps({}).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=5) as response:
            self.assertTrue(json.load(response)["stopped"])
        self.assertEqual(first.wait(timeout=10), 0)


if __name__ == "__main__":
    unittest.main()
