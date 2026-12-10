// The Fit Lab's engine (web/46_fit.html, docs/FIT_LAB.md) in node, with the battle engine and the packs:
// HeartGold Typhlosion with Extrasensory kept must come back as a real fit; your builds are appraised (Tyranitar's
// January set is the peak, Typhlosion's July set is special, Crobat isn't yet and its Fly is never the one move; every
// angle it earns clears that angle's own bar, D-087); every
// member of every team reads without an error; and a few things that must hold whatever the weights say.
// Run: node engine/app/test_fit.mjs [--show game/Species[/Must,Must]]
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const read = (f) => JSON.parse(fs.readFileSync(path.join(HERE, 'data', f), 'utf8'));
const part = (f) => fs.readFileSync(path.join(HERE, 'web', f), 'utf8').replace(/^<script>/, '').replace(/<\/script>\s*$/, '');
const ctx = { console, Buffer };
ctx.window = ctx; ctx.self = ctx; ctx.globalThis = ctx;
vm.createContext(ctx);
vm.runInContext(read('calc.json').code, ctx);
vm.runInContext(part('27_battle.html') + '\nthis.Battle = Battle;', ctx);
vm.runInContext(part('46_fit.html') + '\nthis.Fit = Fit;', ctx);
ctx.Battle.init(read('battle.json'), ctx.calc);
const FP = read('fit.json');
ctx.Fit.init(ctx.Battle, FP);
const Fit = ctx.Fit;
const fails = [];
const ok = (c, msg) => { if (!c) fails.push(msg); };
const W = { reliable: 0.5, priority: 0.5, mixed: 0.5, sustain: 0.5, pressure: 0.5, defining: 0.5, no_choice: 0.5 };
const args = process.argv.slice(2);

function show(r) {
  const f = r.fit;
  console.log(`${r.species} (${r.game}) vs ${r.field.size} opponents · fit: ${f.moves.join(' / ')} · ${f.nature} · ${f.item} · ${f.kind}`);
  console.log(`  score ${f.total.toFixed(1)} = reach ${f.reach.toFixed(1)} + ${f.utils.map((u) => u.move + ' ' + u.v.toFixed(1)).join(', ') || 'no status'} + extra ${f.extra.toFixed(1)}; 2HKO ${f.reached}/${r.field.size}, OHKO ${f.hard}`);
  for (const m of f.moves) { const j = f.jobs[m]; console.log(`   ${m}: best hit on ${j.all.length} (${j.unanswered.length} nobody else answers) ${j.unanswered.slice(0, 4).map((p) => p.r.X.species + ' ' + Math.round(p.pct) + '%').join(', ')}`); }
  if (r.yours) console.log(`  yours: ${r.yours.moves.join(' / ')} · ${r.yours.nature} · ${r.yours.total.toFixed(1)}; fit gains ${r.vs.gains.map((p) => p.r.X.species).join(', ')}; loses ${r.vs.loses.map((p) => p.r.X.species).join(', ')}`);
  for (const v of r.verdicts) console.log(`  must ${v.move}: costs ${v.cost.toFixed(1)}; without it: ${v.without ? v.without.moves.join(' / ') : '-'}  (${v.how})`);
  for (const a of r.alternatives) console.log(`  alt: +${a.in.join(', ')} −${a.out.join(', ')} (${a.delta.toFixed(1)}) ${a.set.nature}`);
  if (r.reconsider) console.log(`  with ${r.reconsider.back.join(', ') || 'nothing'} back in: ${r.reconsider.set.moves.join(' / ')} (${r.reconsider.delta.toFixed(1)})`);
  if (r.plain) console.log(`  without your style: ${r.plain.moves.join(' / ')} · ${r.plain.nature}`);
  for (const e of r.eggs.slice(0, 3)) console.log(`  egg ${e.move}: ${e.delta.toFixed(1)}`);
  console.log(`  team holes: ${r.read.holes.join(', ')}; its job: ${r.read.job.join(', ')}; unanswered: ${r.read.unanswered.length}`);
}

