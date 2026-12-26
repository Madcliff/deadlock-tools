"""Mission scripts (the graphs of 34 story missions), on the vanilla game data (tests/regression_inputs.json, `game_data`)."""
import argparse, copy, unittest

from deadlock_tools import mission_cli, mission_script as script, missions, shipdb as sd
from tests.test_missions import Edited, inputs


@unittest.skipUnless(inputs(), "needs dll and game_data (complete BSG_Data) in tests/regression_inputs.json")
class MissionScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = inputs()
        cls.S = sd.Schema(config["dll"])
        cls.files = missions.Folders([config["levels"], config["game_data"]])
        cls.stock = {n: missions.read(cls.S, cls.files, n) for n in (34, 50)}

    def steps(self, number):
        return copy.deepcopy(self.stock[number]["story"]["script"]["steps"])

    def save(self, number, edits, files=None):
        changed, log = missions.apply(self.S, files or self.files, number, edits)
        return Edited(files or self.files, changed), sorted(changed), log

    def refused(self, number, edits, text):
        with self.assertRaisesRegex(ValueError, text):
            missions.apply(self.S, self.files, number, edits)

    def scene(self, number, files):
        info, name = missions._find(self.S, files, number)
        return missions.Scene(self.S, missions.script_names(files), files.read(name))

    def test_every_script_reads_and_unchanged_steps_write_nothing(self):
        found = 0
        for number in range(27, 62):
            mission = missions.read(self.S, self.files, number)
            told = mission["story"]
            self.assertTrue(all(enemy["scripted"] for enemy in mission["enemies"] if enemy["waits"]), number)
            self.assertEqual(told["script"] is None, told["objectives"] is not None, number)
            if told["script"] is None:
                continue
            found += 1
            rows = told["script"]["steps"]
            index = {row["key"]: row for row in rows}
            for row in rows:
                self.assertIn(row["kind"], script.KINDS)
                script._needed(row["kind"], row["values"], "mission %d, step %s" % (number, row["key"]))      # the game's own steps pass
                for port, (key, into) in row["outs"].items():
                    self.assertIn(port, script.ports(row["kind"], row["values"])[1])
                    self.assertIn(into, script.ports(index[key]["kind"], index[key]["values"])[0])
            self.assertIsNone(script._circle(rows))
            self.assertEqual(missions.apply(self.S, self.files, number, {"script": rows}), ({}, []), number)
        self.assertEqual(found, 34)

    def test_adding_changing_and_removing_steps(self):
        rows, ships = self.steps(50), self.stock[50]["story"]["script"]["objects"]["ship"]
        start = rows[0]
        follow = start["outs"]["Start"]
        start["outs"]["Start"] = ["a", " "]
        rows += [{"key": "a", "kind": "DisplayObjectiveNode", "values": {"objectiveId": 7, "descriptionTextId": "Hold for {0} rounds", "ExtraArguments": ["4"]},
                  "x": 10, "y": 20, "outs": {" ": ["b", "In"]}},
                 {"key": "b", "kind": "WaitForTicksNode", "values": {"TicksToWait": 480}, "note": "four rounds", "outs": {"Out": ["c", " "]}},
                 {"key": "c", "kind": "ChangeFactionNode", "values": {"ship": ships[0]["id"], "newFaction": "Neutral"}, "outs": {" ": follow}}]
        edited, changed, log = self.save(50, {"script": rows})
        self.assertEqual((len(changed), len(log)), (2, 4), (changed, log))      # the scene and the texts
        after = missions.read(self.S, edited, 50)["story"]["script"]["steps"]
        self.assertEqual([row["kind"] for row in after[-3:]], ["DisplayObjectiveNode", "WaitForTicksNode", "ChangeFactionNode"])
        self.assertEqual((after[-3]["values"]["descriptionTextId"], after[-3]["values"]["ExtraArguments"], after[-3]["x"]), ("Hold for {0} rounds", ["4"], 10))
        self.assertEqual((after[-2]["note"], after[-1]["values"]["newFaction"], after[-1]["values"]["ship"], after[-1]["outs"]), ("four rounds", "Neutral", ships[0]["id"], {" ": follow}))
        self.assertEqual(after[1:-3], self.steps(50)[1:])
        scene = self.scene(50, edited)
        self.assertEqual(len({body for body in (script._graph_at(scene.body(p))[2] for p in scene.objects if scene.kind(p) in ("FlowScript", "FlowScriptController"))}), 1)
        self.assertEqual(missions.apply(self.S, edited, 50, {"script": after}), ({}, []))
        # a changed text of a step does not change that of another step that shares it
        after[-3]["outs"][" "], new = ["d", " "], {**copy.deepcopy(after[-3]), "key": "d"}
        shared, _changed, _log = self.save(50, {"script": after + [new]}, edited)
        rows = missions.read(self.S, shared, 50)["story"]["script"]["steps"]
        rows[-1]["values"]["descriptionTextId"] = "Hold on, {0} rounds"
        last, _changed, _log = self.save(50, {"script": rows}, shared)
        texts = [row["values"]["descriptionTextId"] for row in missions.read(self.S, last, 50)["story"]["script"]["steps"] if row["kind"] == "DisplayObjectiveNode"]
        self.assertEqual(texts[-2:], ["Hold for {0} rounds", "Hold on, {0} rounds"])

    def test_a_list_is_stored_even_when_it_is_empty(self):
        rows = self.steps(34)
        rows[0]["outs"], first = {"Start": ["p", "In"]}, rows[0]["outs"]["Start"]
        rows += [{"key": "p", "kind": "WaitForBattlePhaseNode", "values": {"phase": "Planning"}, "outs": {"Succeed": ["t", " "]}},
                 {"key": "t", "kind": "GiveTeamFTLCommandNode", "values": {"TeamId": 1}, "outs": {" ": first}}]
        edited, _changed, _log = self.save(34, {"script": rows})
        self.assertEqual(script.of(self.scene(34, edited)).graph["nodes"][-1]["_simplexNode"], {"ShipIDsToExclude": [], "TeamId": 1})

    def test_refusals(self):
        def check(change, text):
            rows = self.steps(34)
            self.refused(34, {"script": change(rows) or rows}, text)
        win = next(n for n, row in enumerate(self.steps(34)) if row["kind"] == "SucceedMissionNode")
        check(lambda rows: rows[1:], "Battle starts")
        check(lambda rows: rows[0].update(outs={}), "could never be won")
        check(lambda rows: rows[win]["outs"].update({" ": ["99", "In"]}), "step 99, which is gone")
        check(lambda rows: rows[win]["outs"].update({" ": ["1", "In"]}), "no input")
        check(lambda rows: rows[win]["outs"].update({"Succeed": ["2", "In"]}), "no output")
        check(lambda rows: rows[win]["outs"].update({" ": [rows[win]["key"], " "]}), "freeze the game")
        check(lambda rows: rows.append({"key": "a", "kind": "SpawnShipNextRoundNode", "outs": {}}), "choose ship")
        check(lambda rows: rows.append({"key": "a", "kind": "SpawnShipNextRoundNode", "values": {"Ship": 5}, "outs": {}}), "not something this step can use")
        check(lambda rows: rows.append({"key": "a", "kind": "DisplayObjectiveNode", "values": {"descriptionTextId": "{0} left"}, "outs": {}}), "without a value")
        check(lambda rows: rows.append({"key": "a", "kind": "StartConversationNode", "values": {"conversationIndex": 40}, "outs": {}}), "no conversation 41")
        check(lambda rows: rows.append({"key": "a", "kind": "LaunchSquadronNode", "outs": {}}), "can't be added")
        check(lambda rows: rows.append({"key": "a", "kind": "WaitForTicksNode", "values": {"TicksToWait": True}, "outs": {}}), "whole number")
        self.refused(2, {"script": []}, "objective list instead")

    def test_a_new_conversation_and_the_step_that_plays_it(self):
        told = copy.deepcopy(self.stock[34]["story"])
        rows, talk = told["script"]["steps"], told["conversations"]
        talk.append({"name": "Mine", "when": "script", "value": 0, "lines": [{"character": 2, "text": "They are running!", "voice": ""}]})
        first, rows[0]["outs"] = rows[0]["outs"]["Start"], {"Start": ["a", " "]}
        rows.append({"key": "a", "kind": "StartConversationNode", "values": {"conversationIndex": len(talk) - 1, "startImmediately": True}, "outs": {" ": first}})
        edited, _changed, _log = self.save(34, {"script": rows, "conversations": talk})
        after = missions.read(self.S, edited, 34)["story"]
        self.assertEqual((after["conversations"][-1]["when"], bool(after["conversations"][-1]["lock"])), ("script", True))
        with self.assertRaisesRegex(ValueError, "script plays it"):
            missions.apply(self.S, edited, 34, {"conversations": after["conversations"][:-1]})
        # without the step, the conversation can go in the same save
        rows = after["script"]["steps"]
        rows.pop()
        rows[0]["outs"]["Start"] = first
        back, _changed, _log = self.save(34, {"script": rows, "conversations": after["conversations"][:-1]}, edited)
        self.assertEqual(missions.read(self.S, back, 34)["story"]["script"]["steps"], self.steps(34))

    def test_ships_brought_in_by_the_script(self):
        enemies = self.stock[34]["enemies"]
        rows = [{"object": e["object"]} for e in enemies]
        rows[1]["waits"] = True
        edited, _changed, log = self.save(34, {"enemies": rows})
        self.assertTrue(any("waits for the script" in line for line in log), log)
        view = missions.read(self.S, edited, 34)
        self.assertEqual((view["enemies"][1]["waits"], view["enemies"][1]["round"], view["enemies"][1]["scripted"]), (True, 0, False))
        steps = view["story"]["script"]["steps"]
        first, steps[0]["outs"] = steps[0]["outs"]["Start"], {"Start": ["s", " "]}
        steps.append({"key": "s", "kind": "SpawnShipNextRoundNode", "values": {"Ship": enemies[1]["info"]}, "outs": {" ": first}})
        used, _changed, log = self.save(34, {"script": steps}, edited)
        self.assertFalse(any("waits for the script" in line for line in log), log)
        view = missions.read(self.S, used, 34)
        self.assertTrue(view["enemies"][1]["scripted"])
        with self.assertRaisesRegex(ValueError, "can't be removed"):
            missions.apply(self.S, used, 34, {"enemies": rows[:1] + rows[2:]})
        # once no step names the ship, it can go, in the same save
        steps = view["story"]["script"]["steps"]
        steps.pop()
        steps[0]["outs"]["Start"] = first
        gone, _changed, _log = self.save(34, {"script": steps, "enemies": rows[:1] + rows[2:]}, used)
        self.assertEqual(len(missions.read(self.S, gone, 34)["enemies"]), len(enemies) - 1)
        self.refused(2, {"enemies": [{"object": e["object"], "waits": True} for e in missions.read(self.S, self.files, 2)["enemies"]]}, "only a mission with a script")

    def test_command_line_steps(self):
        def step(told, step, **options):
            names = ("kind", "after", "set", "lead", "note", "at")
            return mission_cli._step_edit(argparse.Namespace(step=step, remove=options.pop("remove", False), **{n: options.get(n) for n in names}), copy.deepcopy(told))
        told = self.stock[34]["story"]
        edited, _changed, _log = self.save(34, step(told, "new", kind="WaitForTicks", after="1", set=["ticksToWait=240"]))
        told = missions.read(self.S, edited, 34)["story"]
        self.assertEqual((told["script"]["steps"][0]["outs"], told["script"]["steps"][-1]["outs"]), ({"Start": ["11", "In"]}, {"Out": ["2", "In"]}))
        back, _changed, _log = self.save(34, step(told, "11", remove=True), edited)
        self.assertEqual(missions.read(self.S, back, 34)["story"]["script"]["steps"], self.steps(34))
        rows = step(told, "11", set=["TicksToWait=60"], lead=["none"], note="x")["script"]
        self.assertEqual((rows[-1]["values"]["TicksToWait"], rows[-1]["outs"], rows[-1]["note"]), (60, {}, "x"))
        with self.assertRaisesRegex(ValueError, "name one"):
            step(told, "3", lead=["4"])


if __name__ == "__main__":
    unittest.main()
