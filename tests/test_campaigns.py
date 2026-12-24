"""Campaigns of your own: create, change and delete, on the vanilla game data (tests/regression_inputs.json, `game_data`)."""
import copy, unittest

from deadlock_tools import campaigns, missions, shipdb as sd
from tests.test_missions import Edited, inputs


class Formation(unittest.TestCase):
    def test_ships_fit_the_deployment_area_with_room_between(self):
        for daidalos in (False, True):
            for count in range(1, 15):
                places = campaigns._formation(count, daidalos)
                self.assertEqual(len(places), count)
                self.assertTrue(all(abs(x) <= 300 and abs(z) <= 300 for x, _y, z in places))
                for n, a in enumerate(places):
                    for b in places[:n]:
                        self.assertGreaterEqual((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2, 180 ** 2)


@unittest.skipUnless(inputs(), "needs dll and game_data (complete BSG_Data) in tests/regression_inputs.json")
class Campaigns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = inputs()
        cls.S = sd.Schema(config["dll"])
        cls.files = missions.Folders([config["levels"], config["game_data"]])
        cls.wanted = dict(campaigns.default_spec(), title="Test Campaign", description="For the tests.", tylium=4321, rp=765, missions=[
            {"scene": "story_mission_1", "delay": 0}, {"scene": "story_mission_13", "delay": 2}])
        cls.wanted["fleets"] = [{"name": "Second Fleet", "location": 3, "officer": {"name": "Ada Vance", "specialisation": 2, "xp": 3000},
                                 "ships": [{"ship": 0}, {"ship": 5, "name": "Hopeful"}]}]
        cls.changed, cls.kind, cls.log = campaigns.save(cls.S, cls.files, cls.wanted)
        cls.after = Edited(cls.files, cls.changed)

    def own(self, files):
        return campaigns.overview(self.S, files)["campaigns"]

    def scripts(self, files, kind):
        return [menu.script(entry) for menu in campaigns._menus(self.S, files) for entry in menu.campaigns if entry["CampaignType"] == kind]

    def test_writing_nothing_keeps_every_byte(self):
        for name in campaigns.MENU_LEVELS:
            data = self.files.read(name)
            self.assertEqual(campaigns.rewrite(data), data)

    def test_create(self):
        self.assertEqual(self.own(self.files), [])
        self.assertEqual(self.kind, campaigns.FIRST_OWN)
        self.assertEqual(sorted(self.changed), ["level3", "level5", "level85", "level97", "resources.assets"])
        spec, = self.own(self.after)
        for key in ("title", "description", "missions", "tylium", "rp", "rules"):
            self.assertEqual(spec[key], self.wanted[key], key)
        fleet, = spec["fleets"]
        self.assertEqual((fleet["name"], fleet["location"], fleet["officer"]), ("Second Fleet", 3, self.wanted["fleets"][0]["officer"]))
        self.assertEqual([(s["ship"], s["name"]) for s in fleet["ships"]][1], (5, "Hopeful"))

    def test_waits_for_the_war_room_before_showing_places(self):
        # ChangeAnchorPoint throws when the war room has not set up its places yet, and the campaign stops there
        for steps in self.scripts(self.after, self.kind):
            actions = [action[0] for step in steps for action in step["actions"]]
            self.assertLess(actions.index("WaitForWarroomReady"), actions.index("ChangeAnchorPoint"))
            self.assertEqual(actions.count("AddStoryMission"), 2)
            self.assertEqual(actions[-3:], ["PlayCinematicSequence", "FinishCampaign", "LoadMainMenu"])

    def test_same_values_write_nothing(self):
        changed, kind, _log = campaigns.save(self.S, self.after, self.own(self.after)[0])
        self.assertEqual((changed, kind), ({}, self.kind))

    def test_change(self):
        spec = copy.deepcopy(self.own(self.after)[0])
        spec["missions"].reverse()
        spec["fleets"] = []
        spec["rules"]["jumpLimits"] = False
        changed, kind, _log = campaigns.save(self.S, self.after, spec)
        self.assertEqual((sorted(changed), kind), (["level3", "level97"], self.kind))
        self.assertEqual(self.own(Edited(self.after, changed)), [spec])

    def test_no_cylon_fleets_when_their_rule_is_off(self):
        spec = copy.deepcopy(self.own(self.after)[0])
        entry = lambda files: next(e for e in campaigns._menus(self.S, files)[0].campaigns if e["CampaignType"] == self.kind)
        self.assertTrue(entry(self.after)["CampaignStartingResources"][0]["CylonFleets"])
        spec["rules"]["cylonFleets"] = False
        changed, _kind, _log = campaigns.save(self.S, self.after, spec)
        self.assertEqual(entry(Edited(self.after, changed))["CampaignStartingResources"][0]["CylonFleets"], [])

    def test_delete_restores_the_game(self):
        changed, _log = campaigns.delete(self.S, self.after, self.kind)
        for name in ("level3", "level97", "level5", "level85"):
            self.assertEqual(changed[name], self.files.read(name), name)

    def test_refuses_bad_campaigns(self):
        for edit in ({"missions": []}, {"missions": self.wanted["missions"][:1] * 2}, {"missions": [{"scene": "nope", "delay": 0}]},
                     {"title": ""}, {"type": 0}, {"tylium": -1},
                     {"fleets": [{"name": "Empty", "location": 3, "officer": None, "ships": []}]},
                     {"fleets": [{"name": "Lost", "location": 999, "officer": None, "ships": [{"ship": 0}]}]}):
            with self.assertRaises(ValueError, msg=str(edit)):
                campaigns.save(self.S, self.files, dict(copy.deepcopy(self.wanted), **edit))
        with self.assertRaises(ValueError):
            campaigns.delete(self.S, self.files, 0)


if __name__ == "__main__":
    unittest.main()
