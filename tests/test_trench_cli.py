"""weapons --trench-layout / --reset-mounts, and subsystem crew modifiers with module drivers in one run.

The bundle tests use the vanilla Mercury: tests/regression_inputs.json "mercury_dec", else ../decrypted/colonialmercury.dec
next to the repository. They are skipped without it and only write to a temporary folder.

    python -m unittest tests.test_trench_cli -v
"""
import argparse, collections, json, os, subprocess, sys, tempfile, unittest

from deadlock_tools import module_subsystems as msub, subsystem_modifiers as sm, trench, weapons as w

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
INPUTS_FILE = os.path.join(HERE, "regression_inputs.json")
INPUTS = json.load(open(INPUTS_FILE)) if os.path.isfile(INPUTS_FILE) else {}
MERCURY = next((p for p in (INPUTS.get("mercury_dec"), os.path.join(os.path.dirname(ROOT), "decrypted", "colonialmercury.dec"))
                if p and os.path.isfile(p)), None)


def options(*argv):
    return w.build_parser().parse_args(["ship", *argv])


class Options(unittest.TestCase):
    def test_defaults_and_values(self):
        self.assertEqual(w.trench_options(options()), (None, None))
        reset, layout = w.trench_options(options("--trench-layout", "fore", "--reset-mounts", "colonialmercury"))
        self.assertEqual(layout, {"selector": "fore", "gap": 4.0, "upper_rows": 1, "floor_rows": None})
        self.assertEqual(reset, {"selector": "all", "parts": trench.RESET_PARTS, "remove_extra": True})
        reset, layout = w.trench_options(options("--trench-layout", "ForeTurret", "--trench-gap", "3.5", "--trench-upper-rows", "2",
                                                 "--trench-floor-rows", "1", "--reset-mounts", "x", "--reset-mounts-selector", "rear",
                                                 "--reset-mounts-parts", "Position, weapon", "--reset-mounts-keep-extra"))
        self.assertEqual(layout, {"selector": "ForeTurret", "gap": 3.5, "upper_rows": 2, "floor_rows": 1})
        self.assertEqual(reset, {"selector": "rear", "parts": ("position", "weapon"), "remove_extra": False})

    def test_refusals(self):
        for argv in (("--trench-gap", "4"), ("--trench-floor-rows", "2"), ("--reset-mounts-parts", "position"),
                     ("--reset-mounts-keep-extra",), ("--trench-layout", "fore", "--trench-gap", "0"),
                     ("--trench-layout", "fore", "--trench-upper-rows", "-1"), ("--trench-layout", "fore", "--trench-floor-rows", "0"),
                     ("--reset-mounts", "x", "--reset-mounts-parts", "colour")):
            with self.assertRaises(ValueError, msg=argv):
                w.trench_options(options(*argv))

    def test_reset_parts_match_the_library(self):
        self.assertEqual(w.TRENCH_RESET_PARTS, trench.RESET_PARTS)

    def test_every_option_reaches_the_editor_form(self):
        # the GUI builds the card from the parser group (editor.Project.bundle_form): keep the options visible there
        group = next(g for g in w.build_parser()._action_groups if g.title == "Weapons - trench layout and mount reset")
        dests = {a.dest for a in group._group_actions}
        self.assertEqual(dests, {"trench_layout", "trench_gap", "trench_upper_rows", "trench_floor_rows", "reset_mounts",
                                 "reset_mounts_selector", "reset_mounts_parts", "reset_mounts_keep_extra"})
        self.assertTrue(all(a.help != argparse.SUPPRESS for a in group._group_actions))


@unittest.skipUnless(MERCURY, "no vanilla colonialmercury.dec")
class Bundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="trench-cli-")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def weapons(self, src, name, *args):
        dst = os.path.join(self.tmp.name, name)
        r = subprocess.run([sys.executable, "-m", "deadlock_tools", "weapons", src, dst, "--no-encrypt", *args],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return dst, r.stdout

    def test_trench_layout_then_reset_to_vanilla(self):
        laid, out = self.weapons(MERCURY, "laid", "--clone", "fore=2", "--layout", "free", "--trench-layout", "fore")
        self.assertIn("trench layout: 30 turret(s) placed", out)
        fore = [m for m in w.bundle_mount_layout(laid)["mounts"] if m["quadrant"] == 2]
        self.assertEqual(len(fore), 30)                                     # 10 stock + 20 clones, all fit
        report = trench.check(laid)                                         # spacing, mirror, MeshScale, on the hull
        self.assertGreaterEqual(report["closest"], 4.0 - 1e-3)
        # other quadrants are untouched
        count = lambda path: collections.Counter(m["quadrant"] for m in w.bundle_mount_layout(path)["mounts"] if m["quadrant"] != 2)
        self.assertEqual(count(laid), count(MERCURY))

        back, out = self.weapons(laid, "back", "--reset-mounts", MERCURY)
        self.assertIn("reset mounts: removed 20 mount(s)", out)
        layout = lambda path: sorted((m["name"], m["quadrant"], m["weapon"], tuple(round(m["position"][a], 4) for a in "xyz"))
                                     for m in w.bundle_mount_layout(path)["mounts"])
        self.assertEqual(layout(back), layout(MERCURY))

    def test_short_trench_drops_clones_only(self):
        laid, out = self.weapons(MERCURY, "short", "--clone", "fore=2", "--layout", "free", "--trench-layout", "fore",
                                 "--trench-floor-rows", "1")
        self.assertIn("removed", out)
        names = {m["name"] for m in w.bundle_mount_layout(laid)["mounts"] if m["quadrant"] == 2}
        self.assertTrue({"ForeTurret%d" % i for i in range(1, 11)} <= names)  # every stock bow gun stays
        trench.check(laid)

    def test_reset_positions_only_keeps_clones_and_weapons(self):
        swapped, _ = self.weapons(MERCURY, "swapped", "--swap-weapon", "fore:*=121")
        swapped, _ = self.weapons(swapped, "cloned", "--clone", "fore=1", "--layout", "free")
        kept, out = self.weapons(swapped, "kept", "--reset-mounts", MERCURY, "--reset-mounts-selector", "fore",
                                 "--reset-mounts-parts", "position", "--reset-mounts-keep-extra")
        mounts = {m["name"]: m for m in w.bundle_mount_layout(kept)["mounts"]}
        vanilla = {m["name"]: m for m in w.bundle_mount_layout(MERCURY)["mounts"]}
        self.assertIn("ForeTurret1_x2", mounts)                             # clone kept
        for name, m in vanilla.items():
            if m["quadrant"] != 2: continue
            self.assertEqual(mounts[name]["weapon"], 121)                   # weapon kept
            for a in "xyz": self.assertAlmostEqual(mounts[name]["position"][a], m["position"][a], places=4)

    def test_crew_modifiers_and_module_drivers_in_one_run(self):
        both, out = self.weapons(MERCURY, "both", "--subsystem-modifier", "squadron_repair:hangar:0:0.5",
                                 "--module-subsystem", "0:1:50:100")
        self.assertEqual(sm.read(both)["entries"], [sm.parse_spec("squadron_repair:hangar:0:0.5")])
        self.assertEqual(msub.read(both)["entries"], [msub.parse_spec("0:1:50:100")])
        self.assertIn("subsystem crew modifiers: 1 entry", out)


if __name__ == "__main__":
    unittest.main()
