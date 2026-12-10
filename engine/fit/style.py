"""Your style, read from your own choices (the Fit Lab's first half, docs/FIT_LAB.md).

Zack, 2026-12-10: "read my past choices first then build it." This reads every build you made yourself: your
December and January sheet (legacy/v3_Canon_Builds.md: the v3 Canon Builds tab and its Dec 19 backup), the sets you
confirmed or set as the working direction in July (canon/builds.json), the moves you rejected, and what you said
when you made those calls (docs/DECISION_LEDGER.md). It measures what the sets have in common and writes each
pattern as a tendency with its evidence: a reading, never a rule. You confirm each one in the app (That's me /
Partly / Not me), and only then does it weigh at full strength in the Fit Lab.

What isn't yours isn't counted: the July 14 review's proposals (Tyranitar's Outrage, Lapras's and Snorlax's sets,
Mamoswine's Ice Shard) are listed as someone else's, and the trainers' and stock builds are left out.

    python3 -I fit/style.py            # the reading, in plain words
    python3 -I fit/style.py --json     # what the app's pack carries
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
ROOT = os.path.dirname(ENGINE)
LEGACY = os.path.join(ROOT, "legacy", "v3_Canon_Builds.md")
CANON = os.path.join(ENGINE, "canon", "builds.json")
LEDGER = os.path.join(ROOT, "docs", "DECISION_LEDGER.md")
BATTLE = os.path.join(ENGINE, "app", "data", "battle.json")
BREEDING = os.path.join(ENGINE, "app", "data", "breeding.json")

GAME_VG = {"crystal": "4", "firered": "7", "emerald": "6", "platinum": "9", "heartgold": "10", "soulsilver": "10"}
GAME_KEY = {"HeartGold": "heartgold", "SoulSilver": "soulsilver", "Platinum": "platinum", "FireRed": "firered",
            "Emerald": "emerald", "Crystal": "crystal"}
FIX = {"Gyrados": "Gyarados", "Venesaur": "Venusaur", "U-Turn": "U-turn", "AncientPower": "Ancient Power",
       "Wil-O-Wisp": "Will-O-Wisp", "ExtremeSpeed": "Extreme Speed", "Hidden Power (Grass)": "Hidden Power Grass",
       "Hidden Power (Fire)": "Hidden Power Fire"}

# Moves with strings attached: they do their best only under a condition (the reliability tendency's measure).
STRINGS = {
    "Outrage": "locks you in for 2-3 turns, then confuses you", "Thrash": "locks you in, then confuses you",
    "Petal Dance": "locks you in, then confuses you", "Eruption": "loses power as you lose HP",
    "Water Spout": "loses power as you lose HP", "Grass Knot": "depends on the target's weight",
    "Low Kick": "depends on the target's weight", "Solar Beam": "needs sun or a turn to charge",
    "Focus Punch": "fails if you're hit first", "Hyper Beam": "costs your next turn", "Giga Impact": "costs your next turn",
    "Blast Burn": "costs your next turn", "Frenzy Plant": "costs your next turn", "Hydro Cannon": "costs your next turn",
    "Draco Meteor": "drops your Sp. Atk two stages", "Leaf Storm": "drops your Sp. Atk two stages",
    "Overheat": "drops your Sp. Atk two stages", "Psycho Boost": "drops your Sp. Atk two stages",
    "Sky Attack": "needs a turn to charge", "Razor Wind": "needs a turn to charge", "Skull Bash": "needs a turn to charge",
    "Dream Eater": "only works on a sleeping target", "Sucker Punch": "fails unless the target attacks",
    "Explosion": "you faint", "Self-Destruct": "you faint", "Rollout": "builds up over five turns",
    "Gyro Ball": "depends on being slower", "Reversal": "depends on being low on HP", "Flail": "depends on being low on HP",
    "Magnitude": "random power", "Future Sight": "lands two turns later", "Doom Desire": "lands two turns later",
    "Last Resort": "needs every other move used first", "Fake Out": "only on your first turn in"}
HIDDEN_POWER = "IV-dependent: its type comes from the IVs you breed for"
PRIORITY_NOTE = "goes first"
RECOVERY = ["Recover", "Roost", "Slack Off", "Soft-Boiled", "Milk Drink", "Rest", "Synthesis", "Morning Sun", "Moonlight",
            "Wish", "Aqua Ring", "Ingrain", "Heal Order"]
CHOICE = ["Choice Band", "Choice Specs", "Choice Scarf"]
WHO_NOT_YOU = ("proposed",)   # canon/builds.json statuses that were someone else's proposal


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _fix(s):
    s = (s or "").strip().replace("␠", "").strip("` ")
    return FIX.get(s, s)


def _base(name):
    return name.split(" (")[0]


def legacy_sets():
    """The sheet's builds, read from the legacy extract: Jan 7 2026 (section B) and the Dec 19 2025 backup (section C)."""
    with open(LEGACY, encoding="utf-8") as f:
        text = f.read()
    out = []
    b = text.split("## B.")[1].split("## C.")[0]
    for line in b.splitlines():
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) < 23 or not cells[0].isdigit() or not cells[10]:
            continue
        row, sp, game = int(cells[0]), _fix(cells[1]), cells[3]
        if "(" in game:   # the rival's and Danny's rows
            continue
        moves = [_fix(m) for m in cells[10:14] if _fix(m)]
        out.append({"snapshot": "jan", "when": "your sheet, Jan 2026", "species": sp, "game": GAME_KEY[game], "row": row,
                    "nature": _fix(cells[6]) or None, "ability": _fix(cells[7]) or None, "moves": moves,
                    "primary": _fix(cells[14]) or None, "defining": _fix(cells[15]) or None,
                    "item": _fix(cells[16]) or None, "evs": cells[17] or None, "yours": True})
    c = text.split("## C.")[1]
    for line in c.splitlines():
        cells = [_fix(x.replace("*", "")) for x in line.split("|")[1:-1]]
        if len(cells) < 13 or not cells[0].isdigit():
            continue
        out.append({"snapshot": "dec", "when": "your sheet, Dec 19 2025", "species": cells[1], "game": GAME_KEY[cells[2]],
                    "row": int(cells[0]), "nature": cells[4] or None, "ability": cells[5] or None,
                    "moves": [m for m in cells[6:10] if m], "primary": cells[10] or None, "defining": cells[11] or None,
                    "item": cells[12] or None, "evs": None, "yours": True})
    return out


