"""Commander skill-tree rules: prerequisites, exclusions, branch depth, free choice and tiers.

The level data stores only which Captain abilities each subsystem branch offers. Everything here is enforced by the
custom commander DLL code (`dll_modules/CustomCommanderAbilityLevels.cs`), generated from the saved settings in
`<work>/.deadlock-tools/commander_ability_levels.json` (keys `rules` and `captainChoice`).

A rule for one ability:
    {"requires": [ids], "mode": "all" | "any", "excludes": [ids], "minPicks": N}
- requires: Captain abilities the officer must own first (all of them, or any one of them).
- excludes: abilities that block this one once owned. Exclusion is mutual: the DLL checks both directions.
- minPicks: Captain abilities the officer must already own, of any kind (branch depth).
"""
from deadlock_tools import commander_editor as cmod

VANILLA_GATES = (3, 6, 10)       # OPHEFGLELFC.DCJDOFBHDJA: Captain gate by list position, compared with Rank + 1
CHOICE_MODES = ("ordered", "free")
ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")


def _ids(values, field, ability_id):
    if values in (None, ""):
        return []
    if isinstance(values, (int, str)):
        values = [part for part in str(values).replace(" ", "").split(",") if part]
    if not isinstance(values, list):
        raise ValueError("ability %d: %s must be a list of ability IDs" % (ability_id, field))
    clean = []
    for value in values:
        if isinstance(value, bool):
            raise ValueError("ability %d: %s must hold ability IDs" % (ability_id, field))
        try:
            item = int(value)
        except (TypeError, ValueError):
            raise ValueError("ability %d: %s must hold ability IDs" % (ability_id, field)) from None
        if item not in clean:
            clean.append(item)
    return clean


def normalize_rule(ability_id, rule, known_ids):
    """One rule, checked and in canonical form; None when it has no effect."""
    if rule in (None, {}):
        return None
    if not isinstance(rule, dict):
        raise ValueError("ability %d: a rule must be an object" % ability_id)
    unknown = set(rule) - {"requires", "mode", "excludes", "minPicks"}
    if unknown:
        raise ValueError("ability %d: unknown rule field %s" % (ability_id, ", ".join(sorted(unknown))))
    requires = _ids(rule.get("requires"), "requires", ability_id)
    excludes = _ids(rule.get("excludes"), "excludes", ability_id)
    mode = str(rule.get("mode") or "all")
    if mode not in ("all", "any"):
        raise ValueError("ability %d: requires mode must be all or any" % ability_id)
    raw_picks = rule.get("minPicks") or 0
    if isinstance(raw_picks, bool) or (isinstance(raw_picks, float) and not raw_picks.is_integer()):
        raise ValueError("ability %d: minPicks must be a whole number" % ability_id)
    try:
        min_picks = int(raw_picks)
    except (TypeError, ValueError):
        raise ValueError("ability %d: minPicks must be a whole number" % ability_id) from None
    if not 0 <= min_picks <= 100:
        raise ValueError("ability %d: minPicks must be between 0 and 100" % ability_id)
    for other in requires + excludes:
        if other == ability_id:
            raise ValueError("ability %d cannot require or exclude itself" % ability_id)
        if other not in known_ids:
            raise ValueError("ability %d: unknown ability ID %d in its rule" % (ability_id, other))
    both = set(requires) & set(excludes)
    if both:
        raise ValueError("ability %d both requires and excludes %s" % (ability_id, ", ".join(map(str, sorted(both)))))
    if not (requires or excludes or min_picks):
        return None
    result = {}
    if requires:
        result["requires"] = requires
        result["mode"] = mode
    if excludes:
        result["excludes"] = excludes
    if min_picks:
        result["minPicks"] = min_picks
    return result


