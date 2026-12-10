"""The Fit Lab's pack (docs/FIT_LAB.md): app/data/fit.json.

    style    your style, read from your own past choices (fit/style.py): the tendencies, their evidence, the blind spots
    teams    each chapter's six as the canon register has them (canon/rosters.json + canon/builds.json): the team
             context the Lab fits a member into; a member with no recorded set gets the battle engine's strongest set
             in the browser, and says so
    rival    the rival's six (D-019), one more opponent to fit against
    how      for every companion and rival in its game: how it learns each move there (level, egg, tutor, TM, HM),
             from the breeding pack and the organism pack's machines
    eggs     the egg moves of each companion's line in its game (what's worth breeding for)
    weight   every species' weight in kg (Low Kick and Grass Knot hit by weight)

    python3 -I app/fit_pack.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(HERE)
sys.path.insert(0, ENGINE)
from fit import style  # noqa: E402

DATA = os.path.join(HERE, "data")
GAME_VG = style.GAME_VG
FIELD = {"Cut", "Fly", "Surf", "Strength", "Flash", "Rock Smash", "Waterfall", "Dive", "Whirlpool", "Rock Climb", "Defog"}


def load(name, where=DATA):
    with open(os.path.join(where, name), encoding="utf-8") as f:
        return json.load(f)


def build():
    rosters = load("rosters.json", os.path.join(ENGINE, "canon"))
    builds = load("builds.json", os.path.join(ENGINE, "canon"))
    breeding, organism = load("breeding.json"), load("organism.json")
    gen4 = load("gen4.json", os.path.join(ENGINE, "data_battle"))
    read = style.read()
    sheet = {(s["game"], s["species"]): s for s in style.legacy_sets() if s["snapshot"] == "jan"}

    names = {v["n"]: k for k, v in breeding["species"].items()}
    mname = {k: v[0] for k, v in breeding["moves"].items()}

    def chain(sid):
        out = [sid]
        while breeding["species"][out[-1]].get("f"):
            out.append(str(breeding["species"][out[-1]]["f"]))
        return out   # the species, then what it evolved from

    def how(species, game):
        sid, vg = names.get(species), GAME_VG[game]
        if not sid:
            return {}
        L, out = breeding["learn"][vg], {}
        mach = organism["machines"].get(vg) or {}
        for i, cid in enumerate(chain(sid)):
            who = "" if i == 0 else " (as " + breeding["species"][cid]["n"] + ")"
            lv = L["L"].get(cid, [])
            for j in range(0, len(lv), 2):
                out.setdefault(mname[str(lv[j])], "level %d%s" % (lv[j + 1], who) if lv[j + 1] > 1 else "knows it from the start" + who)
            for m in L["T"].get(cid, []):
                out.setdefault(mname[str(m)], "move tutor" + who)
            bits = (mach.get("have") or {}).get(cid)
            if bits:
                for k, (mid, label) in enumerate(mach["m"]):
                    if (int(bits[k // 4], 16) >> (k % 4)) & 1:
                        out.setdefault(mname[str(mid)], label + who)
        root = chain(sid)[-1]
        for m in L["E"].get(root, []):
            out.setdefault(mname[str(m)], "egg move (bred as " + breeding["species"][root]["n"] + ")")
        return out

    # the moves you swapped out yourself in July: the Lab leaves them out unless you let it back in
    ruled = {}
    for (game, sp), did in [(("heartgold", "Typhlosion"), "D-012"), (("platinum", "Garchomp"), "D-016"), (("platinum", "Infernape"), "D-015")]:
        b, s = (builds.get(game) or {}).get(sp), sheet.get((game, sp))
        if b and s:
            ruled[(game, sp)] = {m: "you swapped it out in July (" + did + ")" for m in s["moves"] if m not in b["moves"]}

    teams, how_all, eggs = {}, {}, {}
    for ch in rosters["chapters"]:
        game, members = ch["game"], []
        for sp in ch["roster"]:
            b = (builds.get(game) or {}).get(sp)
            src, proposal = None, None
            if b and b.get("moves") and len(b["moves"]) >= 3:
                src = {"moves": b["moves"], "nature": b.get("nature"), "ability": b.get("ability"), "item": b.get("item"),
                       "source": b.get("status", ""), "yours": "proposed" not in b.get("status", "")}
            # a set someone else proposed isn't yours: your own sheet's set comes first, the proposal rides along
            if (not src or not src["yours"]) and (game, sp) in sheet:
                proposal = src
                s = sheet[(game, sp)]
                src = {"moves": s["moves"], "nature": s["nature"], "ability": s["ability"], "item": s["item"],
                       "source": "your sheet, Jan 2026", "yours": True}
            if src:
                src["field"] = [m for m in src["moves"] if m in FIELD]
                src["ruled_out"] = dict(ruled.get((game, sp), {}))
                for m in (b or {}).get("rejected") or []:
                    src["ruled_out"].setdefault(m, "you rejected it")
                if proposal:
                    src["proposal"] = {"moves": proposal["moves"], "nature": proposal["nature"], "source": proposal["source"]}
            members.append({"species": sp, "set": src})
            how_all.setdefault(game, {})[sp] = how(sp, game)
            eggs.setdefault(game, {})[sp] = style.Eggs().egg_moves(sp, game)
        teams[game] = {"game": game, "thesis": ch["thesis"], "status": ch["status"], "decision": ch["decision"], "members": members}
    for sp in rosters["rival"]["roster"]:
        for game in ("heartgold", "soulsilver", "platinum"):
            how_all.setdefault(game, {}).setdefault(sp, how(sp, game))
    weight = {k: v.get("weightkg") for k, v in gen4["species"].items() if v.get("weightkg")}
    return {"_note": "The Fit Lab's pack (app/fit_pack.py, docs/FIT_LAB.md): your style read from your own choices, "
                     "each chapter's six, the rival, how each companion learns each move in its game, egg moves, weights.",
            "style": read, "teams": teams, "rival": rosters["rival"]["roster"], "how": how_all, "eggs": eggs, "weight": weight}


def main():
    pack = build()
    path = os.path.join(DATA, "fit.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(pack, fh, ensure_ascii=False, separators=(",", ":"))
    print("fit.json %.0f KB: %d tendencies, %d blind spots, %d teams" % (
        os.path.getsize(path) / 1024, len(pack["style"]["tendencies"]), len(pack["style"]["blind_spots"]), len(pack["teams"])))


if __name__ == "__main__":
    main()
