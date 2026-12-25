"""Dialogue and objectives of the story missions, on the vanilla game data (tests/regression_inputs.json, `game_data`)."""
import copy, re, unittest

from deadlock_tools import localisation, mission_story as story, missions, shipdb as sd
from tests.test_missions import Edited, inputs


@unittest.skipUnless(inputs(), "needs dll and game_data (complete BSG_Data) in tests/regression_inputs.json")
class MissionStory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = inputs()
        cls.S = sd.Schema(config["dll"])
        cls.files = missions.Folders([config["levels"], config["game_data"]])

    def told(self, number, files=None):
        return copy.deepcopy(missions.read(self.S, files or self.files, number)["story"])

    def save(self, number, edits, files=None):
        changed, log = missions.apply(self.S, files or self.files, number, edits)
        return Edited(files or self.files, changed), sorted(changed), log

    def refused(self, number, edits, text, files=None):
        with self.assertRaisesRegex(ValueError, text):
            missions.apply(self.S, files or self.files, number, edits)

    def test_every_mission_reads_and_unchanged_values_write_nothing(self):
        listed, scripted = 0, set()
        for number in range(1, 62):
            told = self.told(number)
            self.assertTrue(told["conversations"] and all(line["text"] for row in told["conversations"] for line in row["lines"]), number)
            listed += told["objectives"] is not None
            scripted |= {number} if any(row["lock"] for row in told["conversations"]) else set()
            edits = {"conversations": told["conversations"], "objectives": told["objectives"], "briefing": told["briefing"] or None,
                     "minRounds": told["minRounds"] if told["objectives"] else None}
            self.assertEqual(missions.apply(self.S, self.files, number, edits), ({}, []), number)
        self.assertEqual(listed, 27)
        self.assertLessEqual({8, 12, 19, 27, 56}, scripted)

    def test_every_script_that_names_an_objective_is_known(self):
        """a component of a mission scene with an objective ID or a conversation in its fields is in SCRIPT_LINKS"""
        scripts, levels = missions.script_names(self.files), missions.scene_files(self.files)
        for info in missions._missions(self.S, self.files):
            scene = missions.Scene(self.S, scripts, self.files.read(levels[info["EnvironmentName"]]))
            for kind in {k for k in map(scene.kind, scene.objects) if isinstance(k, str)} - {"Scenario"}:
                try:
                    fields = [name.lower() for name, _sig, _ctx in self.S.fields(self.S.typedef_index(kind), ())]
                except ValueError:
                    continue
                if any(re.search("objective.*id|conversation", name) for name in fields):
                    self.assertIn(kind, story.SCRIPT_LINKS)

    def test_dialogue(self):
        told = self.told(2)
        rows = told["conversations"]
        long = "This line has no recording, so it has to stay on the screen long enough for the player to read all of it."
        rows[0]["lines"][1].update(text=long, voice="", character=5)
        del rows[0]["lines"][2]
        rows[1].update(when="round", value=7)
        del rows[2]
        rows.append({"when": "round", "value": 3, "lines": [{"character": 2, "text": "Contacts on DRADIS!", "voice": ""}]})
        briefing = told["briefing"]
        briefing[0].update(text="A new briefing.")
        edited, changed, log = self.save(2, {"conversations": rows, "briefing": briefing})
        self.assertEqual(changed, ["level21", "level5", "level85", "resources.assets"])
        self.assertEqual(len(log), 5, log)
        after = self.told(2, edited)
        self.assertEqual([(r["when"], r["value"]) for r in after["conversations"]], [("opening", 0), ("round", 7), ("victory", 0), ("round", 3)])
        self.assertEqual([(line["text"], line["voice"], line["character"]) for line in after["conversations"][0]["lines"]][1:], [(long, "", 5)])
        self.assertEqual(after["conversations"][3]["lines"][0]["text"], "Contacts on DRADIS!")
        self.assertEqual((after["briefing"][0]["text"], after["briefing"][1:]), ("A new briefing.", briefing[1:]))
        scene = missions.Scene(self.S, missions.script_names(edited), edited.read("level21"))
        stored = story.Story(self.S, scene).tree["Conversations"][0]["Lines"]
        self.assertEqual(len(stored), 1 + 4)                      # 105 characters: 4 times 2 seconds
        # the stock texts are untouched, and a second edit reuses the mission's own rows
        tables = [localisation.Localisation(f.read("resources.assets")).table("dialogue") for f in (self.files, edited)]
        old, new = ({row["id"]: row["translations"] for row in table["rows"]} for table in tables)
        self.assertEqual({key: new[key] for key in old}, old)
        self.assertEqual(len(new), len(old) + 3)
        rows = after["conversations"]
        rows[3]["lines"][0]["text"] = "Many contacts on DRADIS!"
        again, changed, _log = self.save(2, {"conversations": rows}, edited)
        self.assertEqual(changed, ["resources.assets"])
        self.assertEqual(len(localisation.Localisation(again.read("resources.assets")).table("dialogue")["rows"]), len(new))
        self.assertEqual(self.told(2, again)["conversations"][3]["lines"][0]["text"], "Many contacts on DRADIS!")
        self.assertEqual(self.told(3, again), self.told(3))

    def test_a_copy_gets_its_own_texts(self):
        told = self.told(2)
        told["conversations"][0]["lines"][0].update(text="Mine.", voice="")
        first, _changed, _log = self.save(2, {"conversations": told["conversations"]})
        changed, number, _log = missions.copy_mission(self.S, first, 2, "story_copy", "Copy")
        copied = Edited(first, changed)
        rows = self.told(number, copied)["conversations"]
        rows[0]["lines"][0]["text"] = "The copy's."
        last, _changed, _log = self.save(number, {"conversations": rows}, copied)
        self.assertEqual([self.told(n, last)["conversations"][0]["lines"][0]["text"] for n in (2, number)], ["Mine.", "The copy's."])

    def test_dialogue_refusals(self):
        told = self.told(2)["conversations"]
        line = {"character": 0, "text": "x", "voice": ""}
        for change, text in ((lambda r: r[0]["lines"][0].update(text="a|b"), "without the"), (lambda r: r[0]["lines"][0].update(text=" "), "needs a text"),
                             (lambda r: r[0]["lines"][0].update(character=99), "character"), (lambda r: r[0]["lines"][0].update(voice="M3Sc_1"), "recording"),
                             (lambda r: r[0]["lines"].clear(), "lines"), (lambda r: r.append({"when": "opening", "lines": [line]}), "only one"),
                             (lambda r: r.append({"when": "round", "value": 8, "lines": [line]}), "only one"), (lambda r: r.reverse(), "order"),
                             (lambda r: r.append({"when": "script", "lines": [line]}), "choose when"), (lambda r: r[1].update(when="objective", value=5), "no objective")):
            rows = copy.deepcopy(told)
            change(rows)
            self.refused(2, {"conversations": rows}, text)
        scripted = self.told(27)["conversations"]                 # its graph starts conversations 1 and 4 by position
        self.refused(27, {"conversations": scripted[:1] + scripted[2:]}, "can't be removed")
        self.refused(27, {"conversations": scripted[:2] + scripted[3:]}, "counts the conversations")
        self.save(27, {"conversations": scripted[:5]})
        self.refused(12, {"conversations": [r for r in self.told(12)["conversations"] if not r["lock"]]}, "can't be removed")

    def test_objectives(self):
        view = missions.read(self.S, self.files, 2)
        ship = next(t for t in view["story"]["targets"])
        rows = view["story"]["objectives"]
        rows[0].update(text="Destroy every last one of them.", success=1, rounds=12)
        rows += [{"id": 1, "kind": 4, "text": "Hold out until the fleet arrives.", "rounds": 5, "success": 2, "failure": "lose", "with": 3},
                 {"id": 2, "kind": 1, "text": "Go home.", "points": [[100, -200.5], [0, 50]], "deadline": 6},
                 {"id": 3, "kind": 5, "text": "Destroy the leader.", "targets": [ship["id"]], "success": "nothing", "failure": "nothing", "shown": False}]
        edited, changed, log = self.save(2, {"objectives": rows, "minRounds": 4})
        self.assertEqual((changed, len(log)), (["level21", "resources.assets"], 5))
        after = self.told(2, edited)
        self.assertEqual(after["minRounds"], 4)
        for wanted, row in zip(rows, after["objectives"]):
            self.assertEqual({key: row[key] for key in wanted if key != "textId"}, {key: value for key, value in wanted.items() if key != "textId"})
        self.assertEqual((after["objectives"][1]["about"], after["objectives"][3]["targets"]), ("the Daidalos", [ship["id"]]))
        # the ship is a target now, so it can't be taken out until the objective lets go of it, which one save can do
        enemies = [{"object": e["object"]} for e in view["enemies"] if e["info"] != ship["id"]]
        self.refused(2, {"enemies": enemies}, "can't be removed", edited)
        rest = [row for row in after["objectives"] if row["id"] != 3]
        rest[1]["with"] = None
        self.save(2, {"enemies": enemies, "objectives": rest}, edited)
        self.assertEqual(self.told(3, edited), self.told(3))

    def test_objective_refusals(self):
        told = self.told(2)["objectives"]
        new = {"id": 1, "kind": 0, "text": "x"}
        for change, text in ((lambda r: r[0].update(id=1), "objective 0"), (lambda r: r[0].update(kind=4), "kind"), (lambda r: r[0].update(success=9), "on success"),
                             (lambda r: r[0].update(success="nothing"), "never be won"), (lambda r: r.append({**new, "kind": 8}), "new objective"),
                             (lambda r: r.append({**new, "kind": 4}), "how many rounds"), (lambda r: r.append({**new, "kind": 1}), "waypoints"),
                             (lambda r: r.append({**new, "kind": 5}), "ships to destroy"), (lambda r: r.append({**new, "kind": 5, "targets": [1]}), "from the start"),
                             (lambda r: r.append({"id": 1, "kind": 0}), "needs a text"), (lambda r: r.append({**new, "with": 1}), "no other"),
                             (lambda r: r.append({**new, "zone": 500}), "no zone"), (lambda r: r[0].update(deadline=3), "no deadline")):
            rows = copy.deepcopy(told)
            change(rows)
            self.refused(2, {"objectives": rows}, text)
        self.refused(27, {"objectives": told}, "script")
        self.refused(27, {"minRounds": 3}, "script")
        third = self.told(3)["objectives"]
        third[0]["success"] = 2
        self.refused(3, {"objectives": [r for r in third if r["id"] != 1]}, "waits for objective 1|on failure")
        self.refused(14, {"objectives": self.told(14)["objectives"][:-1]}, "script uses it")


if __name__ == "__main__":
    unittest.main()
