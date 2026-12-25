"""The DLL build step (dllbuild) finds its tools and names what is missing."""
import contextlib, io, os, sys, unittest
from pathlib import Path
from unittest import mock

from deadlock_tools import dll_build


def run(*args):
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["dllbuild", *args]), contextlib.redirect_stderr(out):
        return dll_build.main(), out.getvalue()


class DllBuild(unittest.TestCase):
    def test_every_source_is_merged(self):
        folder = Path(__file__).resolve().parent.parent / "dll_modules"
        self.assertEqual(sorted(dll_build.SOURCES), sorted(dll_build.MERGE_ORDER))
        self.assertEqual({path.stem for path in folder.glob("*.cs")}, {*dll_build.SOURCES, "CustomCommanderAbilityLevels"})

    def test_missing_tools_are_explained(self):
        with mock.patch.object(dll_build, "tools_folder", return_value=None), mock.patch("shutil.which", return_value=None):
            code, error = run("check")
        self.assertEqual(code, 1)
        self.assertIn("run  python scripts/build_dll_tools.py", error)

    def test_a_missing_game_file_is_named(self):
        with mock.patch.object(dll_build, "Tools", lambda work: mock.Mock(work=work)):
            code, error = run("modules", "no-managed", "no.dll", "out.dll")
        self.assertEqual(code, 1)
        self.assertIn(os.path.abspath("no.dll"), error)

    @unittest.skipUnless(dll_build.available(), "needs the DLL build tools")
    def test_the_tools_work(self):
        self.assertEqual(run("check"), (0, ""))


if __name__ == "__main__":
    unittest.main()
