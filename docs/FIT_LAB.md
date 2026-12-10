# The Fit Lab

> Zack, December 2026: *"I want this lab to teach me something ... in a lot of the other labs, I have strong opinions and
> I know what I want ... With this, I'm trying to, in a sense, learn and optimize in a world that I don't fully
> understand. So it's just like when I say, hey, I want a Typhlosion ... mine is special. Mine knows Extrasensory. And
> then I want this kind of lab to tell me, okay, you want yours to know Extrasensory. Let's look at who else you have on
> your team. And this is the fit that's going to be the best for you ... given who you have on your team, how you like
> to battle, what your style is, what your goals are."*
>
> Then: *"yes, read my past choices first then build it."* (D-085)

> And then: *"okay now that you kinda see how to do it that way. i want it to instead of telling you how to optimize,
> make you feel like the build you built is special if its good."* (D-086)

**Since D-086, each member's page leads with your build** (`#/fit/<game>/<Species>`): measured against every set it
could run, and if it's good, what makes it special. The advisor below is still there, as the Tinker tab
(`#/fit/<game>/<Species>/tinker`).

## Your build (D-086)

`Fit.appraise` in `web/46_fit.html`; the page is in `web/47_fit.html`.

**The yardstick.** Every four-move set from the Pokémon's strongest moves (the advisor's shortlist, with your own moves
always in it), one Hidden Power each, none of the moves you've ruled out, and any field move your set carries for the
journey (D-018) in every one of them. Each is scored exactly as the advisor scores a fit. Typhlosion: 4,420 sets;
Tyranitar: 4,845; Crobat, with Fly in all of them: 1,088.

**The seal.** *Special*: within 13% of the best of them. *Peak*: nothing scores higher, or within 2%. *Not yet*:
anything else. The bar is one number, `SPECIAL = 0.87`, and it doesn't move to make anyone feel good: across the 17 sets
on record, 1 peak, 9 special, 7 not yet.

**What the page says, all of it measured:**

- the headline: rank, top %, share of the best, and the one thing that's most its own;
- **what only yours does**: the opponents your set 2HKOs that the top-scoring set doesn't, and the ones nobody else on
  the team 2HKOs;
- **its big moments**: its hits on the Champion's and Red's Pokémon (Elite Four rematches included), and its one-hit KOs;
- **every move and its job**, with *nothing it learns does this better* on a move no replacement beats by more than
  0.75, and *the journey's move* on a field move;
- **built like you build**: the tendencies the set itself shows, and the moves that took work (egg and tutor moves);
- for a set that isn't there yet: **what already works**, and **one move from special** (the single swap that gains
  most, never a field move): the only change the page suggests;
- someone else's proposal is measured too, and says so.

The home page puts each member's seal on its tile as it's measured. The builder links to the page for a Pokémon on a
team (*★ What makes this build special*).

**Where it started:** your January Tyranitar (Earthquake / Dragon Dance / Crunch / Rock Slide) is the peak, #1 of 4,845.
Your July Typhlosion is special: #241 of 4,420, 91% of the best, and it 2HKOs Lance's Gyarados (Thunder Punch) and
Karen's Houndoom (Earthquake), which the top-scoring set can't. Crobat isn't yet (75%): Toxic for Brave Bird would make
it 92%.

## The advisor (the Tinker tab)

The other labs show an idea you already have. This one starts from what's yours (the move that makes it yours, a
nature) and tells you what fits around it, and why, in sentences.

## Where it lives

