const assert=require('node:assert/strict');
global.window={};require('./reaction-lab.js');
const {parse,match,presets,properties}=window.ReactionLab;
for(const [eq] of presets){
 const m=parse(eq);
 assert.equal(m.size,m.R.reduce((sum,x)=>sum+x.n*x.atoms.length,0));
 if(m.changes)assert.equal(m.changes.reduce((sum,c)=>sum+c.count*(c.y-c.x),0),0);
 assert(match(eq),eq);
}
assert.deepEqual(parse('Zn + Cu^2+ -> Zn^2+ + Cu').changes.map(c=>c.y-c.x),[2,-2]);
assert.equal(parse('H2 + O2 -> H2O(l)').delta,-571.66);
assert.equal(parse('H2 + O2 -> H2O(g)').delta,-483.652);
assert.equal(parse('C3H8 + O2 -> CO2 + H2O').L[1].n,5);
assert.equal(parse('Ca(OH)2 + HCl -> CaCl2 + H2O').R[1].n,2);
assert.equal(parse('Fe^2+ + Ce^4+ -> Fe^3+ + Ce^3+').changes.length,2);
assert(match('What is ΔH for CH₄ + 2O₂ → CO₂ + 2H₂O?'));
assert(match('Fe2O3 + 3CO → 2Fe + 3CO2 বিক্রিয়াটি বুঝাও'));
assert(properties('What is the boiling point of water?',false).includes('100 °C'));
assert(properties('পানির গলনাঙ্ক কত?',true).includes('0 °C'));
assert.equal(match('Solve x + 2 = 7'),null);
for(const text of ['H2 -> O2','Zn -> Zn^2+','Xx + O2 -> XxO','H2 + O2 ->','H2 + <script> -> H2'])assert.throws(()=>parse(text));
console.log('PASS',presets.length,'presets, custom equations, charge, enthalpy and chat recognition');

const passage='HBr(g) + H₂O(l) ——» HBr (aq) HI(g) + H₂O(l) ৭৯ HI(aq) ক্যালসিয়াম কার্বনেটের মধ্যে হাইড্রোক্লোরিক এসিড যোগ করলেও কার্বন ডাই-অক্সাইড গ্যাস উৎপন্ন হয়।';
assert.equal(parse(match(passage)).eq,'CaCO₃(s) + 2HCl(aq) → CaCl₂(aq) + H₂O(l) + CO₂(g)');
assert.equal(parse(match('HI + H2O')).R[1].charge,-1);

// Reactants only: products from checked rules, any letter case, honest "no reaction" with nearby suggestions.
const {predict,fixCase}=window.ReactionLab;
for(const [typed,fixed] of [['h2so4','H2SO4'],['cuso4','CuSO4'],['co2','CO2'],['Co2','CO2'],['NACL','NaCl'],['ca(oh)2','Ca(OH)2'],['(nh4)2so4','(NH4)2SO4'],['CuSO4','CuSO4'],['Zn','Zn'],['pbi2','PbI2']])assert.equal(fixCase(typed),fixed,typed);
const eqOf=t=>{const r=predict(t);assert(r&&r.ok,t);return {...r,eq:parse(r.eq).eq}};
const cases={
 'zn + h2so4':['Zn(s) + H₂SO₄(aq) → ZnSO₄(aq) + H₂(g)','metalAcid',9],
 'naoh + hcl':['NaOH(aq) + HCl(aq) → NaCl(aq) + H₂O(l)','neutral',9],
 'caco3 + hcl':['CaCO₃(s) + 2HCl(aq) → CaCl₂(aq) + H₂O(l) + CO₂(g)','carbonate',9],
 'zn + cuso4':['Zn(s) + CuSO₄(aq) → ZnSO₄(aq) + Cu(s)','displace',7],
 'agno3 + nacl':['AgNO₃(aq) + NaCl(aq) → AgCl(s) + NaNO₃(aq)','ppt',7],
 'bacl2 + h2so4':['BaCl₂(aq) + H₂SO₄(aq) → BaSO₄(s) + 2HCl(aq)','ppt',7],
 'ch4 + o2':['CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(l)','combust',11],
 'mg + o2':['2Mg(s) + O₂(g) → 2MgO(s)','synth',7],
 'caco3':['CaCO₃(s) → CaO(s) + CO₂(g)','decomp',7],
 'cuo + h2':['CuO(s) + H₂(g) → Cu(s) + H₂O(g)','reduce',10],
 'cl2 + kbr':['Cl₂(g) + 2KBr(aq) → 2KCl(aq) + Br₂(aq)','displace',7],
 'co2 + ca(oh)2':['CO₂(g) + Ca(OH)₂(aq) → CaCO₃(s) + H₂O(l)','neutral',9],
 'na + h2o':['2Na(s) + 2H₂O(l) → 2NaOH(aq) + H₂(g)','water',7],
 'n2 + h2':['N₂(g) + 3H₂(g) ⇌ 2NH₃(g)','synth',7],
 'h2so4 + zn ->':['H₂SO₄(aq) + Zn(s) → ZnSO₄(aq) + H₂(g)','metalAcid',9]
};
for(const [t,[eq,type,ch]] of Object.entries(cases)){const r=eqOf(t);assert.equal(r.eq,eq,t);assert.equal(r.type,type,t);assert.equal(r.ch,ch,t);assert(r.reason[0]&&r.observe[0],t)}
// the screenshot: both already hold sulfate, so no reaction, and ways to make ZnSO4 come first
const same=predict('h2so4+znso4');
assert(same.none&&/সালফেট/.test(same.reason[0])&&same.making.f==='ZnSO4');
assert.equal(same.suggestions[0].eq,'Zn(s) + H₂SO₄(aq) → ZnSO₄(aq) + H₂(g)');
for(const t of ['cu + hcl','cu + znso4','nacl + kno3','hcl + h2so4','ag + o2'])assert(predict(t).none&&predict(t).suggestions.length,t);
for(const t of ['hno3 + cu','zn + naoh','xyz + abc','zn + h2so4 + o2'])assert(!predict(t).ok&&!predict(t).none&&predict(t).suggestions.length,t);
assert.equal(predict('Zn + CuSO4 -> ZnSO4 + Cu'),null);
// redox: who is oxidised and reduced, from oxidation numbers
const zn=parse(predict('zn + cuso4').eq).changes;
assert.deepEqual(zn.map(c=>[c.e,c.x,c.y]),[['Zn',0,2],['Cu',2,0]]);
assert.deepEqual(parse(predict('agno3 + nacl').eq).changes,[]);
assert.equal(parse('Fe2(SO4)3 + Zn -> ZnSO4 + FeSO4',true).changes.length,2);
console.log('PASS reactant-only prediction, no-reaction suggestions, letter case and redox');