def normalize_rules(rules, known_ids):
    if rules in (None, ""):
        return {}
    if not isinstance(rules, dict):
        raise ValueError("commander tree rules must map ability IDs to rules")
    clean = {}
    for key, rule in rules.items():
        try:
            ability_id = int(key)
        except (TypeError, ValueError):
            raise ValueError("unknown commander ability ID %s" % key) from None
        if ability_id not in known_ids:
            raise ValueError("unknown commander ability ID %s" % key)
        value = normalize_rule(ability_id, rule, known_ids)
        if value:
            clean[ability_id] = value
    if _requirement_cycle(clean):
        raise ValueError("prerequisites form a loop: " + " → ".join("#%d" % i for i in _requirement_cycle(clean)))
    return clean


def normalize_choice(value):
    value = str(value or "ordered")
    if value not in CHOICE_MODES:
        raise ValueError("Captain choice must be ordered or free")
    return value


def _requirement_cycle(rules):
    """A loop of all-mode prerequisites (impossible to satisfy), or None."""
    edges = {aid: [r for r in rule.get("requires", [])] for aid, rule in rules.items()
             if rule.get("mode", "all") == "all" or len(rule.get("requires", [])) == 1}
    state = {}

    def visit(node, path):
        state[node] = 1
        for nxt in edges.get(node, []):
            if state.get(nxt) == 1:
                return path[path.index(nxt):] + [nxt] if nxt in path else [node, nxt]
            if state.get(nxt) is None:
                found = visit(nxt, path + [nxt])
                if found:
                    return found
        state[node] = 2
        return None

    for start in list(edges):
        if state.get(start) is None:
            found = visit(start, [start])
            if found:
                return found
    return None


def symmetric_excludes(rules):
    """Exclusions in both directions, as the DLL checks them."""
    result = {aid: list(rule.get("excludes", [])) for aid, rule in rules.items()}
    for aid, rule in rules.items():
        for other in rule.get("excludes", []):
            bucket = result.setdefault(other, [])
            if aid not in bucket:
                bucket.append(aid)
    return {aid: sorted(values) for aid, values in result.items() if values}


def csharp_rule_cases(rules):
    """`case` lines for CustomCommanderAbilityLevels.MeetsTreeRules."""
    excludes = symmetric_excludes(rules)
    lines = []
    for ability_id in sorted(set(rules) | set(excludes)):
        rule = rules.get(ability_id, {})
        terms = []
        if rule.get("minPicks"):
            terms.append("owned.Count >= %d" % int(rule["minPicks"]))
        requires = rule.get("requires", [])
        if requires:
            owns = ["Owns(owned, %d)" % int(other) for other in requires]
            terms.append(("(" + " || ".join(owns) + ")") if rule.get("mode") == "any" and len(owns) > 1
                         else " && ".join(owns))
        terms.extend("!Owns(owned, %d)" % int(other) for other in excludes.get(ability_id, []))
        if terms:
            lines.append("            case %d: return %s;" % (int(ability_id), " && ".join(terms)))
    return "\n".join(lines)


def render_source(template, unlock_ranks, tree_rows, rules=None, choice="ordered"):
    """The commander DLL helper with the generated switch cases and settings filled in."""
    rules = rules or {}
    ranks = "\n".join("            case %d: return %d;" % (int(a), int(r)) for a, r in sorted(unlock_ranks.items()))
    rows = "\n".join("            case %d: return %d;" % (int(a), int(r)) for a, r in sorted((tree_rows or {}).items()))
    for marker in ("// GENERATED_RANK_CASES", "// GENERATED_TREE_ROW_CASES", "// GENERATED_RULE_CASES",
                   "return false; // GENERATED_FREE_CHOICE", "return false; // GENERATED_HAS_RULES"):
        if template.count(marker) != 1:
            raise ValueError("commander DLL template is missing %r" % marker)
    return (template.replace("// GENERATED_RANK_CASES", ranks)
            .replace("// GENERATED_TREE_ROW_CASES", rows)
            .replace("// GENERATED_RULE_CASES", csharp_rule_cases(rules))
            .replace("return false; // GENERATED_FREE_CHOICE",
                     "return %s; // GENERATED_FREE_CHOICE" % ("true" if choice == "free" else "false"))
            .replace("return false; // GENERATED_HAS_RULES",
                     "return %s; // GENERATED_HAS_RULES" % ("true" if rules else "false")))


