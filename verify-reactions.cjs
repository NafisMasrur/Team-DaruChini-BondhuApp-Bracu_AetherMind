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
