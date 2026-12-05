import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import zipfile

from deadlock_tools import modpack
from deadlock_tools.editor import Project


class ModPackageTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = Project.__new__(Project)
        self.project.levels = str(self.root / "game")
        self.project.dll = str(Path(self.project.levels) / "Managed/Assembly-CSharp.dll")
        self.project.bundles = None
        self.project.work = str(self.root / "work")
        self.project.game_data = str(Path(self.project.work) / "BSG_Data")
        self.project.backups = str(self.root / "backups")
        self.project.lock = threading.Lock()
        self.source = Path(self.project.levels) / "resources.assets"
        self.staged = Path(self.project.game_data) / self.source.name
        self.archive = self.root / "test.deadlockmod"
        self.source.parent.mkdir()
        self.staged.parent.mkdir(parents=True)
        self.source.write_bytes(b"original")
        self.staged.write_bytes(b"mod")
        modpack.export(self.project, self.archive, "Test", "1.0")

    def test_stale_preview_rejects_changed_destination_even_if_still_compatible(self):
        self.staged.unlink()
        preview = modpack.inspect(self.project, self.archive)
        self.staged.write_bytes(self.source.read_bytes())
        self.assertEqual(modpack.inspect(self.project, self.archive)["files"][0]["status"], "stage")
        with self.assertRaisesRegex(ValueError, "Preview it again"):
            modpack.inspect(self.project, self.archive, apply=True, expected=preview["fingerprint"])
        self.assertEqual(self.staged.read_bytes(), b"original")
        preview = modpack.inspect(self.project, self.archive)
        self.assertEqual(modpack.inspect(self.project, self.archive, apply=True,
                                         expected=preview["fingerprint"])["staged"], 1)
        self.assertEqual(self.staged.read_bytes(), b"mod")
        self.assertEqual(self.source.read_bytes(), b"original")

    def test_manifest_requires_explicit_baseline(self):
        self.staged.unlink()
        self.source.unlink()
        with zipfile.ZipFile(self.archive, "w") as package:
            package.writestr("files/resources.assets", b"mod")
            package.writestr("manifest.json", json.dumps({
                "format": 1, "name": "Test", "version": "1.0",
                "files": [{"path": "resources.assets", "sha256": modpack.digest(b"mod")}],
            }))
        with self.assertRaisesRegex(ValueError, "Missing baseline hash"):
            modpack.inspect(self.project, self.archive, apply=True)
        self.assertFalse(self.staged.exists())

    def test_two_promotions_in_same_second_keep_both_backups(self):
        with patch("datetime.datetime") as clock:
            clock.now.return_value.strftime.return_value = "20261205-120000"
            first = self.project._promote([(b"first", str(self.staged))], "mod-import")
            second = self.project._promote([(b"second", str(self.staged))], "mod-import")
        self.assertNotEqual(first, second)
        for location, content in ((first, b"mod"), (second, b"first")):
            self.assertEqual((Path(location) / "BSG_Data" / self.staged.name).read_bytes(), content)
