"""Tool output must not crash on a console that cannot encode every character (Windows cp1252).

0.6.3 and 0.6.4 shipped a DeadlockTools.exe whose `weapons -h` raised UnicodeEncodeError on "→". No game files needed.
"""
import os, subprocess, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ConsoleEncoding(unittest.TestCase):
    def run_cp1252(self, *args):
        env = dict(os.environ, PYTHONPATH=ROOT, PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
        return subprocess.run([sys.executable, "-m", "deadlock_tools", *args], capture_output=True, cwd=ROOT,
                              env=env, timeout=120)

    def test_help_on_a_cp1252_console(self):
        for tool in ("weapons", "shipdb", "dll", "ui"):
            r = self.run_cp1252(tool, "-h")
            self.assertEqual(r.returncode, 0, (tool, r.stderr.decode("cp1252", "replace")[-800:]))
            self.assertNotIn(b"UnicodeEncodeError", r.stderr)
