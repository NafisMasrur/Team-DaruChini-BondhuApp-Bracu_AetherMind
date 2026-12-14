// "মান বদলে দেখো": values typed into a worked solution are checked (units, ranges, empty) and the solution is
// worked out again by the same solver in app.js, with steps, diagram and code check all showing the new numbers.
//   node verify-live-values.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
global.window = {};
require('./live-values.js');
const BL = window.BondhuLive;

// app.js is one browser script; its solver part (everything before the practice generator) uses no DOM.
const src = fs.readFileSync(__dirname + '/app.js', 'utf8');
const solverSrc = src.slice(src.indexOf("'use strict';") + 13, src.indexOf('  function generatePracticeVariant('));
const { analyzeProblem } = new Function(solverSrc + '\nreturn { analyzeProblem };')();

// ---- typed values ----
const base = BL.FIELDS.trig[0], angle = BL.FIELDS.trig[1];
assert.deepEqual(BL.parse('২৫', base, true), { ok: true, value: 25 });
assert.deepEqual(BL.parse(' 25 m ', base, true), { ok: true, value: 25 });
assert.deepEqual(BL.parse('25 মিটার', base, true), { ok: true, value: 25 });
assert.deepEqual(BL.parse('45°', angle, true), { ok: true, value: 45 });
assert.equal(BL.parse('25 cm', base, true).err, 'm এককে লেখো');
assert.equal(BL.parse('', base, true).err, 'একটা মান লেখো');
assert.equal(BL.parse('abc', base, false).err, 'Numbers only');
assert.equal(BL.parse('0', base, true).err, '০ m-এর চেয়ে বড় হতে হবে');
assert.equal(BL.parse('90', angle, true).err, '৯০°-এর কম হতে হবে');
assert.equal(BL.parse('-5', angle, false).err, 'Must be more than 0°');
assert.equal(BL.parse('1,50,000', BL.FIELDS.accounting[0], true).value, 150000);
assert.equal(BL.parse('3.5', BL.FIELDS.ict[0], false).err, 'Whole numbers only');
assert.equal(BL.parse('300', BL.FIELDS.ict[0], false).err, 'Must be at most 255');
assert.equal(BL.parse('−2', BL.FIELDS.motion[1], false).value, -2);

// rules between values: the solver never clamps a value silently
const force = analyzeProblem('', 'force');
let r = BL.validate('force', force.params, { m: '4', F: '10', f: '12' }, true);
assert.equal(r.ok, false);
assert.equal(r.errs.f, 'ঘর্ষণ বল প্রযুক্ত বলের চেয়ে বেশি হতে পারে না');
const acc = analyzeProblem('Assets 150000 and Liabilities 60000 find Owner Equity', 'accounting');
assert.equal(BL.validate('accounting', acc.params, { A: '100', L: '200' }, false).errs.L, 'Liabilities cannot be more than assets');
r = BL.validate('trig', { base: 25, angle: 45 }, { angle: '' }, true);
assert.deepEqual(r, { ok: false, values: null, errs: { angle: 'একটা মান লেখো' } });

// ---- the screenshot's question, then the student's new values ----
const tower = analyzeProblem('একটি টাওয়ারের ছায়া ২৫ মিটার এবং উন্নতি কোণ ৪৫° হলে উচ্চতা কত?');
assert.equal(tower.kind, 'trig');
assert.equal(tower.answer, 25);
r = BL.validate('trig', tower.params, { base: '৩০', angle: '60' }, true);
assert.ok(r.ok);
const t2 = analyzeProblem('', 'trig', r.values);
assert.equal(t2.answer, 51.96);
assert.equal(t2.params.base, 30);
assert.equal(t2.params.angle, 60);
assert.ok(t2.solveSteps.bn.join(' ').includes('tan 60° = h / 30'));
assert.ok(t2.solveSteps.bn.join(' ').includes('51.96'));
assert.ok(t2.mathCode.includes('base=30m, θ=60°') && t2.mathCode.includes('51.96 m'));
assert.ok(t2.formulaMeta.bn.includes('60°') && t2.formulaMeta.bn.includes('30'));
// the diagram is redrawn to the new angle and labels
assert.ok(t2.solvedDiagram.includes('data-angle="60"') && t2.solvedDiagram.includes('Base / ছায়া = 30 m') && t2.solvedDiagram.includes('h = 51.96 m'));
assert.ok(t2.solvedDiagram.includes('>60°<'));
const hyp = (svg) => svg.match(/<line x1="([\d.]+)" y1="100" x2="244" y2="([\d.]+)"/).slice(1).map(Number);
const [x45, top45] = hyp(tower.solvedDiagram), [x60, top60] = hyp(t2.solvedDiagram);
assert.ok(Math.abs((100 - top45) / (244 - x45) - 1) < 0.02, 'a 45° slope rises as much as it runs');
assert.ok(Math.abs((100 - top60) / (244 - x60) - Math.sqrt(3)) < 0.03, 'a 60° slope rises √3 times its run');

