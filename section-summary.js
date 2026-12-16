/* One data model for the institution overview: the same numbers feed the phone list and the desktop table.
   Input is the /campus/{id}/academic response (heatmap rows, topics and cells, statuses decided by the server).
   Nothing here re-decides evidence: a cell's status comes from backend/app/weakness.py.
   A topic is identified by subject + chapter + topic (never by its title alone); a learner by user_id. */
(function (root) {
  'use strict';
  const key = t => [t.subject, t.chapter, t.topic].join('|');
  const cellOf = (H, uid, t) => H.cells[[uid, t.subject, t.chapter, t.topic].join('|')];

  // per section and topic: who needs help, who is assessed, who has too little or no evidence
  function topicStats(H, roster, t) {
    const s = {need: 0, practice: 0, ok: 0, assessed: 0, insufficient: 0, none: 0, enrolled: roster.length, needIds: []};
    for (const r of roster) {
      const c = cellOf(H, r.user_id, t);
      if (!c) { s.none++; continue; }
      if (c.status === 'insufficient' || c.mastery == null) { s.insufficient++; continue; }
      s.assessed++;
      if (c.status === 'intervention') { s.need++; s.needIds.push(r.user_id); }
      else if (c.status === 'practice') s.practice++;
      else s.ok++;
    }
    s.missing = s.insufficient + s.none;
    // tone for the table cell and the list: never "ok" without assessed learners
    s.tone = !s.assessed ? 'insufficient' : s.need * 2 >= s.assessed && s.need ? 'intervention' : s.need || s.practice ? 'practice' : 'strong';
    return s;
  }

  // sort: more learners needing help first; equal counts keep the server's stable topic order (ties stay equal)
  const byNeed = (a, b) => b.stats.need - a.stats.need || b.stats.assessed - a.stats.assessed;

  function build(acad, sections, filter = {}) {
    const H = acad.heatmap;
    const groups = sections.filter(s => (!filter.klass || s.klass === filter.klass) && (!filter.section || String(s.id) === String(filter.section)));
    const roster = new Map(groups.map(s => [s.id, []]));
    for (const r of H.rows) roster.get(r.section_id)?.push(r);
    const out = groups.map(s => {
      const rows = roster.get(s.id);
      const topics = H.topics.map(t => ({...t, id: key(t), stats: topicStats(H, rows, t)}))
        .filter(t => t.stats.assessed || t.stats.insufficient)   // topics this section has any answers in
        .sort(byNeed);
      // section coverage: learners with enough evidence in at least one topic
      let assessedAny = 0;
      for (const r of rows) if (H.topics.some(t => { const c = cellOf(H, r.user_id, t); return c && c.status !== 'insufficient' && c.mastery != null; })) assessedAny++;
      const needing = topics.filter(t => t.stats.need);
      const lead = needing.slice(0, 3);
      const cut = lead.length ? lead[lead.length - 1].stats.need : 0;
      const tiedBeyond = needing.slice(3).filter(t => t.stats.need === cut).length;
      return {section: s, rows, enrolled: rows.length, assessedAny, missing: rows.length - assessedAny, topics, lead, tiedBeyond};
    });
    // across the filtered sections: the topic(s) with the most learners needing help (equal counts stay together)
    const total = new Map();
    for (const g of out) for (const t of g.topics) {
      const x = total.get(t.id) || {...t, stats: undefined, need: 0, assessed: 0};
      x.need += t.stats.need; x.assessed += t.stats.assessed;
      total.set(t.id, x);
    }
    const ranked = [...total.values()].sort((a, b) => b.need - a.need);
    const best = ranked.filter(t => t.need && t.need === ranked[0].need);
    return {groups: out, best, anyAssessed: ranked.some(t => t.assessed)};
  }

  // every learner of a section for one topic, grouped by what the server decided (all enrolled appear exactly once)
  function learners(acad, group, topic) {
    const H = acad.heatmap;
    const buckets = {intervention: [], practice: [], strong: [], insufficient: [], none: []};
    for (const r of group.rows) {
      const c = cellOf(H, r.user_id, topic);
      const b = !c ? 'none' : (c.status === 'insufficient' || c.mastery == null) ? 'insufficient' : c.status;
      (buckets[b] || buckets.insufficient).push({...r, cell: c || null});
    }
    buckets.intervention.sort((a, b) => a.cell.mastery - b.cell.mastery || b.cell.evidence - a.cell.evidence);
    return buckets;
  }

  const BN = '০১২৩৪৫৬৭৮৯';
  const bn = v => String(v ?? '').replace(/\d/g, d => BN[d]);
  // "৬ জনের সহায়তা দরকার · ১০ জন মূল্যায়িত · ২ জনের তথ্য বাকি": count first, then the denominator, then what is missing
  function countLine(s) {
    const parts = [s.need ? `${bn(s.need)} জনের সহায়তা দরকার` : 'কারও সহায়তা দরকার নেই', `${bn(s.assessed)} জন মূল্যায়িত`];
    if (s.missing) parts.push(`${bn(s.missing)} জনের তথ্য বাকি`);
    return parts.join(' · ');
  }

  const api = {build, learners, topicStats, countLine, key};
  if (typeof module === 'object' && module.exports) module.exports = api; else root.SectionSummary = api;
})(typeof window !== 'undefined' ? window : globalThis);
