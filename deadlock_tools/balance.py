"""Campaign balance (WarRoomDataTables) and battle rules (DataTables).

SECTIONS describes the editable numbers once; the editor pages, the command line and the range checks all come from it.
A value is addressed as SECTION.ROW.COLUMN, e.g. tylium.caprica.steadfast or ftl.easy.size3. Every level file that
has the table gets the same value (WarRoomDataTables: level5 and level85; DataTables: level5, level9 and level85).
See docs/game/campaign-balance.md.
"""
import json
import re

from deadlock_tools import level_tables as lt, shipdb as sd

MAX_INT = 10**6
PAGES = {"campaign": {"typedef": "WarRoomDataTables", "accept": lambda tree: bool(tree["ColonyTylium"])},
         "battle": {"typedef": "DataTables", "accept": lambda tree: bool(tree["RankXPTable"])}}
_REPAIR = {"hull": ("HullCostPerPoint", "Hull, per point", "float", 0, 10000), "armour": ("ArmorCostPerPoint", "Armour, per point", "float", 0, 10000)}
_SIZES = {1: "Size 1", 2: "Size 2", 3: "Size 3", 4: "Size 4"}


def _count(low=0, high=MAX_INT):
    return "int", low, high


# Rows: ("list", path, key field, names)  one row per list entry; names is an enum type name or {id: label}
#       ("dicts", path, {row key: (field, label)})  one row per named sub-record
#       ("values", path, {row key: (field, label, kind, low, high)})  one value per row, in one column
SECTIONS = [
    {"key": "tylium", "page": "campaign", "title": "Colony tylium income",
     "help": "Tylium a colony gives each turn. A fortified colony always gives its Steadfast amount. The hostile penalty is taken off while enemies hold the colony.",
     "rows": ("list", ("ColonyTylium",), "Colony", "FDINMFBDPPG"),
     "columns": {"steadfast": ("Steadfast", "Steadfast", *_count()), "concerned": ("Concerned", "Concerned", *_count()),
                 "unstable": ("Unstable", "Unstable", *_count()), "faltering": ("Faltering", "Faltering", *_count()),
                 "hostile": ("HostilePenalty", "Hostile penalty", *_count())}},
    {"key": "startalliance", "page": "campaign", "title": "Starting alliance", "help": "Alliance points of each colony when a new campaign starts.",
     "rows": ("list", ("AllianceInfo", "StartingColonyAlliances"), "Colony", "FDINMFBDPPG"),
     "columns": {"points": ("StartingAlliance", "Alliance points", *_count(0, 1000))}},
    {"key": "alliance", "page": "campaign", "title": "Alliance gains and losses",
     "help": "Alliance points per event. Losses are entered as positive numbers. Stock points run from 0 to 20.",
     "rows": ("values", ("AllianceInfo", "AllianceGainsAndLosses"), {
         "hostile": ("ColonyHostileLoss", "Loss per turn while a colony is hostile", *_count(0, 1000)),
         "fortified": ("ColonyFortifiedGain", "Gain per turn while a colony is fortified", *_count(0, 1000)),
         "neighbours": ("ColonySystemAndPartneredLoss", "Loss for its star system and partner colonies when an Unstable or Faltering colony loses points", *_count(0, 1000)),
         "resourcemission": ("ResourceMissionWonGain", "Gain for winning a resource mission", *_count(0, 1000)),
         "skirmish": ("SkirmishBattleWonGain", "Gain for winning another battle at a colony", *_count(0, 1000)),
         "skirmishsystem": ("SkirmishBattleWonSystemGain", "Gain for the whole star system after a random battle won at a colony", *_count(0, 1000)),
         "rpdrain": ("RPDrainOnArticlesDisabled", "Share of requisition points lost while the Articles are disabled (0.05 = 5%)", "float", 0, 1)})},
    {"key": "repairs", "page": "campaign", "title": "Repair costs by location",
     "help": "Tylium per point repaired, in campaigns that price repairs by location. The Daidalos row applies wherever the Daidalos is.",
     "rows": ("dicts", ("RepairsInfo",), {"daidalos": ("AnchoredDaidalosCosts", "With the Daidalos"), "colony": ("AnchoredColonyCosts", "At a colony"),
                                         "planet": ("AnchoredNonColonyCosts", "At another planet"), "starlane": ("AnchoredStarlaneCosts", "On a starlane")}),
     "columns": _REPAIR},
    {"key": "repairdifficulty", "page": "campaign", "title": "Repair costs by difficulty",
     "help": "Tylium per point repaired, in campaigns that price repairs by difficulty instead of location.",
     "rows": ("list", ("RepairsInfo", "DifficultyCosts"), "Difficulty", "DDODCGAHHJG", "Costs"), "columns": _REPAIR},
    {"key": "autorepair", "page": "campaign", "title": "Automatic repairs per turn", "help": "Share of the maximum repaired each turn (0.25 = 25%).",
     "rows": ("values", ("RepairsInfo",), {
         "daidaloshull": ("DaidalosAutoRepairsHullPercentage", "Hull, ships in the Daidalos fleet", "float", 0, 1),
         "daidalosarmour": ("DaidalosAutoRepairsArmorPercentage", "Armour, ships in the Daidalos fleet", "float", 0, 1),
         "cylonhull": ("CylonAutoRepairsHullPercentage", "Hull, enemy fleets", "float", 0, 1),
         "cylonarmour": ("CylonAutoRepairsArmorPercentage", "Armour, enemy fleets", "float", 0, 1)})},
    {"key": "misc", "page": "campaign", "title": "Officers and jumps", "help": "",
     "rows": ("values", (), {
         "officerchance": ("NewOfficerBaseChance", "Chance of a new officer with no allied colonies (0.4 = 40%); it rises to 100% with all 12", "float", 0, 1),
         "emergencyjump": ("EmergencyJumpCostPenalty", "Extra tylium cost of an emergency jump", *_count())})},
    {"key": "trade", "page": "campaign", "title": "Ship trade-ins", "help": "What trading in a ship gives, by ship size. A negative Cylon threat lowers the threat.",
     "rows": ("list", ("TradeInfo", "ShipSizeTradeInfo"), "SizeClass", _SIZES),
     "columns": {"tylium": ("Tylium", "Tylium", *_count()), "requisition": ("RequisitionPoints", "Requisition points", *_count()),
                 "threat": ("CylonThreat", "Cylon threat", *_count(-1000, 1000))}},
    {"key": "ftl", "page": "battle", "title": "FTL cooldown", "help": "Turns before a fleet can jump, by difficulty and ship size.",
     "rows": ("list", ("FtlCooldownPerDifficulty",), "Difficulty", "DDODCGAHHJG"),
     "columns": {"size2": (("CooldownsPerClass", 0), "Size 2 and smaller", *_count(0, 100)), "size3": (("CooldownsPerClass", 1), "Size 3", *_count(0, 100)),
                 "size4": (("CooldownsPerClass", 2), "Size 4", *_count(0, 100))}},
    {"key": "boarding", "page": "battle", "title": "Boarded by Colonials", "help": "What a Cylon ship suffers while a raptor's boarding party is aboard. Negative numbers are penalties.",
     "rows": ("values", ("ColonialBoardingPenalty",), {
         "accuracy": ("TurretAccuracyPenalty", "Turret accuracy, percentage points", "float", -1000, 1000),
         "repair": ("SubsystemRepairPenalty", "Subsystem repair rate (-0.25 = 25% slower)", "float", -1, 10),
         "processing": ("ProcessingPowerPenalty", "Processing power", "float", -1000, 1000)})},
    {"key": "missiles", "page": "battle", "title": "Missile orders", "help": "A battle turn has 120 ticks.",
     "rows": ("values", (), {"delay": ("TicksBetweenMissileCommands", "Ticks between one ship's two missile orders", *_count(0, 120))})},
    {"key": "survivalrepair", "page": "battle", "title": "Survival repair costs", "help": "Cost per point repaired between survival waves.",
     "rows": ("dicts", (), {"cost": ("SurvivalRepairCosts", "Between waves")}), "columns": _REPAIR},
    {"key": "jump", "page": "battle", "title": "Tactical jump", "help": "",
     "rows": ("values", (), {"exclusion": ("TacticalJumpExclusionRadius", "A ship cannot jump closer than this to an enemy ship", "float", 0, 100000)})},
]