// the same answer as the solver gives for a question typed with those numbers
const same = (kind, text, given) => {
  const a = analyzeProblem(text, kind), b = analyzeProblem('', kind, given);
  assert.equal(b.answer, a.answer, kind);
  assert.equal(b.mathCode, a.mathCode, kind);
  assert.equal(b.solvedDiagram, a.solvedDiagram, kind);
};
same('trig', 'tower shadow 40 m angle 30°', { base: 40, angle: 30 });
same('force', 'mass 5 kg force 30 N friction 5 N', { m: 5, F: 30, f: 5 });
same('ohm', '24 V across 6 ohm resistor current', { V: 24, R: 6 });
same('optics', 'concave mirror radius of curvature 30', { R: 30 });
same('algebra', 'a + 1/a = 5 algebra', { k: 5 });
same('ict', 'binary of 13', { nDec: 13 });
same('accounting', 'Sales 90000 cost 30000 gross profit', { A: 90000, L: 30000, isProfit: true });
assert.equal(analyzeProblem('', 'force', { m: 5, F: 30, f: 5 }).answer, 5);
assert.equal(analyzeProblem('', 'ohm', { V: 24, R: 6 }).answer, 4);
assert.ok(analyzeProblem('', 'ohm', { V: 24, R: 6 }).solvedDiagram.includes('I = 4 A'));
const mo = analyzeProblem('', 'motion', { u: 2, a: 3, tm: 4 });
assert.equal(mo.answer, 14);
assert.ok(mo.solvedDiagram.includes('v = 14 m/s') && mo.solvedDiagram.includes('t = 4 s'));
// force arrows follow the forces
const arrow = (svg) => Number(svg.match(/<line x1="210" y1="58" x2="([\d.]+)"/)[1]) - 210;
assert.ok(arrow(analyzeProblem('', 'force', { m: 4, F: 40, f: 4 }).solvedDiagram) > arrow(analyzeProblem('', 'force', { m: 4, F: 40, f: 30 }).solvedDiagram) - 1);

// ---- local-engine answers: values sit in the question text ----
const text = 'একটি টাওয়ারের ছায়া ২৫ মিটার এবং উন্নতি কোণ 45° হলে উচ্চতা কত?';
const given = [
  { value: '২৫', unit: 'মিটার', start: 21, end: 23, min: 0, max: 1e9 },
  { value: '45', unit: '°', start: 45, end: 47, min: 0, max: 90 }
];
assert.equal(text.slice(21, 23), '২৫');
assert.equal(text.slice(45, 47), '45');
r = BL.validateGiven(given, { 0: '30', 1: '60' }, true);
assert.ok(r.ok);
assert.equal(BL.applyEdits(text, given, r.values), 'একটি টাওয়ারের ছায়া ৩০ মিটার এবং উন্নতি কোণ 60° হলে উচ্চতা কত?');
assert.equal(BL.applyEdits(text, given, { 0: 25, 1: 45 }), text);
assert.equal(BL.validateGiven(given, { 1: '90' }, true).errs[1], '৯০°-এর কম হতে হবে');
assert.equal(BL.validateGiven(given, { 0: '30 kg' }, false).errs[0], 'Use মিটার');
assert.equal(BL.validateGiven(given, { 0: '0' }, false).errs[0], 'Must be more than 0 মিটার');
assert.ok(BL.validateGiven([{ value: '3', unit: '', start: 0, end: 1, min: null, max: null }], { 0: '-7' }, false).ok);

console.log('PASS typed values, ranges and units, live recompute for 8 solver kinds, redrawn diagrams, engine text edits');