def gate(ability, index):
    """The Rank + 1 value at which the game offers an ability at this branch position."""
    if ability and ability.get("unlockRank"):
        return int(ability["unlockRank"]) + 1
    return VANILLA_GATES[min(index, len(VANILLA_GATES) - 1)]


def check(commanders, rules, choice="ordered"):
    """Warnings about a tree that saves but may not play as intended."""
    abilities = {int(a["id"]): a for a in commanders["abilities"]}
    rank_count = int(commanders["rankCount"])
    warnings = []
    exclusive = symmetric_excludes(rules)
    for branch in commanders["subsystems"]:
        choices = [int(c) for c in branch["choices"]]
        positions = {aid: index for index, aid in enumerate(choices)}
        gates = {aid: gate(abilities.get(aid), positions[aid]) for aid in choices}
        name = branch["name"]
        for aid in choices:
            rule = rules.get(aid, {})
            label = "%s: #%d %s" % (name, aid, abilities.get(aid, {}).get("name", "?"))
            if gates[aid] > rank_count:
                warnings.append("%s unlocks after the last rank (%d) and can never be taken" % (label, rank_count))
            requires = rule.get("requires", [])
            missing = [r for r in requires if r not in positions]
            if missing and (rule.get("mode") == "all" or len(missing) == len(requires)):
                warnings.append("%s requires %s, which this branch does not offer" %
                                (label, ", ".join("#%d" % r for r in missing)))
            later = [r for r in requires if r in positions and gates[r] > gates[aid]]
            if later and rule.get("mode", "all") == "all":
                warnings.append("%s unlocks before its prerequisite %s; it waits for it" %
                                (label, ", ".join("#%d" % r for r in later)))
            if rule.get("minPicks", 0) > len(choices) - 1:
                warnings.append("%s needs %d earlier picks but the branch has only %d other abilities" %
                                (label, rule["minPicks"], len(choices) - 1))
            if rule.get("minPicks", 0) >= rank_count:
                warnings.append("%s needs more picks than an officer gets promotions" % label)
            if choice == "ordered" and exclusive.get(aid):
                blockers = [e for e in exclusive[aid] if e in positions and positions[e] < positions[aid]]
                if blockers:
                    warnings.append("%s excludes %s, which comes first in the list; with ordered choice the player "
                                    "never gets to choose between them, use free choice for either/or picks" %
                                    (label, ", ".join("#%d" % e for e in blockers)))
    offered = {int(c) for b in commanders["subsystems"] for c in b["choices"]}
    for aid in sorted(rules):
        if aid not in offered:
            warnings.append("#%d %s has rules but no branch offers it" % (aid, abilities.get(aid, {}).get("name", "?")))
    return warnings