const t0 = Date.now();
const ruled = (game, sp) => Object.keys(((FP.teams[game].members.find((m) => m.species === sp) || {}).set || {}).ruled_out || {});
const ty = Fit.advise({ game: 'heartgold', species: 'Typhlosion', must: ['Extrasensory'], rejected: ruled('heartgold', 'Typhlosion'), weights: W });
show(ty);
ok(ty.fit.moves.includes('Extrasensory'), 'Typhlosion: the must-have is in the fit');
ok(ty.fit.moves.length === 4, 'Typhlosion: four moves');
ok(ty.fit.moves.some((m) => Fit.info(4, m).type === 'Fire'), 'Typhlosion: carries a Fire attack');
ok(!/Choice/.test(ty.fit.item), 'never a Choice item');
ok(!ty.fit.moves.includes('Eruption'), 'Typhlosion: Eruption stays out (D-012) unless let back in');
ok(ty.reconsider && ty.reconsider.back.includes('Eruption'), 'Typhlosion: the Lab says what letting Eruption back in would do');
ok(ty.verdicts.length === 1 && ty.verdicts[0].how && /egg/.test(ty.verdicts[0].how), 'Extrasensory reads as an egg move');
ok(ty.yours && ty.yours.moves.length === 4, 'Typhlosion: its July set is read');
console.log('Typhlosion in', Date.now() - t0, 'ms');

// the appraisal (your build, and what makes it special): the seal is earned, never handed out
const appr = (game, sp) => Fit.appraise({ game, species: sp, weights: W, rejected: ruled(game, sp) });
const tt = appr('heartgold', 'Tyranitar');
ok(tt.verdict === 'peak' && tt.rank === 1, 'Tyranitar (your January set) is the peak: nothing it could run scores higher');
const ty2 = appr('heartgold', 'Typhlosion');
ok(ty2.verdict === 'special', 'Typhlosion (your July set) is special');
ok(ty2.beyond.some((p) => p.r.X.species === 'Gyarados'), 'Typhlosion: it 2HKOs Gyarados, which the top-scoring set doesn\'t');
ok(!ty2.best.moves.includes('Eruption'), 'the yardstick keeps your calls: no Eruption in the top-scoring set');
const cro = appr('heartgold', 'Crobat');
ok(cro.verdict === 'notyet' && cro.oneMove && cro.oneMove.move !== 'Fly', 'Crobat: not yet, and the one move is never its field move');
ok(cro.fieldDuty.includes('Fly') && cro.keep.find((k) => k.move === 'Fly').field, 'Crobat: Fly is the journey\'s move (D-018), in every set it is measured against');
// the angles (D-087): other ways a build is peak or special, each with its own bar
const has = (a, id, f) => a.angles.find((x) => x.id === id && (!f || f(x)));
ok(has(ty2, 'fight', (x) => x.trainer === 'Koga (rematch)' && x.verdict === 'peak'), 'Typhlosion: peak against Koga\'s rematch party');
ok(has(ty2, 'signature', (x) => x.moves.includes('Extrasensory') && x.moves.includes('Thunder Punch')), 'Typhlosion: special as the best that keeps Extrasensory and Thunder Punch');
ok(!has(ty2, 'fight', (x) => x.trainer === 'Bruno'), 'Typhlosion: the first Bruno fight (top 6%) does not earn it; only the rematch does');
ok(!has(cro, 'threats') && has(cro, 'place') && cro.angles.every((x) => x.verdict !== 'peak'), 'Crobat: its place on the team, but no threats angle (95% of its sets do as well)');
const angleBars = (a, label) => {
  for (const x of a.angles) {
    if (['fight', 'reach', 'power', 'first', 'walls', 'threats'].includes(x.id) || (x.id === 'team' && !x.filled)) ok(x.share <= x.bar + 1e-9, `${label}: ${x.id} over its bar`);
    if (['signature', 'yourway', 'kind', 'road'].includes(x.id)) ok(x.rank === 1 || x.pct >= a.bars.sub - 1e-9, `${label}: ${x.id} under its bar`);
    if (x.id === 'plain') ok(x.rank === 1 || x.pct >= a.bar - 1e-9, `${label}: plain under the bar`);
    if (x.id === 'place') ok(x.verdict === 'special', `${label}: place is never a peak`);
    if (x.id === 'team' && x.filled) ok(x.hits.length === x.holes && x.holes >= 3, `${label}: the team's answer, every one`);
  }
};
[tt, ty2, cro].forEach((a) => angleBars(a, a.species));
console.log(`appraisal: Tyranitar #${tt.rank}/${tt.of}, Typhlosion #${ty2.rank}/${ty2.of} (${Math.round(ty2.pctBest * 100)}%, ${ty2.angles.length} angles), Crobat ${cro.verdict} (${cro.oneMove.move} -> ${cro.oneMove.swap})`);