| Page | What it does |
|---|---|
| `#/fit` | Your style in seven chips, and the six teams. Pick a member. A game with a team saved in the app shows that team; one without shows the canon register's six, labelled as from before the fresh start (D-078). |
| `#/fit/you` | **What your choices say.** Seven tendencies and three blind spots, read from your own sets, each with its evidence, what it changes in the Lab, and the lesson in it. *That's me / Partly / Not me* on each (saved to Your Calls as `STYLE-<id>`). |
| `#/fit/<game>/<Species>` | **Your build** (D-086): what makes it special, if it's good. See below. |
| `#/fit/<game>/<Species>/tinker` | **The advisor.** Left: what's yours (must-have moves, a nature, the moves you've ruled out, the field). Right: the fit, what this read teaches, your must-haves (earning their slot or a cost you've chosen), each move's job, your set against the fit, the price of the moves you ruled out, the sets close behind, the same read without your style, the team around it, egg moves, and the method. |

Nothing here writes canon (D-063). Must-haves stay in this browser (`bt-fit:<game>:<Species>`); a fit you like is a
Showdown paste you take to the builder yourself.

## Reading your style (`engine/fit/style.py`)

`python3 -I engine/fit/style.py` prints the reading; `--json` dumps it.

**Read from:** your sheet (`legacy/v3_Canon_Builds.md`, December 19 2025 and January 7 2026), the July builds
(`engine/canon/builds.json`) and your own words in the ledger (D-012, D-015, D-016, D-017). 42 sets, 38 yours, 21
current. **Not yours:** the July 14 review's proposals (Tyranitar, Mamoswine, Lapras, Snorlax) are left out and
listed as such.

| Tendency | What it rests on | What it changes in the Lab |
|---|---|---|
| `reliable` You take the sure hit over the big one | Every move you swapped out in July had a catch (Eruption, Hidden Power Grass, Outrage, Stone Edge, Grass Knot, U-turn); Focus Blast turned down; 52 of 61 current attacks are 100% accurate with nothing attached | Accuracy counts `1 + w` times; a move with a catch pays a further `12% × w` |
| `priority` You like having a move that goes first | 8 of 21 current sets carry priority | `3 × w` points for a set with a priority attack |
| `mixed` You build mixed attackers, and you know the mixed natures | The three fully built mixed sets all got a nature that lowers a defense, on the same spread shape | A mixed set uses your shape (252 main side, 64 the other, 192 Speed) and the defense-lowering natures |
| `sustain` Your bulky ones heal themselves | 8 sets carry recovery, 8 hold Leftovers or Black Sludge | Recovery is worth `(0.6 + 0.8w)` × its base, scaled by bulk |
| `pressure` You'd rather make every choice costly than cover everything | D-017, in your words; 2.6 attacking types per set | A KO counts `0.25w` extra; a second answer of another type counts `0.3 − 0.2w` of itself; status and Taunt/Encore count `0.7 + 0.6w` |
| `defining` Every Pokémon gets one move that makes it yours | Your sheet's Defining Move column; 11 current sets carry an egg move | The must-haves; egg moves listed and priced |
| `no_choice` You never lock yourself in | 22 items, no Choice item | Never a Choice item; lock-in moves carry a catch |

`w` is your answer: *That's me* 1, *Partly* 0.5, *Not me* 0, unanswered 0.5.

**Blind spots:** Earthquake three times on HeartGold; Earthquake on six current sets; Typhlosion's July set never got a
nature to match (Jolly on your first sheet in mid-December, Timid from December 19 on, both while the set was all
special).

## The advisor (`engine/app/web/46_fit.html`, `Fit`)

Written once, in the browser, over the battle engine (`27_battle.html`) and `app/data/fit.json`. No Python twin and no
parity test: the post-mortem's point was that rigor ate the fun, and this lab is a read, not a record.
`app/test_fit.mjs` runs it in node (Typhlosion with Extrasensory, and every member of every team);
`tests/test_engines.py FitLab` runs that and checks the reading and the pack.

**The model, in plain words.**

- **The field:** the game's big fights from `battle.json` (Elite Four, Champion, rematches, Red), each distinct set
  once; or the first run only, the rematches, your rival (the battle engine's strongest set for each of the D-019 six).
- **Level for level:** everyone at 100. Yours on your spread shapes; opponents at IVs 31, EVs 85, neutral nature
  (D-047's peak default).
- **Damage:** the Gen 3-4 formula with the average roll, STAB, type matchups with abilities, the attacker's abilities that
  multiply damage (Technician, Huge/Pure Power, Adaptability, Iron Fist, Skill Link; Hustle with its accuracy cost) and a
  Light Ball. Hidden Power at 70, Low Kick/Grass Knot by weight, Seismic Toss/Night Shade fixed. Weather, other items,
  crits and the AI's choices stay out.
- **A hit's worth:** the share of HP it takes, capped at a KO, times accuracy (counted `1 + w.reliable` times), times its
  catch (lock-in 0.9, recharge 0.65, HP-dependent 0.85, a turn to charge 0.5 ...), times 0.85 when the opponent moves
  first and you have no priority.
- **Each opponent** counts its best hit, plus a share of the best hit of another type (the second answer).
- **The team:** an opponent nobody else on the team 2HKOs weighs 2.5; +0.5 if it threatens three or more of the team;
  +0.5 if this member walls it while two or more of the team are weak to it.
- **Status moves** on the same scale (a point is 1% of the weighted field). Setup is what one boost adds to its hits,
  at a fraction (`0.2 + 0.15 × pressure`, scaled by bulk): it costs a turn you have to live through. Curse slows you.
- **The search:** the top attacks (two per type, three with priority, at most three Hidden Powers, 14 in all) and the six
  status moves that add most beside the two strongest attacks; every combination of the open slots (one Hidden Power per set; Return over Frustration), every nature
  that suits the set's shape. Precomputed per nature and move, so a read takes about a second.

**What it says:** the fit (moves, nature, EVs, item, ability, a paste); the few things the read teaches; each must-have
as *earns its slot* or *a cost you've chosen*, with what the set without it would reach; each move's job (the
opponents it's the best hit on, and the ones nobody else on the team hits that hard); your set against the fit (what the
fit picks up and gives up); the moves you've ruled out (D-012, D-015, D-016, D-017, rejections) stay out, and the Lab
says what letting them back in would be worth; the sets close behind; the same read with every tendency at zero; the
team's weak spots and the member's job in them; egg moves and what each would do.

## Typhlosion, the example it was built on

HeartGold, Extrasensory kept, Eruption / Hidden Power Grass / Focus Blast ruled out, against the 62 sets of the big
fights:

- **The fit:** Extrasensory / Flamethrower / Hidden Power Ice / Will-O-Wisp, Modest, Life Orb.
- **Extrasensory earns its slot:** the best hit on 14 of 62 (Koga's and Bruno's Poison and Fighting types).
- **Against your set:** the fit swaps Thunder Punch and Earthquake for Hidden Power Ice and Will-O-Wisp, picks up Lance's
  Dragonites, Aerodactyl, Salamence, Garchomp and Altaria, and gives up Gyarados and Houndoom.
- **For your set as it is,** the best nature is Mild (the blind spot, answered).
- **Eruption back in** would be worth about two points; your call (D-012) stands.