def make_tiers(commanders, rules, base_id, count, bonuses=None, rank_step=0, name=None):
    """Plan stackable tiers II..count of a custom ability.

    Returns (new_abilities, rules, assignments, unlock_ranks) to merge into a save request. Each tier is a copy of the
    base effect in a free custom slot, requires the previous tier and is placed right after it in every branch that
    offers the base."""
    abilities = {int(a["id"]): a for a in commanders["abilities"]}
    base_id = int(base_id)
    base = abilities.get(base_id)
    if base is None:
        raise ValueError("unknown commander ability ID %d" % base_id)
    if not base.get("custom"):
        raise ValueError("#%d %s is a built-in ability; only custom-effect abilities can have tiers "
                         "(the game ties a built-in effect to its own ID)" % (base_id, base["name"]))
    count = int(count)
    if not 2 <= count <= len(ROMAN):
        raise ValueError("tier count must be between 2 and %d" % len(ROMAN))
    bonuses = list(bonuses or [])
    if bonuses and len(bonuses) != count - 1:
        raise ValueError("give one bonus per new tier (%d values)" % (count - 1))
    decoded = cmod._decode_custom_id(base_id)
    used = set(abilities)
    root = (name or base["name"]).strip()
    if root.endswith(" I"):
        root = root[:-2]
    new_abilities, unlock_ranks = [], {}
    rules = {int(k): dict(v) for k, v in rules.items()}
    branches = {str(b["id"]): [int(c) for c in b["choices"]] for b in commanders["subsystems"]}
    previous, previous_name = base_id, base["name"]
    base_rank = int(base.get("unlockRank") or 1)
    for tier in range(2, count + 1):
        slot = next((s for s in range(cmod.CUSTOM_SLOT_COUNT)
                     if cmod._custom_id(decoded["target"], decoded["mode"], decoded["flagship"], s) not in used), None)
        if slot is None:
            raise ValueError("no free custom slot left for this effect (10 per effect, modifier and flagship setting)")
        ability_id = cmod._custom_id(decoded["target"], decoded["mode"], decoded["flagship"], slot)
        used.add(ability_id)
        bonus = float(bonuses[tier - 2]) if bonuses else float(base["bonus"])
        title = "%s %s" % (root, ROMAN[tier - 1])
        new_abilities.append({
            "id": ability_id, "name": title, "target": decoded["target"], "mode": decoded["mode"],
            "flagship": decoded["flagship"], "bonus": bonus, "titleId": 0, "descriptionId": 0,
            "titleText": title,
            "descriptionText": "%s. Tier %s; requires %s." % (base["effect"], ROMAN[tier - 1], previous_name),
        })
        rules[ability_id] = {"requires": [previous], "mode": "all"}
        unlock_ranks[ability_id] = min(int(commanders["rankCount"]), base_rank + int(rank_step) * (tier - 1))
        for choices in branches.values():
            if previous in choices:
                choices.insert(choices.index(previous) + 1, ability_id)
        previous, previous_name = ability_id, title
    return new_abilities, rules, branches, unlock_ranks


def describe(commanders, rules, choice="ordered", branch=None):
    """Plain-text listing of the tree for the CLI."""
    abilities = {int(a["id"]): a for a in commanders["abilities"]}
    exclusive = symmetric_excludes(rules)
    lines = ["Captain choice: %s (%s)" % (choice, "any available node" if choice == "free"
                                         else "first open node in list order, the game default"),
             "Ranks: %d" % commanders["rankCount"]]
    for b in commanders["subsystems"]:
        if branch is not None and str(branch) not in (str(b["id"]), b["name"].lower()):
            continue
        lines.append("")
        lines.append("Branch %d %s" % (b["id"], b["name"]))
        for index, aid in enumerate(b["choices"]):
            a = abilities.get(int(aid), {"name": "missing", "effect": "?", "unlockRank": None, "treeRow": None})
            rule = rules.get(int(aid), {})
            parts = ["rank %d" % (gate(a, index) - 1)]
            if a.get("treeRow"):
                parts.append("row %d" % a["treeRow"])
            if rule.get("requires"):
                parts.append("requires %s %s" % (rule.get("mode", "all"), ",".join(map(str, rule["requires"]))))
            if exclusive.get(int(aid)):
                parts.append("excludes " + ",".join(map(str, exclusive[int(aid)])))
            if rule.get("minPicks"):
                parts.append("after %d picks" % rule["minPicks"])
            lines.append("  %2d. #%-5d %-32s %s  [%s]" % (index + 1, int(aid), a["name"][:32], a.get("effect", ""),
                                                         "; ".join(parts)))
    warnings = check(commanders, rules, choice)
    if warnings:
        lines.append("")
        lines.extend("warning: " + w for w in warnings)
    return "\n".join(lines)