def _slug(text):
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def _walk(tree, path):
    for step in path:
        tree = tree[step]
    return tree


def _cells(S, tree, section):
    """[(row key, row label, [(column key, holder, field, label, kind, low, high)])]; writing holder[field] edits the tree"""
    shape, path = section["rows"][0], section["rows"][1]
    base, out = _walk(tree, path), []
    if shape == "values":
        return [(key, label, [("value", base, field, "Value", kind, low, high)]) for key, (field, label, kind, low, high) in section["rows"][2].items()]
    if shape == "dicts":
        rows = [(key, label, base[field]) for key, (field, label) in section["rows"][2].items()]
    else:
        key_field, names, inner = section["rows"][2], section["rows"][3], section["rows"][4:]
        names = names if isinstance(names, dict) else sd.enum_names(S, S.typedef_index(names))
        rows = [(_slug(names.get(e[key_field], e[key_field])), names.get(e[key_field], str(e[key_field])), _walk(e, inner)) for e in base]
    for key, label, record in rows:
        cells = []
        for column, (field, title, kind, low, high) in section["columns"].items():
            holder = record
            if isinstance(field, tuple):
                holder, field = record[field[0]], field[1]
            cells.append((column, holder, field, title, kind, low, high))
        out.append((key, label, cells))
    return out


