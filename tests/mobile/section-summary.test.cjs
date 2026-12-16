// Regression fixture for the overview's data model (section-summary.js). Anonymous people, made-up numbers.
// Run: node --test tests/mobile/
const test = require('node:test');
const assert = require('node:assert');
const SS = require('../../section-summary.js');

// 9 A has 12 enrolled. Physics topic X: 6 intervention, 4 other assessed, 1 insufficient, 1 without any answer.
// Math has a topic with the SAME title X: 12 assessed, nobody needs help. The two must never merge.
function fixture() {
  const sections = [
    {id: 1, klass: '9', label: 'Class 9 · Science · A'},
    {id: 2, klass: '9', label: 'Class 9 · Science · B'},
    {id: 3, klass: '10', label: 'Class 10 · Science · A'},
    {id: 4, klass: '10', label: 'Class 10 · Science · B'},   // completely unassessed
    {id: 5, klass: '10', label: 'Class 10 · Science · C'},   // 55 learners, ties
  ];
  const rows = [], cells = {};
  const put = (uid, t, status, mastery, evidence) => { cells[[uid, t.subject, t.chapter, t.topic].join('|')] = {status, mastery, evidence, confidence: 'medium'}; };
  const phyX = {subject: 'physics', chapter: 'বল', topic: 'X'};
  const mathX = {subject: 'math', chapter: 'সরল সমীকরণ', topic: 'X'};
  const chem = {subject: 'chemistry', chapter: 'মোলের ধারণা', topic: 'গ্যাসের মোলার আয়তন'};
  const tri = {subject: 'math', chapter: 'ত্রিকোণমিতি', topic: 'ত্রিকোণমিতিক অনুপাত'};
  let uid = 100;
  for (let i = 1; i <= 12; i++) {
    const id = ++uid;
    rows.push({user_id: id, name: 'শিক্ষার্থী ক' + i, roll: String(i), section_id: 1});
    if (i <= 6) put(id, phyX, 'intervention', 30, 4);
    else if (i <= 8) put(id, phyX, 'practice', 60, 4);
    else if (i <= 10) put(id, phyX, 'strong', 90, 4);
    else if (i === 11) put(id, phyX, 'insufficient', null, 2);
    // i === 12: no physics answer at all
    put(id, mathX, 'strong', 85, 5);
  }
  for (let i = 1; i <= 8; i++) {   // 9 B: physics only, 3 need help
    const id = ++uid;
    rows.push({user_id: id, name: 'শিক্ষার্থী খ' + i, roll: String(i), section_id: 2});
    put(id, phyX, i <= 3 ? 'intervention' : 'strong', i <= 3 ? 20 : 80, 3);
  }
  for (let i = 1; i <= 6; i++) {   // 10 A: chemistry 4 need help
    const id = ++uid;
    rows.push({user_id: id, name: 'শিক্ষার্থী গ' + i, roll: String(i), section_id: 3});
    put(id, chem, i <= 4 ? 'intervention' : 'practice', i <= 4 ? 25 : 55, 3);
  }
  for (let i = 1; i <= 5; i++) rows.push({user_id: ++uid, name: 'শিক্ষার্থী ঘ' + i, roll: String(i), section_id: 4});
  for (let i = 1; i <= 55; i++) {  // 10 C: equal counts on four topics (ties), 50+ roster
    const id = ++uid;
    rows.push({user_id: id, name: 'শিক্ষার্থী ঙ' + i + ' দীর্ঘ নামের পরীক্ষা শিক্ষার্থীর পুনর্মূল্যায়ন', roll: String(i), section_id: 5});
    for (const t of [phyX, mathX, chem, tri]) put(id, t, i <= 9 ? 'intervention' : 'strong', i <= 9 ? 40 : 80, 3);
  }
  const topics = [phyX, mathX, chem, tri].map(t => ({...t, board: null, priority_score: 0}));
  return {acad: {heatmap: {rows, topics, cells}}, sections, phyX, mathX};
}