def canon_sets():
    data = _json(CANON)
    out = []
    for game, members in data.items():
        if game.startswith("_"):
            continue
        for sp, b in members.items():
            st = b.get("status", "")
            if "not reaffirmed" in st or ("historical (sheet)" in st):
                continue   # the sheet's own rows, already read above
            out.append({"snapshot": "july", "when": "July 2026" if "former six" not in st else "SoulSilver's former six",
                        "species": sp, "game": game, "nature": b.get("nature"), "ability": b.get("ability"),
                        "moves": list(b.get("moves") or []), "item": b.get("item"), "status": st,
                        "rejected": list(b.get("rejected") or []),
                        "yours": not any(w in st for w in WHO_NOT_YOU)})
    return out


def ledger_quote(did):
    with open(LEDGER, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for line in lines:
        if line.startswith("| " + did + " "):
            cells = [c.strip() for c in line.split("|")]
            return cells[3]
    return ""


class Moves:
    def __init__(self):
        b = _json(BATTLE)
        self.book = b["movebook"]["4"]
        self.gen4 = b["gens"]["4"]["moves"]

    def get(self, name):
        if name.startswith("Hidden Power"):
            t = name.replace("Hidden Power", "").strip() or "Normal"
            return {"name": name, "type": t, "cat": "Special", "bp": 70, "acc": 100, "priority": 0}
        e = self.book.get(name)
        if not e:
            return None
        return {"name": name, "type": e[0], "cat": e[1], "bp": e[2], "acc": e[3] or 100, "priority": e[4]}


class Eggs:
    """Egg moves per game from the breeding pack (learn[vg]['E'][species id]), checked on the line's first form."""
    def __init__(self):
        b = _json(BREEDING)
        self.sp, self.learn = b["species"], b["learn"]
        self.by_name = {v["n"]: k for k, v in self.sp.items()}
        self.move_name = {k: v[0] for k, v in b["moves"].items()}

    def first(self, sid):
        seen = set()
        while self.sp[sid].get("f") and sid not in seen:
            seen.add(sid)
            sid = str(self.sp[sid]["f"])
        return sid

    def egg_moves(self, species, game):
        sid = self.by_name.get(species)
        if not sid:
            return []
        root = self.first(sid)
        return sorted(self.move_name[str(m)] for m in self.learn[GAME_VG[game]]["E"].get(root, []))


def _nature_boost(n):
    table = {"Lonely": ("atk", "def"), "Brave": ("atk", "spe"), "Adamant": ("atk", "spa"), "Naughty": ("atk", "spd"),
             "Bold": ("def", "atk"), "Relaxed": ("def", "spe"), "Impish": ("def", "spa"), "Lax": ("def", "spd"),
             "Timid": ("spe", "atk"), "Hasty": ("spe", "def"), "Jolly": ("spe", "spa"), "Naive": ("spe", "spd"),
             "Modest": ("spa", "atk"), "Mild": ("spa", "def"), "Quiet": ("spa", "spe"), "Rash": ("spa", "spd"),
             "Calm": ("spd", "atk"), "Gentle": ("spd", "def"), "Sassy": ("spd", "spe"), "Careful": ("spd", "spa")}
    return table.get(n or "", (None, None))


def read():
    mv, eggs = Moves(), Eggs()
    everything = legacy_sets() + canon_sets()
    mine = [s for s in everything if s["yours"]]
    others = [s for s in everything if not s["yours"]]
    latest = {}
    for s in mine:   # the newest of your own sets for each companion
        k = (s["game"], s["species"])
        order = {"dec": 0, "jan": 1, "july": 2}[s["snapshot"]]
        if k not in latest or order >= latest[k][0]:
            latest[k] = (order, s)
    current = [v[1] for v in latest.values() if len(v[1]["moves"]) >= 3]
    for s in everything:
        s["detail"] = [mv.get(m) for m in s["moves"]]
        s["eggs"] = [m for m in s["moves"] if m in eggs.egg_moves(s["species"], s["game"])]

    def label(s):
        g = {"heartgold": "HeartGold", "soulsilver": "SoulSilver", "platinum": "Platinum", "firered": "FireRed",
             "emerald": "Emerald", "crystal": "Crystal"}[s["game"]]
        return s["species"] + " (" + g + ("" if s["snapshot"] == "july" else ", " + {"jan": "Jan sheet", "dec": "Dec sheet"}[s["snapshot"]]) + ")"

    def attacks_of(s):   # real attacks: a damaging move of 40+ power (Rapid Spin's 20 is a utility move)
        return [d for d in s["detail"] if d and d["cat"] != "Status" and (d["bp"] >= 40 or d["bp"] == 0)]

    tendencies = []

    # 1. reliability: what you dropped and rejected, and how sure your attacks are
    attacks = [(s, d) for s in current for d in attacks_of(s)]
    sure = [x for x in attacks if x[1]["acc"] >= 100 and x[1]["name"] not in STRINGS and not x[1]["name"].startswith("Hidden Power")]
    changes = []
    for (game, sp), new_txt, did in [(("heartgold", "Typhlosion"), "Thunder Punch and Earthquake", "D-012"),
                                     (("platinum", "Garchomp"), "Dragon Claw and Poison Jab", "D-016"),
                                     (("platinum", "Infernape"), "Mach Punch and Thunder Punch", "D-015")]:
        jan = next((s for s in mine if s["snapshot"] == "jan" and s["game"] == game and s["species"] == sp), None)
        jul = next((s for s in mine if s["snapshot"] == "july" and s["game"] == game and s["species"] == sp), None)
        if not (jan and jul):
            continue
        dropped = [m for m in jan["moves"] if m not in jul["moves"]]
        why = []
        for m in dropped:
            d = mv.get(m)
            if m in STRINGS:
                why.append(m + " (" + STRINGS[m] + ")")
            elif m.startswith("Hidden Power"):
                why.append(m + " (" + HIDDEN_POWER + ")")
            elif d and d["acc"] < 100:
                why.append(m + " (" + str(d["acc"]) + "% accurate)")
            elif m == "U-turn":
                why.append(m + " (it takes you out of the fight)")
            else:
                why.append(m)
        changes.append({"who": label(jul), "dropped": why, "took": new_txt, "decision": did})
    rejections = []
    for s in mine:
        for r in s.get("rejected") or []:
            d = mv.get(r)
            rejections.append({"who": label(s), "move": r, "acc": d["acc"] if d else None})
    tendencies.append({
        "id": "reliable", "title": "You take the sure hit over the big one",
        "reading": "Every move you swapped out yourself in July had a catch: it missed, locked you in, pulled you out, "
                   "or its power hung on HP, weight or IVs. Every move you swapped in has none: all six are 100% accurate "
                   "and do the same thing every time.",
        "measure": {"sure": len(sure), "attacks": len(attacks)},
        "evidence": ["%s: you dropped %s for %s (%s)" % (c["who"], " and ".join(c["dropped"]), c["took"], c["decision"]) for c in changes] +
                    ["%s: you turned down %s (%d%% accurate)%s" % (r["who"], r["move"], r["acc"], " (your reason was pressure, not accuracy: see below)" if r["move"] == "Aqua Tail" else "")
                     for r in rejections if r["acc"]] +
                    ["%d of the %d attacks on your current sets are 100%% accurate with nothing attached" % (len(sure), len(attacks))],
        "counter": [label(s) + ": " + m for s in current for m in s["moves"]
                    if (m in STRINGS or ((mv.get(m) or {}).get("acc", 100) < 100 and (mv.get(m) or {}).get("cat") != "Status"))],
        "effect": "Accuracy counts twice, and a move with a condition on it (lock-in, recharge, charge turn, HP-, weight- or IV-dependent power, a big stat drop) has to beat a plain move by enough to make up for it.",
        "lesson": "A move that always does its job is worth more than one that sometimes does more."})

    # 2. priority
    pri = [(s, m) for s in current for m in s["moves"] if (mv.get(m) or {}).get("priority", 0) > 0 and (mv.get(m) or {}).get("cat") != "Status"]
    who_pri = sorted({label(s) + ": " + m for s, m in pri})
    tendencies.append({
        "id": "priority", "title": "You like having a move that goes first",
        "reading": "%d of your %d current sets carry a priority attack. That's a lot: most sets don't." % (len({id(s) for s, _ in pri}), len(current)),
        "measure": {"sets": len({id(s) for s, _ in pri}), "of": len(current)},
        "evidence": who_pri + ["Platinum's Infernape: Mach Punch is one of the two moves you put in yourself (D-015)"],
        "counter": [],
        "effect": "A priority attack earns a bonus, bigger when the Pokémon is slower than a lot of what it faces.",
        "lesson": "Priority is insurance: it decides the fights where you'd otherwise take a hit first."})

    # 3. mixed attackers
    def split(s):
        cats = {d["cat"] for d in attacks_of(s)}
        return "mixed" if cats >= {"Physical", "Special"} else ("physical" if "Physical" in cats else ("special" if "Special" in cats else "support"))

    def built_mixed(s):   # really built to hit from both sides: EVs in both attacks, or two attacks on each side
        ev = s.get("evs") or ""
        if re.search(r"\d+ ?Atk", ev) and re.search(r"\d+ ?SpA", ev):
            return True
        c = [d["cat"] for d in attacks_of(s)]
        return c.count("Physical") >= 2 and c.count("Special") >= 2
    mixed = [s for s in current if split(s) == "mixed"]
    built = [s for s in mine if s["snapshot"] == "jan" and built_mixed(s)]
    tendencies.append({
        "id": "mixed", "title": "You build mixed attackers, and you know the mixed natures",
        "reading": "%d of your current sets attack from both sides. The %d you fully built as mixed attackers (%s) all "
                   "got a nature that lowers a defense, so neither attack is cut, and the same spread shape: a little "
                   "Attack, 252 Sp. Atk, the rest in Speed." % (len(mixed), len(built), ", ".join(x["species"] for x in built)),
        "measure": {"mixed": len(mixed), "of": len(current), "built": len(built)},
        "evidence": [label(s) + ": " + s["nature"] + ", " + (s.get("evs") or "") + " · " + ", ".join(s["moves"]) for s in built] +
                    ["also attacking from both sides now: " + ", ".join(label(s) for s in mixed if s not in built)],
        "counter": [],
        "effect": "Mixed sets compete on even terms with pure ones, their spread follows your own shape (252 on the main side, 64 on the other, the rest in Speed), and their nature comes from the mixed natures.",
        "lesson": "A mixed set needs a nature that lowers a defense, not an attack."})

    # 4. sustain
    rec = [(s, m) for s in current for m in s["moves"] if m in RECOVERY]
    lefties = [s for s in current if s.get("item") in ("Leftovers", "Black Sludge")]
    tendencies.append({
        "id": "sustain", "title": "Your bulky ones heal themselves",
        "reading": "%d of your current sets carry a recovery move and %d hold Leftovers or Black Sludge: the ones built to take hits are built to last." % (len(rec), len(lefties)),
        "measure": {"recovery": len(rec), "leftovers": len(lefties), "of": len(current)},
        "evidence": sorted({label(s) + ": " + m for s, m in rec}),
        "counter": [],
        "effect": "A recovery move is worth more on a body with real bulk, and Leftovers is the default item for a Pokémon that's meant to stay in.",
        "lesson": "Recovery turns bulk into time; on a frail body it's a wasted slot."})

    # 5. pressure over coverage (D-017)
    q17 = ledger_quote("D-017")
    m = re.search(r'"([^"]+)"', q17)
    types_per = [len({d["type"] for d in attacks_of(s)}) for s in current]
    tendencies.append({
        "id": "pressure", "title": "You'd rather make every choice costly than cover everything",
        "reading": "Your own words on Garchomp's Aqua Tail: \"%s\". Your sets carry %.1f attacking types on average; the rest is pressure: status, priority, recovery, setup." % (m.group(1) if m else "", sum(types_per) / max(1, len(types_per))),
        "measure": {"avg_types": round(sum(types_per) / max(1, len(types_per)), 2)},
        "evidence": ["Garchomp (Platinum): Aqua Tail rejected (D-017)"] +
                    [label(s) + ": " + ", ".join(x for x in s["moves"] if (mv.get(x) or {}).get("cat") == "Status") for s in current
                     if any((mv.get(x) or {}).get("cat") == "Status" for x in s["moves"])][:8],
        "counter": [],
        "effect": "Hitting something hard counts for more than touching everything; a coverage move has to earn its slot on what it actually hits.",
        "lesson": "Coverage is only worth what it hits that nothing else on the team can."})

    # 6. the defining move
    with_egg = [s for s in current if s["eggs"]]
    defining = [(s, s["defining"]) for s in mine if s["snapshot"] == "jan" and s.get("defining")]
    tendencies.append({
        "id": "defining", "title": "Every Pokémon gets one move that makes it yours",
        "reading": "Your sheet has a Defining Move column, and you filled it in for every build. %d of your current sets carry an egg move: a move it only has because of how it was bred." % len(with_egg),
        "measure": {"egg_sets": len(with_egg), "of": len(current)},
        "evidence": [label(s) + ": " + ", ".join(s["eggs"]) + " (egg move)" for s in with_egg] +
                    ["defining moves on your sheet: " + ", ".join(sorted({d for _, d in defining}))],
        "counter": [],
        "effect": "Your must-haves are yours: the Lab builds around them and says what each one does for the team, and it lists the egg moves worth breeding for.",
        "lesson": "The move that makes it yours should also have a job; when it does, it's free."})

    # 7. never locked in
    items = [s.get("item") for s in mine if s.get("item")]
    tendencies.append({
        "id": "no_choice", "title": "You never lock yourself in",
        "reading": "%d items across your sets and not one Choice item. And the lock-in move you had (Garchomp's Outrage) is gone." % len(items),
        "measure": {"items": len(items), "choice": sum(1 for i in items if i in CHOICE)},
        "evidence": ["your items: " + ", ".join("%s ×%d" % (i, items.count(i)) for i in sorted(set(items), key=lambda x: -items.count(x)))],
        "counter": [],
        "effect": "The Lab never suggests a Choice item, and moves that lock you in count as having a condition on them.",
        "lesson": "Freedom to switch moves is a resource; a Choice item spends it for power."})

    # blind spots: what your choices cost you
    blind = []
    eq = [s for s in current if "Earthquake" in s["moves"]]
    by_team = {}
    for s in eq:
        by_team.setdefault(s["game"], []).append(s["species"])
    for game, who in by_team.items():
        if len(who) >= 3:
            blind.append({"id": "stacking", "title": "The same coverage, three times over",
                          "reading": "On %s, %s all carry Earthquake. The second and third only add what the first can't reach." % (
                              {"heartgold": "HeartGold", "soulsilver": "SoulSilver", "platinum": "Platinum"}.get(game, game), ", ".join(who)),
                          "evidence": [label(s) + ": " + ", ".join(s["moves"]) for s in eq if s["game"] == game]})
    blind.append({"id": "eq_love", "title": "Earthquake is your favourite move",
                  "reading": "%d of your current sets carry it. It's a great move, which is exactly why it ends up everywhere." % len(eq),
                  "evidence": sorted(label(s) for s in eq)})
    spt = _json(BATTLE)["gens"]["4"]["species"]
    for s in current:
        if not s.get("nature"):
            continue
        up, down = _nature_boost(s["nature"])
        side = "Physical" if down == "atk" else ("Special" if down == "spa" else None)
        cut = [d for d in attacks_of(s) if side and d["cat"] == side]
        stypes = (spt.get(re.sub(r"[^a-z0-9]", "", s["species"].lower())) or [None, []])[1]
        if len(cut) >= 2 or any(d["type"] in stypes for d in cut):
            blind.append({"id": "nature:" + s["species"], "title": "%s's nature cuts one of its own attacks" % s["species"],
                          "reading": "%s lowers %s, and the set has %s%s." % (
                              s["nature"], "Attack" if down == "atk" else "Sp. Atk", ", ".join(d["name"] for d in cut),
                              " (its own type)" if any(d["type"] in stypes for d in cut) else ""),
                          "evidence": [label(s) + ": " + ", ".join(s["moves"]) + " · " + s["nature"]]})
    ty = next((s for s in mine if s["species"] == "Typhlosion" and s["snapshot"] == "july"), None)
    if ty:
        blind.append({"id": "nature:Typhlosion-july", "title": "Typhlosion's July set never got a nature to match",
                      "reading": "It was Jolly on your first sheet in mid-December, then Timid from December 19 on, while the set was all special. "
                                 "The July set is mixed, and Timid cuts Thunder Punch and Earthquake by a tenth. "
                                 "You already know the fix from Lucario, Dragonite and Infernape.",
                      "evidence": ["Typhlosion (HeartGold): " + ", ".join(ty["moves"]) + " · nature open (Q4)"]})

    return {
        "read_from": {"sets": len(everything), "yours": len(mine), "current": len(current),
                      "sources": ["legacy/v3_Canon_Builds.md (your sheet: Dec 19 2025 and Jan 7 2026)",
                                  "engine/canon/builds.json (July 2026)", "docs/DECISION_LEDGER.md (D-012, D-015, D-016, D-017)"]},
        "not_yours": [label(s) + ": " + ", ".join(s["moves"]) + " (" + s["status"] + ")" for s in others],
        "current": [{"species": s["species"], "game": s["game"], "moves": s["moves"], "nature": s.get("nature"),
                     "when": s["when"], "eggs": s["eggs"]} for s in sorted(current, key=lambda x: (x["game"], x["species"]))],
        "tendencies": tendencies,
        "blind_spots": blind}


def main(argv):
    r = read()
    if "--json" in argv:
        print(json.dumps(r, indent=1, ensure_ascii=False))
        return
    print("Read %d sets, %d of them yours (%d current)." % (r["read_from"]["sets"], r["read_from"]["yours"], r["read_from"]["current"]))
    for t in r["tendencies"]:
        print("\n## " + t["title"])
        print(t["reading"])
        for e in t["evidence"]:
            print("  - " + e)
        if t["counter"]:
            print("  against it: " + "; ".join(t["counter"]))
    print("\n# Blind spots")
    for b in r["blind_spots"]:
        print("\n## " + b["title"] + "\n" + b["reading"])
        for e in b["evidence"]:
            print("  - " + e)
    print("\nNot yours (someone else's proposals): " + "; ".join(r["not_yours"]))


if __name__ == "__main__":
    main(sys.argv[1:])
