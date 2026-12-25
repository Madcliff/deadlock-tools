"""Installing the work folder into a game folder and undoing it, on small made-up folders."""
import os, tempfile, unittest
from pathlib import Path
from unittest import mock

from deadlock_tools import game_install as gi


class GameInstall(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(os.path.realpath(folder.name))
        self.game = self.root / "game" / "BSG_Data"
        self.put(self.root / "game", {"BSG.exe": "exe", "BSG_Data/globalgamemanagers": "ggm", "BSG_Data/level5": "old", "BSG_Data/level6": "same",
                                      "BSG_Data/Managed/Assembly-CSharp.dll": "dll", "BSG_Data/StreamingAssets/ship": "ship"})
        self.put(self.root / "work", {"BSG_Data/level5": "new", "BSG_Data/level6": "same", "BSG_Data/level123": "added", "BSG_Data/StreamingAssets/ship": "ship 2",
                                      "BSG_Data/.hidden": "x", ".deadlock-tools/stage": "x"})
        patch = mock.patch.object(gi, "running", return_value=False)
        self.running = patch.start()
        self.addCleanup(patch.stop)
        self.vanilla = self.tree()

    def put(self, root, files):
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)

    def tree(self):
        return {str(p.relative_to(self.game)): p.read_text() for p in self.game.rglob("*") if p.is_file()}

    def installer(self):
        return gi.Installer(str(self.root / "work"), str(self.root / "game"), str(self.root / "backups"))

    def test_install_and_undo(self):
        one = self.installer()
        self.assertEqual([(f["name"], f["state"]) for f in one.status()["files"]], [("level123", "new"), ("level5", "changed"), ("StreamingAssets/ship", "changed")])
        names, folder = one.install()
        self.assertEqual((len(names), os.path.basename(folder)[:8], os.path.exists(os.path.join(folder, "backup.json"))), (3, "install-", False))
        first = self.tree()
        self.assertEqual(first, {**self.vanilla, "level5": "new", "level123": "added", "StreamingAssets/ship": "ship 2"})
        self.assertEqual((one.status()["files"], one.install()), ([], ([], None)))
        (self.root / "work/BSG_Data/level5").write_text("newer")
        one.install()
        self.assertEqual(self.tree()["level5"], "newer")
        self.installer().undo()                                    # one at a time, also after a restart
        self.assertEqual(self.tree(), first)
        self.installer().undo()
        self.assertEqual(self.tree(), self.vanilla)
        with self.assertRaisesRegex(ValueError, "no install to undo"):
            one.undo()

    def test_a_failed_copy_puts_everything_back(self):
        place, calls = gi._place, []

        def fail(source, target):
            calls.append(target)
            if len(calls) == 3:
                raise PermissionError("locked")
            return place(source, target)
        with mock.patch.object(gi, "_place", side_effect=fail), self.assertRaisesRegex(ValueError, "put back"):
            self.installer().install()
        self.assertEqual(self.tree(), self.vanilla)
        self.assertIsNone(self.installer().status()["last"])

    def test_undo_after_a_crash_in_the_middle(self):
        place, calls = gi._place, []

        def crash(source, target):
            calls.append(target)
            if len(calls) == 2:
                raise KeyboardInterrupt
            return place(source, target)
        with mock.patch.object(gi, "_place", side_effect=crash), mock.patch.object(gi.Installer, "_restore", side_effect=RuntimeError), \
                self.assertRaises(RuntimeError):
            self.installer().install()
        self.assertNotEqual(self.tree(), self.vanilla)
        self.installer().undo()
        self.assertEqual(self.tree(), self.vanilla)

    def test_undo_refuses_when_something_else_changed_a_file(self):
        _names, folder = self.installer().install()
        installed = self.tree()
        (self.game / "level5").write_text("game update")
        with self.assertRaisesRegex(ValueError, "level5"):
            self.installer().undo()
        self.assertEqual(self.tree(), {**installed, "level5": "game update"})
        (self.game / "level5").write_text("old")                   # already as it was: fine
        self.installer().undo()
        self.assertEqual(self.tree(), self.vanilla)

    def test_undo_refuses_a_damaged_copy(self):
        _names, folder = self.installer().install()
        installed = self.tree()
        Path(folder, "BSG_Data", "level5").write_text("damaged")
        with self.assertRaisesRegex(ValueError, "missing or damaged"):
            self.installer().undo()
        self.assertEqual(self.tree(), installed)

    def test_refusals(self):
        self.running.return_value = True
        for action in (self.installer().install, self.installer().undo):
            with self.assertRaisesRegex(ValueError, "running"):
                action()
        for work, game, backups in (("work", "work", "backups"), ("work", "nothing", "backups"), ("game/BSG_Data/work", "game", "backups"), ("work", "game", "game/BSG_Data")):
            with self.assertRaises(ValueError):
                gi.Installer(*(str(self.root / p) for p in (work, game, backups)))
        (self.root / "game/BSG.exe").unlink()                      # a reference copy of the data is not a game
        with self.assertRaisesRegex(ValueError, "not the game"):
            self.installer()
        self.assertEqual(self.tree(), self.vanilla)

    def test_a_link_out_of_the_game_is_refused(self):
        (self.root / "elsewhere").write_text("precious")
        (self.game / "level5").unlink()
        try:
            (self.game / "level5").symlink_to(self.root / "elsewhere")
        except OSError:
            self.skipTest("no symbolic links here")
        with self.assertRaisesRegex(ValueError, "outside"):
            self.installer().install()
        self.assertEqual((self.root / "elsewhere").read_text(), "precious")

    def test_the_game_is_found_from_the_level_folder(self):
        self.assertEqual(gi.find_game("", str(self.game)), (str(self.game), ""))
        self.assertEqual(gi.find_game("", str(self.game / "level5")), (str(self.game), ""))
        self.assertEqual(gi.find_game(str(self.root / "game"), "")[0], str(self.game))
        self.assertIn("Choose the game folder", gi.find_game("", str(self.root / "work"))[1])


if __name__ == "__main__":
    unittest.main()
