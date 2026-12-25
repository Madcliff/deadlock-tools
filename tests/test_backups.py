"""Undoing saves from the backups folder (backups.py). Uses small stand-in files, no game data."""
import contextlib, io, json, os, shutil, tempfile, threading, unittest
from unittest import mock

from deadlock_tools import backups, editor


def read(path):
    with open(path, "rb") as stream: return stream.read()


class Backups(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="backups-")
        self.addCleanup(shutil.rmtree, self.out, True)
        self.project = project = editor.Project.__new__(editor.Project)      # only what saving needs
        project.work, project.backups = os.path.join(self.out, "work"), os.path.join(self.out, "work-backups")
        project.lock, project._view, project._fleet_icons = threading.Lock(), None, None

    def path(self, name): return os.path.join(self.project.work, "BSG_Data", name)

    def save(self, label, remove=(), **files):
        """save {name: text}; returns the backup's name"""
        before = {b["name"] for b in backups.load(self.project)[0]}
        self.project._promote([(text.encode(), self.path(name)) for name, text in files.items()], label, [self.path(n) for n in remove])
        name, = {b["name"] for b in backups.load(self.project)[0]} - before
        return name

    def tree(self):
        root = os.path.join(self.project.work, "BSG_Data")
        return {name: read(os.path.join(root, name)).decode() for name in os.listdir(root)}

    def test_undo_one_save(self):
        first = self.save("balance", level5="a", level6="a")
        second = self.save("mission", level5="b", level7="b")
        third = self.save("campaign", level6="c")
        self.assertEqual([b["name"] for b in backups.overview(self.project)["backups"]], [third, second, first])
        steps = backups.preview(self.project, second)
        self.assertEqual((steps["putBack"], steps["remove"], steps["undone"]), (["BSG_Data/level5"], ["BSG_Data/level7"], []))
        self.assertEqual(self.tree(), {"level5": "b", "level6": "c", "level7": "b"})            # a preview changes nothing
        backups.restore(self.project, second, expected=steps)
        self.assertEqual(self.tree(), {"level5": "a", "level6": "c"})
        restored = backups.overview(self.project)["backups"][0]
        self.assertEqual(restored["title"], "Restored backup")
        backups.restore(self.project, restored["name"])                                         # undo the undo
        self.assertEqual(self.tree(), {"level5": "b", "level6": "c", "level7": "b"})

    def test_newer_saves_of_the_same_files_are_named(self):
        self.save("balance", level5="a")
        second, third = self.save("mission", level5="b"), self.save("campaign", level5="c")
        self.assertEqual([b["name"] for b in backups.preview(self.project, second)["undone"]], [third])
        backups.restore(self.project, second)
        self.assertEqual(self.tree(), {"level5": "a"})

    def test_undo_a_save_and_every_newer_one(self):
        self.save("balance", level5="a", level6="a")
        second = self.save("mission", level5="b")
        self.save("campaign", level5="c", level6="c", level8="c")
        self.save("fleet-limits", remove=["level6"], level9="d")
        steps = backups.preview(self.project, second, later=True)
        self.assertEqual(len(steps["undone"]), 2)
        backups.restore(self.project, second, later=True, expected=steps)
        self.assertEqual(self.tree(), {"level5": "a", "level6": "a"})

    def test_a_save_after_the_preview_stops_the_restore(self):
        self.save("balance", level5="a"); second = self.save("mission", level5="b")
        steps = backups.preview(self.project, second)
        self.save("campaign", level5="c")
        with self.assertRaisesRegex(ValueError, "changed"): backups.restore(self.project, second, expected=steps)
        self.assertEqual(self.tree(), {"level5": "c"})

    def test_a_failed_save_leaves_no_backup(self):
        self.save("balance", level5="a")
        with mock.patch.object(editor.os, "replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError): self.project._promote([(b"b", self.path("level5"))], "mission")
        self.assertEqual(self.tree(), {"level5": "a"})
        self.assertEqual(len(os.listdir(self.project.backups)), 1)

    def test_a_file_outside_the_work_folder_goes_back_where_it_was(self):
        opened = os.path.join(self.out, "elsewhere", "colonialatlas"); os.makedirs(os.path.dirname(opened))
        with open(opened, "wb") as stream: stream.write(b"a")
        self.project._promote([(b"b", opened)], "bundle-save")
        backups.restore(self.project, backups.overview(self.project)["backups"][0]["name"])
        self.assertEqual(read(opened), b"a")

    def folder(self, name, *files, manifest=None):
        for file in files:
            path = os.path.join(self.project.backups, name, file); os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as stream: stream.write("old")
        if manifest is not None:
            os.makedirs(os.path.join(self.project.backups, name), exist_ok=True)
            with open(os.path.join(self.project.backups, name, "backup.json"), "w") as stream: json.dump(manifest, stream)

    def test_older_folders(self):
        self.folder("ship-levels-20261128-041045-abc", "BSG_Data/level5")
        self.folder("editor-update-20261124-023448", "Managed/Assembly-CSharp.dll")      # does not say where the file belongs
        self.folder("install-gog-commander-tree-20261207-081327", "BSG_Data/level5")     # made by hand, from the game
        self.folder("notes", "BSG_Data/level5")
        self.folder("game-installs/20261224-120000", "BSG_Data/level5")                  # Install to game
        data = backups.overview(self.project)
        self.assertEqual([b["title"] for b in data["backups"]], ["Ship stats"])
        self.assertEqual(data["other"], 3)
        backups.restore(self.project, "ship-levels-20261128-041045-abc")
        self.assertEqual(self.tree(), {"level5": "old"})

    def test_a_manifest_cannot_reach_out_of_its_folders(self):
        for path, copy in (("../x", "level5"), ("BSG_Data/level5", "../../secret"), ("BSG_Data/level5", "missing")):
            self.folder("mission-20261128-041045", "level5", manifest={
                "version": 1, "label": "mission", "time": 1, "files": [{"path": path, "copy": copy}]})
            self.assertEqual(backups.overview(self.project)["backups"], [])

    def test_command(self):
        self.save("balance", level5="a"); second = self.save("mission", level5="b")

        def run(*argv):
            out, err = io.StringIO(), io.StringIO()
            with mock.patch("deadlock_tools.commander_cli._project", return_value=self.project), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                return backups.main(list(argv)), out.getvalue() + err.getvalue()

        self.assertIn(second, run("list")[1])
        self.assertIn("put back: BSG_Data/level5", run("show", second)[1])
        self.assertEqual(self.tree(), {"level5": "b"})
        self.assertEqual(run("restore", "mission-")[0], 0)
        self.assertEqual(self.tree(), {"level5": "a"})
        code, text = run("restore", "nothing")
        self.assertEqual(code, 1); self.assertIn("unknown backup", text)


if __name__ == "__main__":
    unittest.main()