if (args[0] === '--show') {
  const [game, sp, must] = args[1].split('/');
  show(Fit.advise({ game, species: sp, must: must ? must.split(',') : [], rejected: ruled(game, sp), weights: W }));
} else {
  // every member of every team reads without an error, in reasonable time
  for (const [game, team] of Object.entries(FP.teams)) {
    for (const m of team.members) {
      const t = Date.now();
      let r = null;
      try { r = Fit.advise({ game, species: m.species, must: [], rejected: ruled(game, m.species), weights: W }); } catch (e) { fails.push(`${game} ${m.species}: ${String(e.stack).slice(0, 300)}`); continue; }
      ok(r && r.fit && r.fit.moves.length >= 1, `${game} ${m.species}: no fit`);
      if (r) console.log(`${game.padEnd(10)} ${m.species.padEnd(11)} ${r.fit.moves.join(' / ')} · ${r.fit.nature} · ${r.fit.item}  (${Date.now() - t} ms)`);
      if (m.set && m.set.moves && m.set.moves.length) {
        let a = null;
        try { a = Fit.appraise({ game, species: m.species, weights: W, rejected: ruled(game, m.species) }); } catch (e) { fails.push(`${game} ${m.species} appraisal: ${String(e.stack).slice(0, 300)}`); continue; }
        ok(a && a.rank >= 1 && a.rank <= a.of && ['peak', 'special', 'notyet'].includes(a.verdict), `${game} ${m.species}: appraisal`);
        ok(a.verdict !== 'special' || a.pctBest >= a.bar, `${game} ${m.species}: special means over the bar`);
        angleBars(a, `${game} ${m.species}`);
        if (game === 'soulsilver' && m.species === 'Dragonite') ok(has(a, 'team', (x) => x.filled && x.verdict === 'peak'), 'Dragonite: not yet overall, but it 2HKOs every opponent nobody else on its team does');
        console.log(`${''.padEnd(22)} your set: ${a.verdict} #${a.rank}/${a.of} (${Math.floor(a.pctBest * 100)}% of the best); angles: ${a.angles.map((x) => (x.verdict === 'peak' ? '*' : '') + x.id + (x.trainer ? ' ' + x.trainer : '')).join(', ') || 'none'}`);
      }
    }
  }
  // style off and on: a zero-weight read must still be a set, and a must-have that isn't learnable is just ignored by the search
  const plain = Fit.advise({ game: 'heartgold', species: 'Typhlosion', must: ['Extrasensory'], weights: {} });
  ok(plain.fit.moves.includes('Extrasensory'), 'zero weights still keep the must-have');
  // a rejected move never comes back
  const rej = Fit.advise({ game: 'heartgold', species: 'Typhlosion', must: [], rejected: ['Eruption', 'Flamethrower'], weights: W });
  ok(!rej.fit.moves.includes('Eruption') && !rej.fit.moves.includes('Flamethrower'), 'rejected moves stay out');
}
console.log(fails.length ? 'FAIL\n  ' + fails.join('\n  ') : 'OK', 'in', Date.now() - t0, 'ms');
process.exit(fails.length ? 1 : 0);