def _tables(S, levels, page):
    found = {}
    for file, data in levels.items():
        hit = lt.find(S, data, PAGES[page]["typedef"], PAGES[page]["accept"])
        if hit:
            found[file] = hit[3]
    if not found:
        raise ValueError("no level file here holds the %s table (%s)" % (page, PAGES[page]["typedef"]))
    return found


def _values(S, tree, page):
    return {"%s.%s%s" % (s["key"], row, "" if s["rows"][0] == "values" else "." + column): holder[field]
            for s in SECTIONS if s["page"] == page for row, _label, cells in _cells(S, tree, s) for column, holder, field, *_r in cells}


def read(S, levels, page):
    """{"files", "differs", "sections": [{key, title, help, columns, rows: [{label, cells: [{key, value, kind, min, max}]}]}]}"""
    tables = _tables(S, levels, page)
    files = list(tables)
    tree = tables[files[0]]
    first = _values(S, tree, page)
    sections = []
    for section in SECTIONS:
        if section["page"] != page:
            continue
        single = section["rows"][0] == "values"
        rows = _cells(S, tree, section)
        sections.append({"key": section["key"], "title": section["title"], "help": section["help"],
                         "columns": [cell[3] for cell in rows[0][2]],
                         "rows": [{"label": label, "cells": [{"key": "%s.%s%s" % (section["key"], row, "" if single else "." + column),
                                                              "value": _short(holder[field]), "kind": kind, "min": low, "max": high}
                                                             for column, holder, field, _t, kind, low, high in cells]} for row, label, cells in rows]})
    return {"files": files, "differs": [f for f in files[1:] if _values(S, tables[f], page) != first], "sections": sections}


def _short(value):
    return float("%.7g" % value) if isinstance(value, float) else value


def apply(S, levels, page, edits):
    """edits: {"section.row[.column]": number}. Returns ({file: new bytes}, log)"""
    log = []

    def change(tree):
        cells = {}
        for section in SECTIONS:
            if section["page"] == page:
                for row, label, columns in _cells(S, tree, section):
                    for column, *cell in columns:
                        single = section["rows"][0] == "values"
                        cells["%s.%s%s" % (section["key"], row, "" if single else "." + column)] = (section["title"], label, *cell)
        for key, value in edits.items():
            if key not in cells:
                raise ValueError("no setting called %r (list them with %s)" % (key, "campaignbalance" if page == "campaign" else "battlerules"))
            title, label, holder, field, column, kind, low, high = cells[key]
            value = lt.number(value, kind, low, high, "%s, %s" % (title, label))
            if _short(holder[field]) != _short(value):
                line = "%s, %s%s: %g -> %g" % (title, label, "" if column == "Value" else ", " + column, holder[field], value)
                if line not in log:
                    log.append(line)
                holder[field] = value

    out = lt.edit_all(S, levels, PAGES[page]["typedef"], change, PAGES[page]["accept"])
    if out:
        log.append("written to " + ", ".join(sorted(out)))
    return out, log


def cli(a):
    """campaignbalance | battlerules [TEXT] [--json]
    setcampaignbalance | setbattlerules SECTION.ROW[.COLUMN] VALUE ..."""
    page = "campaign" if "campaign" in a.cmd else "battle"
    S = sd.Schema(a.dll)
    levels = lt.cli_levels(a)
    try:
        if not a.cmd.startswith("set"):
            view = read(S, levels, page)
            if a.json:
                print(json.dumps(view, indent=1))
                return
            text = " ".join(a.args).lower()
            print("%s in %s%s" % (PAGES[page]["typedef"], ", ".join(view["files"]), "; DIFFERENT in " + ", ".join(view["differs"]) if view["differs"] else ""))
            for section in view["sections"]:
                lines = ["  %-34s %-10g %s" % (cell["key"], cell["value"], row["label"] + ("" if title == "Value" else ", " + title))
                         for row in section["rows"] for cell, title in zip(row["cells"], section["columns"])]
                lines = [line for line in lines if text in (section["title"] + line).lower()]
                if lines:
                    print("%s\n%s" % (section["title"], "\n".join(lines)))
            return
        if not a.args or len(a.args) % 2:
            raise ValueError("usage: shipdb " + cli.__doc__)
        outputs, log = apply(S, levels, page, dict(zip(a.args[::2], a.args[1::2])))
    except ValueError as error:
        raise SystemExit(str(error)) from None
    lt.cli_write(a, outputs, log)
