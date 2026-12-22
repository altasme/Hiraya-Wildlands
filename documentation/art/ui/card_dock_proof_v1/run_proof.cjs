// Runs the browser PROTOTYPE through the DES-1..6 behaviours and records checks + screenshots. Evidence class: prototype in headless Chromium at the nominal
// 1640x720 device-pixel viewport (canvas 2460x1080 game px). NOT the integrated build, NOT a device.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const URL = 'file://' + path.resolve(__dirname, 'index.html') + '#review';
const results = []; const rec = (id, rule, ok, detail) => { results.push({ id, rule, pass: !!ok, detail }); console.log((ok ? 'PASS ' : 'FAIL ') + id + ' ' + rule + (detail ? '  ' + JSON.stringify(detail) : '')); };
const inter = (a, b) => !(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y);
(async () => {
  const br = await chromium.launch(); const pg = await br.newPage({ viewport: { width: 1640, height: 720 }, deviceScaleFactor: 1.5 });
  await pg.goto(URL); await pg.waitForTimeout(600);
  const sc = 1640 / 2460, pt = (x, y) => [x * sc, y * sc];
  const ev = (f, ...a) => pg.evaluate(f, ...a);
  const shot = async (n) => { await pg.evaluate(() => document.getElementById('side').style.display = 'none'); await pg.screenshot({ path: path.join(__dirname, 'screenshots', n + '.png') }); await pg.evaluate(() => { if (location.hash.includes('review')) document.getElementById('side').style.display = 'block'; }); };
  const reset = async () => { await ev(() => { __proof.S.ap = 2; __proof.S.cdLeft.card_shock_coil = 0; __proof.S.hint = false; __proof.cancel(); }); };
  const press = async (cx, cy, ms) => { const [x, y] = pt(cx, cy); await pg.mouse.move(x, y); await pg.mouse.down(); await pg.waitForTimeout(ms); await pg.mouse.up(); await pg.waitForTimeout(150); };
  const cardC = (i) => [40 + i * 360 + 100, 872 + 80];   // a spot on the card away from the info control
  // ---- DES-6 / DES-4 resting card: content, no hidden info, no overlap ----
  await shot('01_resting_hand_with_guided_hint');
  const hint0 = await ev(() => ({ vis: getComputedStyle(document.getElementById('hint')).display, hl: document.getElementById('card_0').classList.contains('hl'), hintR: __proof.rect(document.getElementById('hint')), c0: __proof.rect(document.getElementById('card_0')), prot: __proof.protectedAreas() }));
  rec('DES-6/H3b', 'guided hint shown with first card highlighted, hint does not cover the card or any protected area', hint0.vis === 'block' && hint0.hl && !inter(hint0.hintR, hint0.c0) && !hint0.prot.some(p => inter(p, hint0.hintR)), { hint: hint0.hintR, card0: hint0.c0 });
  await reset();
  const rest = await ev(() => { const out = []; document.querySelectorAll('.card').forEach((c, i) => { const parts = ['.el', '.nm', '.gem', '.val', '.tg', '.cd', '.state', '.info b'].map(s => { const e = c.querySelector(s); return e ? { s, ...__proof.rect(e) } : null; }).filter(Boolean); out.push({ i, card: __proof.rect(c), parts, hasImg: !!c.querySelector('img'), text: c.innerText.replace(/\s+/g, ' '), tg: !!c.querySelector('.tg'), cd: !!c.querySelector('.cd') }); }); return out; });
  let overlapFail = []; rest.forEach(c => { for (let a = 0; a < c.parts.length; a++) for (let b = a + 1; b < c.parts.length; b++) if (inter(c.parts[a], c.parts[b])) overlapFail.push([c.i, c.parts[a].s, c.parts[b].s]); });
  rec('DES-4', 'resting card parts (element, name, cost, value, target glyph, cooldown, state, info glyph) never overlap', overlapFail.length === 0, overlapFail);
  const cardsDisjoint = rest.every((c, i) => rest.every((d, j) => i === j || !inter(c.card, d.card)));
  rec('DES-4', 'resting cards do not overlap each other (no overlap used in this layout)', cardsDisjoint, rest.map(c => c.card));
  rec('DES-6', 'resting cards carry no Beast art and no text target label', rest.every(c => !c.hasImg && !/Foe|Ally|All foes/.test(c.text.replace(/Foe, front first/, '')) ), rest.map(c => c.text));
  rec('DES-5/D-DES-039', 'target glyph only on non-default targets (Ground Stomp, Pollen Mend); cooldown badge only on the five-cooldown cards present here (Ground Stomp, Shock Coil)', rest.map(c => c.tg).join() === 'false,true,true,false' && rest.map(c => c.cd).join() === 'false,true,false,true', { tg: rest.map(c => c.tg), cd: rest.map(c => c.cd) });
  const names = JSON.parse(fs.readFileSync(path.resolve(__dirname, './card_names.json'), 'utf8'));
  const fit = await ev((names) => { const c = document.querySelector('.card .nm'); const t = document.createElement('span'); t.style.cssText = getComputedStyle(c).cssText + ';position:absolute;visibility:hidden;white-space:nowrap;width:auto;overflow:visible'; t.style.font = getComputedStyle(c).font; document.body.appendChild(t); const box = c.clientWidth; const out = names.map(n => { t.textContent = n; return { n, w: Math.round(t.getBoundingClientRect().width), box }; }); t.remove(); return out; }, names);
  rec('DES-6', 'all 25 real card names (longest 12 characters) fit the name box at 29 px bold', fit.every(f => f.w <= f.box), { box: fit[0].box, widest: fit.sort((a, b) => b.w - a.w).slice(0, 3) });
  const infoHit = await ev(() => [...document.querySelectorAll('.card')].map((c, i) => { const h = __proof.rect(c.querySelector('.info')); const o = {}; ['.el', '.nm', '.gem', '.val', '.tg', '.cd', '.state'].forEach(s => { const e = c.querySelector(s); if (e) { const r = __proof.rect(e); o[s] = !(r.x + r.w <= h.x || h.x + h.w <= r.x || r.y + r.h <= h.y || h.y + h.h <= r.y); } }); return { i, h, o }; }));
  const stolen = infoHit.flatMap(x => Object.entries(x.o).filter(([k, v]) => v && !['.tg', '.cd'].includes(k)).map(([k]) => [x.i, k]));
  rec('DES-4/48dp', 'the 117 x 117 info hit area covers none of element, name, cost, value or state text (it does overlap the passive target glyph / cooldown badge area on the right of row 2: recorded, open for DES/ENG)', stolen.length === 0 && infoHit.every(x => x.h.w >= 117 && x.h.h >= 117), { stolen, overlapsPassive: infoHit.map(x => [x.i, Object.keys(x.o).filter(k => x.o[k])]) });
  const clip = await ev(() => [...document.querySelectorAll('.card .state,.card .nm')].filter(e => e.scrollWidth > e.clientWidth).map(e => e.textContent));
  rec('DES-6', 'no resting-card text is clipped (name, state text)', clip.length === 0, clip);
  // ---- 48 dp tap areas ----
  let tap = await ev(() => __proof.interactive());
  const small = tap.filter(t => t.w < 117 - 0.5 || t.h < 117 - 0.5);
  rec('48dp', 'every interactive area at rest is at least 117 x 117 canvas px (48 dp nominal)', small.length === 0, { count: tap.length, small });
  // ---- DES-1/DES-2: long-press inspects; expanded size, anchor, protected info ----
  const protAll = [];
  for (let i = 0; i < 4; i++) {
    await reset(); await press(...cardC(i), 700); await pg.waitForTimeout(150);
    const r = await ev(() => { const x = document.getElementById('xcard'); return { vis: getComputedStyle(x).display, r: __proof.rect(x), prot: __proof.protectedAreas(), cards: [...document.querySelectorAll('.card')].map(c => __proof.rect(c)), sel: !!document.querySelector('.card.sel'), txt: x.innerText, img: !!x.querySelector('img') }; });
    const hits = r.prot.filter(p => inter(p, r.r)).map(p => p.id);
    rec('DES-1', `long-press on card ${i + 1} inspects (expanded view opens, nothing selected)`, r.vis === 'block' && !r.sel, null);
    rec('DES-2', `expanded view card ${i + 1} is 340 x 420, above the card row, covers no plate (HP bar, row label, status chip, default marker), action bar or AP`, Math.round(r.r.w) === 340 && Math.round(r.r.h) === 420 && r.r.y + r.r.h <= 872 && hits.length === 0, { rect: r.r, hits });
    const xparts = await ev(() => [...document.querySelectorAll('#xcard .nm,#xcard .el,#xcard .vl,#xcard .gem,#xcard .l')].map(e => ({ c: e.className, t: e.textContent.slice(0, 18), clip: e.scrollWidth > e.clientWidth + 1, ...__proof.rect(e) })));
    const xo = []; for (let a = 0; a < xparts.length; a++) for (let b = a + 1; b < xparts.length; b++) if (inter(xparts[a], xparts[b])) xo.push([xparts[a].t, xparts[b].t]);
    rec('DES-2', `expanded view card ${i + 1}: no text overlaps another element and nothing is clipped`, xo.length === 0 && !xparts.some(p => p.clip), { overlaps: xo, clipped: xparts.filter(p => p.clip).map(p => p.t) });
    rec('DES-5', `expanded view card ${i + 1} shows a text target line and Beast art`, /(Foe, front first|All foes|Ally)/.test(r.txt) && r.img, r.txt.replace(/\n+/g, ' | '));
    if (i === 0) await shot('03_inspect_horn_ram_long_press'); if (i === 3) await shot('04_inspect_shock_coil_rightmost');
    if (i === 1) { await ev(() => __proof.ov('prot')); await shot('10_protected_areas_with_expanded_ground_stomp'); await ev(() => __proof.ov()); }
    protAll.push({ card: i + 1, rect: r.r, hits });
    // tap outside dismisses
    await press(1300, 300, 60); const gone = await ev(() => getComputedStyle(document.getElementById('xcard')).display === 'none');
    rec('DES-2', `tap outside dismisses the expanded view (card ${i + 1})`, gone, null);
  }
  // info control is an equivalent route (no hidden-gesture dependence)
  await reset(); const infoR = await ev(() => __proof.rect(document.querySelector('#card_2 .info'))); await press(infoR.x + 80, infoR.y + 80, 60);
  const viaInfo = await ev(() => ({ vis: getComputedStyle(document.getElementById('xcard')).display, txt: document.getElementById('xcard').innerText, sel: !!document.querySelector('.card.sel') }));
  rec('DES-1', 'the on-screen info control opens the same inspection (Pollen Mend) without a long-press', viaInfo.vis === 'block' && /Pollen Mend/.test(viaInfo.txt) && !viaInfo.sel, null);
  await press(1300, 300, 60);
  // ---- DES-1/DES-3: tap selects; default-target card asks one confirmation; chip collapses; legal targets >= 48 dp ----
  await reset(); await press(...cardC(0), 80);
  let s1 = await ev(() => ({ chip: getComputedStyle(document.getElementById('chip')).display, chipR: __proof.rect(document.getElementById('chip')), mode: __proof.S.mode, exp: getComputedStyle(document.getElementById('xcard')).display, legal: [...document.querySelectorAll('.legal')].map(e => ({ id: e.id, ...__proof.rect(e) })), prot: __proof.protectedAreas(), txt: document.getElementById('chip').innerText }));
  rec('DES-1', 'tap on Horn Ram selects it and asks one confirmation (default target card)', s1.mode === 'confirm' && s1.chip === 'block' && /Tap to confirm/.test(s1.txt), s1.txt);
  rec('DES-3', 'selection collapses to a compact chip, no expanded card, chip covers no plate or action bar', s1.exp === 'none' && !s1.prot.some(p => inter(p, s1.chipR)), { chip: s1.chipR });
  rec('DES-3/48dp', 'legal target (front foe) highlighted with at least a 117 px tap area', s1.legal.length === 1 && s1.legal[0].w >= 117 && s1.legal[0].h >= 117, s1.legal);
  const chipClip = await ev(() => { const c = document.querySelector('#chip .tx'); const x = __proof.rect(document.querySelector('#chip .x b')), t = __proof.rect(c); return { clipped: c.scrollWidth > c.clientWidth, textRight: t.x + t.w, xLeft: x.x }; });
  rec('DES-3', 'chip text is not clipped and does not run under the cancel control', !chipClip.clipped && chipClip.textRight <= chipClip.xLeft, chipClip);
  rec('48dp', 'chip and its cancel control are at least 117 px', s1.chipR.w >= 117 && s1.chipR.h >= 117, null);
  await shot('05_selected_horn_ram_confirm_chip');
  await press(s1.chipR.x + 100, s1.chipR.y + 80, 60);
  const perf = await ev(() => ({ ap: __proof.S.ap, sel: !!__proof.S.sel, log: document.getElementById('log').textContent }));
  rec('DES-1', 'confirmation tap uses the card (display only: AP 2 to 0, no rules run)', perf.ap === 0 && !perf.sel, perf.log);
  // all-targets card
  await reset(); await ev(() => { __proof.S.ap = 4; __proof.cancel(); }); await press(...cardC(1), 80);
  const s2 = await ev(() => ({ legal: [...document.querySelectorAll('.legal')].map(e => e.id), mode: __proof.S.mode })); rec('DES-3', 'Ground Stomp (all foes) highlights all three foes', s2.legal.length === 3, s2.legal);
  // ally card: target choice
  await reset(); await press(...cardC(2), 80);
  const s3 = await ev(() => ({ mode: __proof.S.mode, legal: [...document.querySelectorAll('.legal')].map(e => ({ id: e.id, ...__proof.rect(e) })), chipR: __proof.rect(document.getElementById('chip')), prot: __proof.protectedAreas() }));
  rec('DES-1/DES-3', 'Pollen Mend starts target choice: three allies highlighted, each at least 117 px, chip covers no protected area', s3.mode === 'target' && s3.legal.length === 3 && s3.legal.every(l => l.w >= 117 && l.h >= 117) && !s3.prot.some(p => inter(p, s3.chipR)), s3.legal);
  await shot('06_target_choice_pollen_mend');
  const al = s3.legal.find(l => l.id === 'tap_a_mid'); await press(al.x + al.w / 2, al.y + al.h / 2, 60);
  rec('DES-1', 'tapping an ally completes the choice', await ev(() => !__proof.S.sel), null);
  // unavailable states
  await reset(); await press(...cardC(1), 80); const na = await ev(() => ({ sel: !!__proof.S.sel, st: document.querySelector('#card_1 .state').innerText, off: document.getElementById('card_1').classList.contains('off') }));
  rec('DES-6', 'not enough AP: card is dimmed, says "Need 3 AP" in text and cannot be selected', !na.sel && na.st === 'Need 3 AP' && na.off, na); await shot('07_not_enough_ap_ground_stomp');
  await ev(() => { __proof.S.ap = 4; __proof.S.cdLeft.card_shock_coil = 2; __proof.cancel(); }); await press(...cardC(3), 80);
  const cdn = await ev(() => ({ sel: !!__proof.S.sel, st: document.querySelector('#card_3 .state').innerText })); rec('DES-6', 'on cooldown: text "Cooldown: 2", cannot be selected', !cdn.sel && cdn.st === 'Cooldown: 2', cdn); await shot('08_cooldown_shock_coil');
  await reset();
  // tap-area overlay evidence at rest and in a selected state
  await ev(() => __proof.ov('tap')); await shot('09_tap_areas_overlay'); await ev(() => __proof.ov());
  // hint dismissal on first selection
  await ev(() => { __proof.S.ap = 2; __proof.S.hint = true; __proof.cancel(); showHint(); drawCards(); }); await pg.waitForTimeout(100); await press(...cardC(0), 80);
  rec('DES-6/H3b', 'guided hint and highlight disappear once the first card is selected (proof assumption, DES to confirm)', await ev(() => getComputedStyle(document.getElementById('hint')).display === 'none'), null);
  fs.writeFileSync(path.join(__dirname, 'proof_results.json'), JSON.stringify({ evidence_class: 'PROTOTYPE in headless Chromium, nominal viewport 1640x720 @1.5, canvas 2460x1080 game px; no device, no ENG build, no combat rules', run: new Date().toISOString().slice(0, 10), summary: { total: results.length, pass: results.filter(r => r.pass).length, fail: results.filter(r => !r.pass).length }, results }, null, 1));
  console.log('\nSUMMARY', results.filter(r => r.pass).length + '/' + results.length + ' passed');
  await br.close();
})().catch(e => { console.error(e); process.exit(1); });
