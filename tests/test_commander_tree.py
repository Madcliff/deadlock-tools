"""Commander skill-tree rules (prerequisites, exclusions, branch depth, free choice, tiers) on vanilla data.

The data tests need tests/regression_inputs.json ("levels" and "dll" = vanilla GOG 1.5.113 copies). The DLL build
test also needs mono and mcs. Everything is written to temporary folders.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

from deadlock_tools import commander_editor as cmod
from deadlock_tools import commander_tree as ctree

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
INPUTS_FILE = os.path.join(HERE, "regression_inputs.json")
INPUTS = {}
if os.path.isfile(INPUTS_FILE):
    with open(INPUTS_FILE) as stream:
        INPUTS = json.load(stream)
TEMPLATE = os.path.join(ROOT, "dll_modules", "CustomCommanderAbilityLevels.cs")


class Rules(unittest.TestCase):
    known = set(range(0, 21))

    def test_canonical_form_drops_empty_rules(self):
        rules = ctree.normalize_rules({"4": {"requires": "3", "excludes": []}, "5": {}, "6": {"minPicks": 0}},
                                      self.known)
        self.assertEqual(rules, {4: {"requires": [3], "mode": "all"}})

    def test_bad_rules_are_refused(self):
        for rule, text in (({"requires": [4]}, "itself"), ({"requires": [99]}, "unknown"),
                           ({"requires": [3], "excludes": [3]}, "both requires and excludes"),
                           ({"mode": "some", "requires": [3]}, "all or any"), ({"minPicks": 101}, "between"),
                           ({"minPicks": 1.5}, "whole"), ({"cost": 2}, "unknown rule field")):
            with self.subTest(rule=rule), self.assertRaisesRegex(ValueError, text):
                ctree.normalize_rules({4: rule}, self.known)

    def test_prerequisite_loop_is_refused(self):
        with self.assertRaisesRegex(ValueError, "loop"):
            ctree.normalize_rules({3: {"requires": [5]}, 4: {"requires": [3]}, 5: {"requires": [4]}}, self.known)
        # An any-of rule with an outside way in is not a loop.
        ctree.normalize_rules({3: {"requires": [4, 6], "mode": "any"}, 4: {"requires": [3]}}, self.known)

    def test_generated_cases(self):
        cases = ctree.csharp_rule_cases({5: {"requires": [3, 4], "mode": "any", "minPicks": 2}, 7: {"excludes": [8]},
                                         9: {"requires": [3, 4], "mode": "all"}})
        self.assertIn("case 5: return owned.Count >= 2 && (Owns(owned, 3) || Owns(owned, 4));", cases)
        self.assertIn("case 7: return !Owns(owned, 8);", cases)
        self.assertIn("case 8: return !Owns(owned, 7);", cases)      # exclusion works both ways
        self.assertIn("case 9: return Owns(owned, 3) && Owns(owned, 4);", cases)

    def test_template_has_every_marker(self):
        template = open(TEMPLATE, encoding="utf-8").read()
        source = ctree.render_source(template, {3: 1}, {3: 4}, {4: {"requires": [3], "mode": "all"}}, "free")
        self.assertIn("return true; // GENERATED_FREE_CHOICE", source)
        self.assertIn("return true; // GENERATED_HAS_RULES", source)
        self.assertIn("case 4: return Owns(owned, 3);", source)
        plain = ctree.render_source(template, {}, {}, {}, "ordered")
        self.assertIn("return false; // GENERATED_FREE_CHOICE", plain)
        self.assertIn("return false; // GENERATED_HAS_RULES", plain)


def vanilla_tree():
    schema = cmod.sd.Schema(INPUTS["dll"])
    for name in sorted(os.listdir(INPUTS["levels"])):
        path = os.path.join(INPUTS["levels"], name)
        if not name.startswith("level") or not os.path.isfile(path):
            continue
        with open(path, "rb") as stream:
            data = stream.read()
        try:
            tree = cmod.read(data, schema)
        except LookupError:
            continue
        for ability in tree["abilities"]:
            ability["unlockRank"] = ability["treeRow"] = None
        return schema, data, tree
    raise unittest.SkipTest("no commander tables in the vanilla levels")


@unittest.skipUnless(INPUTS.get("levels") and INPUTS.get("dll"), "needs tests/regression_inputs.json")
class VanillaTree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema, cls.data, cls.tree = vanilla_tree()

    def test_vanilla_layout(self):
        self.assertEqual(self.tree["rankCount"], 10)
        branches = {b["id"]: b["choices"] for b in self.tree["subsystems"]}
        self.assertEqual(branches[2], [6, 7, 8])
        self.assertEqual(ctree.check(self.tree, {}), [])
        text = ctree.describe(self.tree, {}, "ordered", "2")
        self.assertIn("#7", text)
        self.assertIn("rank 5", text)                               # vanilla second gate: Rank + 1 >= 6

    def test_check_finds_problems(self):
        rules = ctree.normalize_rules({7: {"requires": [8]}, 6: {"excludes": [7]}, 3: {"requires": [6]},
                                       8: {"minPicks": 9}}, {a["id"] for a in self.tree["abilities"]})
        warnings = "\n".join(ctree.check(self.tree, rules, "ordered"))
        self.assertIn("unlocks before its prerequisite #8", warnings)
        self.assertIn("excludes #6, which comes first", warnings)
        self.assertIn("requires #6, which this branch does not offer", warnings)
        self.assertIn("needs 9 earlier picks", warnings)
        self.assertNotIn("comes first", "\n".join(ctree.check(self.tree, rules, "free")))

    def test_jump_range_ability(self):
        from deadlock_tools.commander_cli import plan_ability
        spec, branch = plan_ability(self.tree, "Long Jump", "jump", 2, "Navigation", "percentage", True)
        self.assertEqual((spec["id"], spec["mode"], spec["flagship"], branch), (4100, "flat", False, "1"))
        spec.pop("effect")
        assignments = {str(b["id"]): list(b["choices"]) for b in self.tree["subsystems"]}
        assignments["1"].append(4100)
        data, tree = cmod.edit(self.data, self.schema, assignments, {}, [spec])
        jump = next(a for a in tree["abilities"] if a["id"] == 4100)
        self.assertEqual((jump["effect"], jump["bonus"], jump["custom"]), ("Jump range", 2.0, True))
        for bonus, mode in ((0.5, "flat"), (11, "flat"), (0, "flat"), (2, "percentage")):
            with self.subTest(bonus=bonus, mode=mode), self.assertRaisesRegex(ValueError, "Jump range requires"):
                cmod.edit(self.data, self.schema, assignments, {}, [dict(spec, bonus=bonus, mode=mode)])
        with self.assertRaisesRegex(ValueError, "Jump range requires"):
            cmod.edit(data, self.schema, assignments, {"4100": {"bonus": 1.5}})
        for ability in tree["abilities"]:
            ability["unlockRank"] = ability["treeRow"] = None
        new, rules, branches, _ = ctree.make_tiers(tree, {}, 4100, 2)
        self.assertEqual(new[0]["id"], 4101)
        self.assertEqual(branches["1"][-2:], [4100, 4101])

    def test_builtin_abilities_cannot_have_tiers(self):
        with self.assertRaisesRegex(ValueError, "built-in"):
            ctree.make_tiers(self.tree, {}, 6, 3)

    def test_tiers_match_the_ids_the_level_writer_assigns(self):
        assignments = {str(b["id"]): list(b["choices"]) for b in self.tree["subsystems"]}
        posture = {"id": cmod._custom_id(cmod.POSTURE_DISCIPLINE_TARGET, "percentage", False, 0),
                   "name": "Posture Discipline", "target": cmod.POSTURE_DISCIPLINE_TARGET, "mode": "percentage",
                   "flagship": False, "bonus": 0.25, "titleId": 0, "descriptionId": 0}
        assignments["0"].append(posture["id"])
        data, tree = cmod.edit(self.data, self.schema, assignments, {}, [posture])
        for ability in tree["abilities"]:
            ability["unlockRank"] = ability["treeRow"] = None
        new, rules, branches, ranks = ctree.make_tiers(tree, {}, posture["id"], 3, [0.1, 0.05], rank_step=2)
        self.assertEqual([a["name"] for a in new], ["Posture Discipline II", "Posture Discipline III"])
        self.assertEqual(rules[new[1]["id"]], {"requires": [new[0]["id"]], "mode": "all"})
        self.assertEqual(branches["0"][-3:], [posture["id"], new[0]["id"], new[1]["id"]])
        self.assertEqual(ranks, {new[0]["id"]: 3, new[1]["id"]: 5})
        _, written = cmod.edit(data, self.schema, branches, {}, new)
        by_id = {a["id"]: a for a in written["abilities"]}
        for spec in new:                                           # same IDs as planned, so rules point at them
            self.assertIn(spec["id"], by_id)
            self.assertAlmostEqual(by_id[spec["id"]]["bonus"], spec["bonus"], places=5)
        ctree.normalize_rules(rules, set(by_id))


def have_build_tools():
    return all(shutil.which(tool) for tool in ("mono", "mcs")) and os.path.isfile(
        "/usr/lib/mono/gac/Mono.Cecil/0.11.1.0__0738eb9f132ed756/Mono.Cecil.dll")


@unittest.skipUnless(INPUTS.get("levels") and INPUTS.get("dll") and INPUTS.get("managed") and have_build_tools(),
                     "needs regression inputs, mono and mcs")
class CommandLine(unittest.TestCase):
    """`commanders set/choice/tree/export` end to end on a vanilla copy, with the DLL build."""

    def run_cli(self, root, *args):
        # The vanilla game folder layout: <game>/StreamingAssets beside <game>/Managed (build references).
        game = os.path.join(root, "game")
        if not os.path.isdir(game):
            os.makedirs(os.path.join(game, "StreamingAssets"))
            os.symlink(INPUTS["managed"], os.path.join(game, "Managed"))
            if INPUTS.get("resources"):      # vanilla resources.assets, for new abilities' text
                os.symlink(INPUTS["resources"], os.path.join(game, "resources.assets"))
        return subprocess.run([sys.executable, "-m", "deadlock_tools", "commanders", "--levels", INPUTS["levels"],
                               "--dll", INPUTS["dll"], "--bundles", os.path.join(game, "StreamingAssets"),
                               "--work", os.path.join(root, "work"), *args],
                              cwd=ROOT, capture_output=True, text=True, timeout=1200)

    def test_rules_save_build_and_read_back(self):
        with tempfile.TemporaryDirectory() as root:
            work = os.path.join(root, "work")
            result = self.run_cli(root, "set", "7", "--requires", "6", "--min-picks", "1")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            built = [line[len("built: "):] for line in result.stdout.splitlines() if line.startswith("built: ")]
            self.assertEqual(len(built), 1, result.stdout)
            self.assertTrue(built[0].startswith(work), built[0])
            result = self.run_cli(root, "choice", "free")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with open(os.path.join(work, ".deadlock-tools", "commander_ability_levels.json")) as stream:
                settings = json.load(stream)
            self.assertEqual(settings["rules"], {"7": {"requires": [6], "mode": "all", "minPicks": 1}})
            self.assertEqual(settings["captainChoice"], "free")
            with open(built[0], "rb") as stream:
                dll = stream.read()
            self.assertIn(b"MeetsTreeRules", dll)
            self.assertIn(b"ApplyTreeStates", dll)
            shown = self.run_cli(root, "tree", "FireControl")
            self.assertIn("requires all 6", shown.stdout)
            self.assertIn("after 1 picks", shown.stdout)
            self.assertIn("Captain choice: free", shown.stdout)
            exported = os.path.join(work, "tree.json")
            self.assertEqual(self.run_cli(root, "export", exported).returncode, 0)
            with open(exported) as stream:
                state = json.load(stream)
            self.assertEqual(state["rules"]["7"]["requires"], [6])
            if not INPUTS.get("resources"):
                self.skipTest("adding an ability needs a vanilla resources.assets (\"resources\" input)")
            added = self.run_cli(root, "add", "Long Jump", "--effect", "jump", "--bonus", "2", "--branch", "Navigation")
            self.assertEqual(added.returncode, 0, added.stdout + added.stderr)
            with open(built[0], "rb") as stream:
                self.assertIn(b"ExtendJumpRange", stream.read())
            self.assertIn("#4100", self.run_cli(root, "tree", "Navigation").stdout)
            bad = self.run_cli(root, "set", "6", "--requires", "7")
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("loop", bad.stderr)


if __name__ == "__main__":
    unittest.main()