test('9 A physics X: counts, denominator and missing evidence', () => {
  const {acad, sections} = fixture();
  const m = SS.build(acad, sections, {klass: '9', section: '1'});
  assert.strictEqual(m.groups.length, 1);
  const g = m.groups[0];
  assert.strictEqual(g.enrolled, 12);
  const x = g.topics.find(t => t.subject === 'physics' && t.topic === 'X');
  assert.deepStrictEqual([x.stats.need, x.stats.assessed, x.stats.insufficient, x.stats.none, x.stats.missing], [6, 10, 1, 1, 2]);
  assert.strictEqual(SS.countLine(x.stats), '৬ জনের সহায়তা দরকার · ১০ জন মূল্যায়িত · ২ জনের তথ্য বাকি');
});

test('same topic title in another subject stays separate', () => {
  const {acad, sections} = fixture();
  const g = SS.build(acad, sections, {section: '1'}).groups[0];
  const xs = g.topics.filter(t => t.topic === 'X');
  assert.strictEqual(xs.length, 2);
  const math = xs.find(t => t.subject === 'math');
  assert.deepStrictEqual([math.stats.need, math.stats.assessed, math.stats.missing], [0, 12, 0]);
  assert.strictEqual(SS.countLine(math.stats), 'কারও সহায়তা দরকার নেই · ১২ জন মূল্যায়িত');
  assert.notStrictEqual(math.id, xs.find(t => t.subject === 'physics').id);
});

test('every enrolled learner appears exactly once in the topic details', () => {
  const {acad, sections, phyX} = fixture();
  const g = SS.build(acad, sections, {section: '1'}).groups[0];
  const t = g.topics.find(x => x.subject === 'physics');
  const b = SS.learners(acad, g, t);
  const ids = Object.values(b).flat().map(r => r.user_id);
  assert.strictEqual(ids.length, 12);
  assert.strictEqual(new Set(ids).size, 12);
  assert.deepStrictEqual([b.intervention.length, b.practice.length, b.strong.length, b.insufficient.length, b.none.length], [6, 2, 2, 1, 1]);
  assert.ok(phyX);
});

test('class filter: switching to class 10 never keeps 9 A; no section is auto-picked', () => {
  const {acad, sections} = fixture();
  const all10 = SS.build(acad, sections, {klass: '10'});
  assert.deepStrictEqual(all10.groups.map(g => g.section.id), [3, 4, 5]);
  const stale = SS.build(acad, sections, {klass: '10', section: '1'});   // 9 A with class 10 selects nothing
  assert.strictEqual(stale.groups.length, 0);
  const everyone = SS.build(acad, sections, {});
  assert.strictEqual(everyone.groups.length, 5);
});

test('completely unassessed section is never shown as ok', () => {
  const {acad, sections} = fixture();
  const g = SS.build(acad, sections, {section: '4'}).groups[0];
  assert.strictEqual(g.enrolled, 5);
  assert.strictEqual(g.assessedAny, 0);
  assert.strictEqual(g.missing, 5);
  assert.strictEqual(g.topics.length, 0);
  assert.strictEqual(g.lead.length, 0);
});

test('ties stay equal and are all reachable; 50+ roster', () => {
  const {acad, sections} = fixture();
  const g = SS.build(acad, sections, {section: '5'}).groups[0];
  assert.strictEqual(g.enrolled, 55);
  assert.strictEqual(g.topics.length, 4);
  assert.ok(g.topics.every(t => t.stats.need === 9 && t.stats.assessed === 55));
  assert.strictEqual(g.lead.length, 3);
  assert.strictEqual(g.tiedBeyond, 1);   // the fourth tied topic is announced, and listed under "সব টপিক"
  const b = SS.learners(acad, g, g.topics[3]);
  assert.strictEqual(Object.values(b).flat().length, 55);
});

test('headline across sections separates count from the assessed denominator', () => {
  const {acad, sections} = fixture();
  const m = SS.build(acad, sections, {klass: '9'});
  assert.strictEqual(m.best.length, 1);
  assert.strictEqual(m.best[0].subject, 'physics');
  assert.deepStrictEqual([m.best[0].need, m.best[0].assessed], [9, 18]);
});

test('a tone is never "strong" without assessed learners', () => {
  const s = SS.topicStats({cells: {}}, [{user_id: 1}, {user_id: 2}], {subject: 'physics', chapter: 'c', topic: 't'});
  assert.strictEqual(s.tone, 'insufficient');
});
