// Checks the reaction-types lab: every example balances with the shared engine and really has the types it is
// listed with (worked out by classify() from the balanced equation), and a few typed equations get the right types.
const assert=require('node:assert/strict');
global.window={};require('./reaction-lab.js');require('./reaction-types.js');
const {parse}=window.ReactionLab,{TYPES,GROUPS,classify,molar}=window.ReactionTypes;
let n=0;
for(const g of GROUPS)for(const id of g.types)assert(TYPES[id],id);
for(const [id,ty] of Object.entries(TYPES)){
 assert(ty.name[0]&&ty.name[1]&&ty.def[0]&&ty.def[1]&&ty.sign[0]&&ty.sign[1],id);
 if(ty.extra!=='poly')assert(ty.ex.length>=1,id);
 for(const [eq,bn,en,want,extra] of ty.ex){
  const m=parse(eq,true);n++;
  const tags=classify(m,extra||{});
  for(const t of want)assert(tags.has(t),`${id}: ${m.eq} should be ${t}, got ${[...tags]}`);
  if(ty.tag)assert(tags.has(ty.tag),`${id}: ${m.eq} lacks ${ty.tag}`);
  assert(bn&&en,eq);
  for(const t of m.all)if(!t.charge)assert(Number.isFinite(molar(t.atoms)),'molar mass '+t.f);
  if(m.changes)assert.equal(m.changes.reduce((s,c)=>s+c.count*(c.y-c.x),0),0,'electrons balance '+m.eq);
 }
}
const tagsOf=eq=>[...classify(parse(eq,true))].sort().join(',');
assert.equal(tagsOf('Mg + HCl -> MgCl2 + H2'),'displ,irrev,redox');
assert.equal(tagsOf('KOH(aq) + HNO3(aq) -> KNO3(aq) + H2O(l)'),'irrev,neutral,nonredox');
assert.equal(tagsOf('Pb(NO3)2(aq) + KI(aq) -> PbI2(s) + KNO3(aq)'),'irrev,nonredox,ppt');
assert.equal(tagsOf('C3H8 + O2 -> CO2 + H2O'),'combust,irrev,redox');
assert.equal(tagsOf('2SO2 + O2 ⇌ 2SO3'),'comb,redox,rev');
assert.equal(tagsOf('N2 + O2 -> NO'),'comb,irrev,redox');
assert.equal(parse('C2H5OH + CH3COOH ⇌ CH3COOC2H5 + H2O').changes,null);
assert(tagsOf('CuSO4·5H2O(s) -> CuSO4(s) + H2O(g)').includes('decomp'));
// book values
assert.equal(parse('N2(g) + H2(g) ⇌ NH3(g)',true).eq,'N₂(g) + 3H₂(g) ⇌ 2NH₃(g)');
assert.equal(parse('CuSO4(s) + H2O(l) -> CuSO4·5H2O(s)',true).eq,'CuSO₄(s) + 5H₂O(l) → CuSO₄·5H₂O(s)');
assert.equal(molar(parse('CuSO4·5H2O -> CuSO4·5H2O').L[0].atoms),249.5);
assert.equal(molar(parse('CaCO3 -> CaCO3').L[0].atoms),100);
console.log('PASS',Object.keys(TYPES).length,'reaction types,',n,'examples balanced and classified');
