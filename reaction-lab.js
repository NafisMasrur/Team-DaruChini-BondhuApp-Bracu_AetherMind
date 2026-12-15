// Local equation visualizer. Atom inventory and formal oxidation states, not kinetics.
(function(){
'use strict';
const presets=[
 ['Zn + CuSO4(aq) -> ZnSO4(aq) + Cu','জারণ ও বিজারণ','Zinc displacement'],
 ['Zn + Cu^2+(aq) -> Zn^2+(aq) + Cu','আয়নের ইলেকট্রন বিনিময়','Ionic redox'],
 ['H2 + O2 -> H2O(l)','পানি','Water'],
 ['H2 + O2 -> H2O(g)','জলীয় বাষ্প','Water vapour'],
 ['N2 + H2 ⇌ NH3','অ্যামোনিয়া','Ammonia'],
 ['C + O2 -> CO2','কার্বন ডাইঅক্সাইড','Carbon dioxide'],
 ['CH4 + O2 -> CO2 + H2O(l)','মিথেন দহন','Methane combustion'],
 ['H2O(l) -> H2 + O2','পানির তড়িৎ বিশ্লেষণ','Water electrolysis'],
 ['Fe2O3 + CO -> Fe + CO2','আয়রন অক্সাইডের বিজারণ','Iron oxide reduction'],
 ['Mg + O2 -> MgO','ম্যাগনেসিয়ামের জারণ','Magnesium oxidation'],
 ['HCl(aq) + NaOH(aq) -> NaCl(aq) + H2O(l)','প্রশমন','Neutralisation'],
 ['AgNO3(aq) + NaCl(aq) -> AgCl(s) + NaNO3(aq)','অধঃক্ষেপণ','Precipitation'],
 ['CaCO3(s) -> CaO(s) + CO2','তাপীয় বিয়োজন','Thermal decomposition'],
 ['H2O2(l) -> H2O(l) + O2','স্বজারণ-বিজারণ','Disproportionation'],
 ['NaHCO3 + CH3COOH(aq) -> CH3COONa(aq) + CO2 + H2O','অ্যাসিড ও বাইকার্বনেট','Acid and bicarbonate'],
 ['CaCO3(s) + HCl(aq) -> CaCl2(aq) + H2O(l) + CO2(g)','কার্বনেট ও হাইড্রোক্লোরিক এসিড','Carbonate and hydrochloric acid'],
 ['HBr(g) + H2O(l) -> H3O^+(aq) + Br^-(aq)','পানিতে HBr এর আয়নন','HBr ionisation in water'],
 ['HI(g) + H2O(l) -> H3O^+(aq) + I^-(aq)','পানিতে HI এর আয়নন','HI ionisation in water']
];
// Formula, default phase, normal melting/boiling °C, formation enthalpies kJ/mol, CAS.
const data={
 H2:['g',-259.2,-252.9,{g:0},'1333740'],O2:['g',-218.8,-183,{g:0},'7782447'],
 H2O:['l',0,100,{l:-285.83,g:-241.826},'7732185'],N2:['g',-210,-195.8,{g:0},'7727379'],
 NH3:['g',-77.7,-33.3,{g:-45.94},'7664417'],CH4:['g',-182.5,-161.5,{g:-74.87},'74828'],
 CO2:['g',null,null,{g:-393.51},'124389'],CO:['g',-205,-191.5,{g:-110.53},'630080'],
 C:['s',null,null,{s:0},'7440440'],Mg:['s',650,1091,{s:0},'7439954'],MgO:['s',2852,null,{s:-601.6},'1309484'],
 Fe:['s',1538,2861,{s:0},'7439896'],Fe2O3:['s',null,null,{s:-824.2},'1309371'],
 Cu:['s',1084.6,2562,{s:0},'7440508'],Zn:['s',419.5,907,{s:0},'7440666'],
 CaCO3:['s',null,null,{s:-1206.9},'471341'],CaO:['s',2572,null,{s:-635.1},'1305788'],
 H2O2:['l',-0.43,null,{l:-187.78},'7722841'],NaCl:['s',801,1465,{},'7647145'],
 CuSO4:['s',null,null,{},'7758987'],ZnSO4:['s',null,null,{},'7733020']
};
const ox={
 H2O:{H:1,O:-2},H2O2:{H:1,O:-1},NH3:{N:-3,H:1},CH4:{C:-4,H:1},CO2:{C:4,O:-2},CO:{C:2,O:-2},
 CuSO4:{Cu:2,S:6,O:-2},ZnSO4:{Zn:2,S:6,O:-2},FeSO4:{Fe:2,S:6,O:-2},Fe2O3:{Fe:3,O:-2},
 MgO:{Mg:2,O:-2},CuO:{Cu:2,O:-2},ZnO:{Zn:2,O:-2},Al2O3:{Al:3,O:-2},
 CaCl2:{Ca:2,Cl:-1},HBr:{H:1,Br:-1},HI:{H:1,I:-1},HCl:{H:1,Cl:-1},NaOH:{Na:1,O:-2,H:1},NaCl:{Na:1,Cl:-1},CaCO3:{Ca:2,C:4,O:-2},
 CaO:{Ca:2,O:-2},AgCl:{Ag:1,Cl:-1},AgNO3:{Ag:1,N:5,O:-2},NaNO3:{Na:1,N:5,O:-2},
 NaHCO3:{Na:1,H:1,C:4,O:-2},FeCl2:{Fe:2,Cl:-1},FeCl3:{Fe:3,Cl:-1},ZnCl2:{Zn:2,Cl:-1},
 MgCl2:{Mg:2,Cl:-1},H2SO4:{H:1,S:6,O:-2},SO2:{S:4,O:-2},SO3:{S:6,O:-2}
};
const elements=new Set('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'.split(' '));
const pretty=f=>f.replace(/\d/g,d=>'₀₁₂₃₄₅₆₇₈₉'[d]);
const sign=n=>n>0?'+'+n:String(n);
function check(ok){if(!ok)throw Error('invalid equation')}
// Typed in any case (h2so4, NACL, Cuso4): split the letters into element symbols.
// Common school elements first, fewest symbols wins, so "co2" is CO₂ and "cuso4" is CuSO₄.
const COMMON=new Set('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Cr Mn Fe Ni Cu Zn Br Ag Sn I Ba Pt Au Hg Pb'.split(' '));
function segment(run,set){
 const best=[[]];
 for(let i=1;i<=run.length;i++){
  best[i]=null;
  for(const k of [2,1]){
   const prev=i>=k?best[i-k]:null;if(!prev)continue;
   const sym=run[i-k].toUpperCase()+run.slice(i-k+1,i);
   if(set.has(sym)&&(!best[i]||prev.length+1<best[i].length))best[i]=prev.concat(sym);
  }
 }
 return best[run.length];
}
const strictOk=f=>!/[a-z#]/.test(f.replace(/[A-Z][a-z]?/g,s=>elements.has(s)?'':'#'));
function fixCase(f){
 if(strictOk(f)&&(/^[A-Z][a-z]?$/.test(f)||/[a-z]/.test(f)&&/[A-Z]/.test(f.slice(1))))return f;
 let out='';
 for(const part of f.toLowerCase().match(/[a-z]+|[^a-z]+/g)||[]){
  if(!/[a-z]/.test(part)){out+=part;continue}
  const s=segment(part,COMMON)||segment(part,elements);
  if(!s)return f;
  out+=s.join('');
 }
 return out;
}
function atomsOf(f){
 // a hydrate such as CuSO4·5H2O: the salt plus n water (or other) molecules
 const dot=f.indexOf('·');
 if(dot>=0){
  const h=f.slice(dot+1).match(/^(\d{0,2})([A-Z(].*)$/);check(h&&dot>0);
  const part=atomsOf(h[2]),out=atomsOf(f.slice(0,dot));
  for(let i=0;i<Number(h[1]||1);i++)out.push(...part);
  check(out.length<=120);return out;
 }
 const stack=[[]];let pos=0;
 for(const t of f.matchAll(/([A-Z][a-z]?|\(|\))(\d*)/g)){
  check(t.index===pos);pos+=t[0].length;
  const n=Number(t[2]||1);check(n>=1&&n<=120);
  if(t[1]==='('){check(!t[2]);stack.push([]);continue}
  const a=t[1]===')'?stack.pop():[t[1]];
  check(a.length&&stack.length&&a.every(x=>elements.has(x))&&stack.at(-1).length+a.length*n<=120);
  for(let i=0;i<n;i++)stack.at(-1).push(...a);
 }
 check(pos===f.length&&stack.length===1&&stack[0].length);
 return stack[0];
}
const countOf=atoms=>atoms.reduce((c,a)=>(c[a]=(c[a]||0)+1,c),{});
const keyOf=atoms=>{const c=countOf(atoms);return Object.keys(c).sort().map(k=>k+c[k]).join('')};
// Oxidation numbers by the textbook rules (fixed metals, O −2, H +1, one unknown), as in the backend's ox_states.
const FIXED={F:-1,Li:1,Na:1,K:1,Be:2,Mg:2,Ca:2,Ba:2,Al:3,Zn:2,Ag:1};
const METALS=new Set([...Object.keys(FIXED),'Fe','Cu','Mn','Cr','Pb','Sn','Ni','Hg','Au','Co']);
function ruleStates(f,comp,charge){
 const known={},unknown=[],els=Object.keys(comp);
 const peroxide=['H2O2','Na2O2','BaO2'].includes(f),hydride=comp.H&&els.length===2&&els.some(e=>METALS.has(e));
 for(const e of els){
  if(e in FIXED)known[e]=FIXED[e];
  else if(e==='O')known[e]=peroxide?-1:-2;
  else if(e==='H')known[e]=hydride?-1:1;
  else unknown.push(e);
 }
 const rest=()=>Object.keys(known).reduce((s,e)=>s+known[e]*comp[e],0);
 if(!unknown.length)return Math.abs(rest()-charge)<1e-9?known:null;
 if(unknown.length===1){known[unknown[0]]=(charge-rest())/comp[unknown[0]];return known}
 if(unknown.length===2&&!comp.O)for(const [nm,v] of [['Cl',-1],['Br',-1],['I',-1],['S',-2],['N',-3]])if(unknown.includes(nm)){
  known[nm]=v;const o=unknown.find(e=>e!==nm);known[o]=(charge-rest())/comp[o];return known;
 }
 return null;
}
function oxStates(f,atoms,charge){
 if(f.includes('·')&&!charge){
  // each part keeps its own oxidation numbers (water of crystallisation: H +1, O −2)
  const out={};
  for(const part of f.split('·').map(x=>x.replace(/^\d+/,''))){
   const s=oxStates(part,atomsOf(part),0);if(!s)return null;
   for(const e in s){if(e in out&&Math.abs(out[e]-s[e])>1e-9)return null;out[e]=s[e]}
  }
  return out;
 }
 const comp=countOf(atoms),els=Object.keys(comp);
 if(els.length===1)return {[els[0]]:charge/atoms.length};
 if(charge)return f==='H3O'&&charge===1?{H:1,O:-2}:ruleStates(f,comp,charge);
 if(ox[f])return ox[f];
 const ion=IONIC.get(keyOf(atoms));
 if(ion){
  const s={};
  for(const [g,n] of [[ion.c,ion.nc],[ion.a,ion.na]])for(const e of atomsOf(g.sym))s[e]=(s[e]||0)+n*g.ox[e];
  for(const e in s)s[e]/=comp[e];
  return s;
 }
 return ruleStates(f,comp,0);
}
function species(raw,loose){
 if(loose){
  const t=raw.match(/^(\d{0,3})(.+?)(\^\d?[+-])?(\((?:aq|g|s|l)\))?$/i);
  if(t)raw=t[1]+fixCase(t[2])+(t[3]||'')+(t[4]||'').toLowerCase();
 }
 raw=raw.replace(/[.*•∙](?=\d{0,2}[A-Z(])/,'·');
 const m=raw.match(/^(\d{0,3})([A-Z(][A-Za-z0-9()·]*?)(?:\^(\d?)([+-]))?(?:\((aq|g|s|l)\))?$/);
 check(m&&Number(m[1]||1)>0);
 const f=m[2],charge=m[4]?Number(m[3]||1)*(m[4]==='+'?1:-1):0;
 const atoms=atomsOf(f),state=m[5]||(charge?'':data[f]?.[0]||'');
 const states=oxStates(f,atoms,charge);
 const label=f.split('·').map((x,i)=>i?x.replace(/^(\d*)(.*)$/,(_,n,r)=>n+pretty(r)):pretty(x)).join('·')+(charge?(Math.abs(charge)>1?String(Math.abs(charge)).replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]):'')+(charge>0?'⁺':'⁻'):'')+(state?'('+state+')':'');
 return {atoms,f,state,charge,states,label,n:Number(m[1]||1),hf:charge?(charge===2&&state==='aq'?({Cu:64.4,Zn:-153.9})[f]:undefined):data[f]?.[3][state]};
}
function coefficients(matrix,n){
 const a=matrix.map(r=>r.slice()),pivots=[];
 for(let j=0;j<n;j++){
  const i=pivots.length,k=a.findIndex((r,h)=>h>=i&&Math.abs(r[j])>1e-9);
  if(k<0)continue;
  [a[i],a[k]]=[a[k],a[i]];
  a[i]=a[i].map(x=>x/a[i][j]);
  a.forEach((r,h)=>{if(h!==i)a[h]=r.map((v,z)=>v-r[j]*a[i][z])});
  pivots.push(j);
 }
 check(pivots.length===n-1);
 const free=Array.from({length:n},(_,i)=>i).find(i=>!pivots.includes(i));
 for(let d=1;d<=120;d++){
  const v=Array(n).fill(d);
  pivots.forEach((j,i)=>v[j]=Math.round(-a[i][free]*d));
  if(v.every(x=>x>0&&x<=120)&&balanced(matrix,v))return v;
 }
 check(false);
}
const balanced=(matrix,v)=>matrix.every(r=>r.reduce((s,x,i)=>s+x*v[i],0)===0);
const normalize=raw=>raw.replace(/[০-৯]/g,d=>'০১২৩৪৫৬৭৮৯'.indexOf(d)).replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]/g,s=>'^'+s.normalize('NFKC')).normalize('NFKC').replace(/[−–—⟶]/g,s=>s==='⟶'?'→':'-').replace(/\s/g,'').replace(/<=>|<->/g,'⇌').replace(/->|=>|=/g,'→');
const splitSide=x=>x.replace(/(\^\d?)\+/g,'$1@').split('+').map(t=>t.replace('@','+'));
function parse(raw,loose){
 check(raw.length<=240);
 const input=normalize(raw);
 const sides=input.split(/[→⇌]/);check(sides.length===2);
 const [L,R]=sides.map(x=>splitSide(x).map(t=>species(t,loose)));
 const all=L.concat(R);check(all.length<=12);
 const symbols=[...new Set(all.flatMap(t=>t.atoms))];
 const matrix=[...symbols,'charge'].map(s=>all.map((t,i)=>(i<L.length?1:-1)*(s==='charge'?t.charge:t.atoms.filter(x=>x===s).length)));
 const v=all.map(t=>t.n),nums=balanced(matrix,v)?v:coefficients(matrix,all.length);
 all.forEach((t,i)=>t.n=nums[i]);
 const size=L.reduce((s,t)=>s+t.n*t.atoms.length,0);check(size<=120);
 const text=side=>side.map(t=>(t.n===1?'':t.n)+t.label).join(' + ');
 const eq=text(L)+(input.includes('⇌')?' ⇌ ':' → ')+text(R);
 const enthalpy=side=>side.reduce((sum,t)=>sum+t.n*t.hf,0);
 let delta=enthalpy(R)-enthalpy(L);
 // In dilute aqueous solution sulfate cancels from the net ionic equation.
 const signature=side=>side.map(t=>t.label).sort().join('|');
 const aq=signature(L)==='CuSO₄(aq)|Zn(s)'&&signature(R)==='Cu(s)|ZnSO₄(aq)'&&all.every(t=>t.n===1);
 if(aq)delta=-153.9-64.4;
 const changes=[];
 const states=(side,e)=>side.flatMap(t=>Array(t.n*t.atoms.filter(x=>x===e).length).fill(t.states?.[e])).sort((a,b)=>a-b);
 let known=all.every(t=>t.states);
 if(known)for(const e of symbols){
  const before=states(L,e),after=states(R,e);
  if(new Set(before).size>1&&new Set(after).size>1){known=false;break}
  before.forEach((x,i)=>{
   const y=after[i];if(x===y)return;
   let c=changes.find(c=>c.e===e&&c.x===x&&c.y===y);
   if(!c){c={e,x,y,count:0};changes.push(c)}
   c.count++;
  });
 }
 // Average oxidation numbers of carbon in organic molecules can differ with no electron really moving
 // (ethanol + ethanoic acid → ester), so when only carbon changes and every carbon species holds H, say unknown.
 if(known&&changes.length&&changes.every(c=>c.e==='C')&&all.filter(t=>t.atoms.includes('C')).every(t=>t.atoms.includes('H')))known=false;
 return {L,R,all,eq,aq,delta,size,changes:known?changes:null};
}
// ---------------------------------------------------------------- Reactants only: what forms, and why
// Checked school rules only (reactivity series, solubility table, acid and base, combustion,
// decomposition). No AI and no network. A pair the rules do not cover is said to be not covered.
const CATS=[['H','H',1,'হাইড্রোজেন','hydrogen'],['Li','Li',1,'লিথিয়াম','lithium'],['Na','Na',1,'সোডিয়াম','sodium'],['K','K',1,'পটাসিয়াম','potassium'],['NH4','NH4',1,'অ্যামোনিয়াম','ammonium'],['Ag','Ag',1,'সিলভার','silver'],
 ['Mg','Mg',2,'ম্যাগনেসিয়াম','magnesium'],['Ca','Ca',2,'ক্যালসিয়াম','calcium'],['Ba','Ba',2,'বেরিয়াম','barium'],['Zn','Zn',2,'জিংক','zinc'],['Fe','Fe',2,'আয়রন(II)','iron(II)'],['Cu','Cu',2,'কপার','copper'],
 ['Pb','Pb',2,'লেড','lead'],['Sn','Sn',2,'টিন','tin'],['Ni','Ni',2,'নিকেল','nickel'],['Hg','Hg',2,'মারকারি','mercury'],['Mn','Mn',2,'ম্যাঙ্গানিজ','manganese'],
 ['Al','Al',3,'অ্যালুমিনিয়াম','aluminium'],['Fe3','Fe',3,'আয়রন(III)','iron(III)'],['Au','Au',3,'গোল্ড','gold']]
 .map(([k,sym,q,bn,en])=>({k,sym,q,bn,en,ox:k==='NH4'?{N:-3,H:1}:{[sym]:q}}));
const ANS=[['Cl',-1,'ক্লোরাইড','chloride',{Cl:-1}],['Br',-1,'ব্রোমাইড','bromide',{Br:-1}],['I',-1,'আয়োডাইড','iodide',{I:-1}],['F',-1,'ফ্লোরাইড','fluoride',{F:-1}],
 ['NO3',-1,'নাইট্রেট','nitrate',{N:5,O:-2}],['NO2',-1,'নাইট্রাইট','nitrite',{N:3,O:-2}],['SO4',-2,'সালফেট','sulfate',{S:6,O:-2}],['SO3',-2,'সালফাইট','sulfite',{S:4,O:-2}],
 ['CO3',-2,'কার্বনেট','carbonate',{C:4,O:-2}],['HCO3',-1,'বাইকার্বনেট','hydrogen carbonate',{H:1,C:4,O:-2}],['OH',-1,'হাইড্রক্সাইড','hydroxide',{O:-2,H:1}],
 ['CH3COO',-1,'অ্যাসিটেট','acetate',{C:0,H:1,O:-2}],['PO4',-3,'ফসফেট','phosphate',{P:5,O:-2}],['ClO3',-1,'ক্লোরেট','chlorate',{Cl:5,O:-2}],
 ['MnO4',-1,'পারম্যাঙ্গানেট','permanganate',{Mn:7,O:-2}],['O',-2,'অক্সাইড','oxide',{O:-2}],['S',-2,'সালফাইড','sulfide',{S:-2}]]
 .map(([sym,q,bn,en,ox])=>({sym,q,bn,en,ox}));
const CAT=Object.fromEntries(CATS.map(c=>[c.k,c])),AN=Object.fromEntries(ANS.map(a=>[a.sym,a]));
const gcd=(a,b)=>b?gcd(b,a%b):a;
function counts(c,a){const l=c.q*-a.q/gcd(c.q,-a.q);return [l/c.q,l/-a.q]}
function salt(c,a){
 if(c.sym==='H'){if(a.sym==='CH3COO')return 'CH3COOH';if(['OH','O','HCO3','MnO4'].includes(a.sym))return null}
 if(c.sym==='NH4'&&['O','S'].includes(a.sym))return null;
 const [nc,na]=counts(c,a),part=(s,n)=>n===1?s:(/[A-Z].*[A-Z]|\d/.test(s)?'('+s+')':s)+n;
 return a.sym==='CH3COO'?part('CH3COO',na)+part(c.sym,nc):part(c.sym,nc)+part(a.sym,na);
}
const IONIC=new Map();
for(const c of CATS)for(const a of ANS){
 const f=salt(c,a);if(!f)continue;
 const k=keyOf(atomsOf(f)),[nc,na]=counts(c,a);
 if(!IONIC.has(k))IONIC.set(k,{c,a,f,nc,na});
}
const MOL=Object.fromEntries(['H2O2','CO2','SO2','SO3','NO2','CO','NH3','H2S','NH4OH','C6H12O6'].map(f=>[keyOf(atomsOf(f)),f]));
const ACT=['K','Na','Li','Ca','Mg','Al','Zn','Fe','Ni','Sn','Pb','H','Cu','Hg','Ag','Au'];
const rank=m=>ACT.indexOf(m),GROUP1=['Li','Na','K','NH4'];
const GASES=new Set(['H2','O2','N2','Cl2','F2','CO2','CO','SO2','SO3','NH3','NO','NO2','HCl','H2S','CH4','C2H6','C3H8','C4H10','C2H4','C2H2']);
const ACIDOXIDE={CO2:['CO3','H2CO3'],SO2:['SO3','H2SO3'],SO3:['SO4','H2SO4']};
const HALOGEN=['F2','Cl2','Br2','I2'];
// Solubility in water, school table: y soluble, s slightly, n insoluble.
function sol(c,a){
 if(GROUP1.includes(c.sym)||c.sym==='H'||['NO3','NO2','CH3COO','ClO3','MnO4','HCO3'].includes(a.sym))return 'y';
 if(['Cl','Br','I'].includes(a.sym))return ['Ag','Pb'].includes(c.sym)?'n':'y';
 if(a.sym==='F')return ['Ca','Mg','Ba'].includes(c.sym)?'n':'y';
 if(a.sym==='SO4')return ['Ba','Pb'].includes(c.sym)?'n':['Ca','Ag'].includes(c.sym)?'s':'y';
 if(a.sym==='OH')return c.sym==='Ba'?'y':c.sym==='Ca'?'s':'n';
 return 'n';
}
const sup=q=>(Math.abs(q)>1?String(Math.abs(q)).replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]):'')+(q>0?'⁺':'⁻');
const ionText=x=>pretty(x.sym)+sup(x.q);
const P=f=>pretty(f);
const bnNum=s=>String(s).replace(/\d/g,d=>'০১২৩৪৫৬৭৮৯'[d]);
const CHAPTERS={7:['রাসায়নিক বিক্রিয়া','Chemical Reactions'],8:['রসায়ন ও শক্তি','Chemistry and Energy'],9:['এসিড-ক্ষারক সমতা','Acid-Base Balance'],10:['খনিজ সম্পদ: ধাতু-অধাতু','Mineral Resources: Metals and Non-metals'],11:['খনিজ সম্পদ: জীবাশ্ম','Mineral Resources: Fossils']};
const TYPES={metalAcid:['ধাতু ও এসিড','Metal and acid'],neutral:['প্রশমন (এসিড ও ক্ষারক)','Neutralisation (acid and base)'],carbonate:['এসিড ও কার্বনেট','Acid and carbonate'],
 displace:['প্রতিস্থাপন','Displacement'],ppt:['অধঃক্ষেপণ (দ্বি-প্রতিস্থাপন)','Precipitation (double displacement)'],combust:['দহন','Combustion'],synth:['সংযোজন','Synthesis'],
 decomp:['বিয়োজন','Decomposition'],reduce:['বিজারণ (ধাতু নিষ্কাশন)','Reduction (metal extraction)'],water:['পানির সাথে বিক্রিয়া','Reaction with water'],electro:['তড়িৎ বিশ্লেষণ','Electrolysis'],
 gas:['গ্যাস তৈরি','Gas forms']};
// Colours a student sees. Solutions by the coloured ion; solids by formula.
const SOLN={Cu:['#58a2e6','নীল','blue'],Fe:['#bfe3b0','হালকা সবুজ','pale green'],Fe3:['#e2ad4c','হলুদাভ-বাদামি','yellow-brown'],Ni:['#86d39a','সবুজ','green'],
 MnO4:['#8a3aa0','বেগুনি','purple'],Br2:['#e5893a','কমলা-বাদামি','orange-brown'],I2:['#9b6a35','বাদামি','brown']};
const CLEAR=['#dcf0fb','বর্ণহীন','colourless'];
const SOLID=new Map(Object.entries({Cu:['#b5562b','লালচে-বাদামি','reddish-brown'],Ag:['#c9ced3','ধূসর-রুপালি','silvery grey'],Fe:['#6d7178','ধূসর','grey'],Zn:['#a3abb4','ধূসর','grey'],
 Mg:['#d4d8dc','রুপালি','silvery'],Al:['#cdd2d7','রুপালি','silvery'],Pb:['#6f7480','ধূসর','grey'],Sn:['#b9bec4','রুপালি','silvery'],Ni:['#a9aaa4','ধূসর','grey'],Hg:['#b8bcc2','রুপালি তরল','silvery liquid'],
 Au:['#d4af37','সোনালি','golden'],Na:['#d9dcdf','রুপালি','silvery'],K:['#d9dcdf','রুপালি','silvery'],Ca:['#d9dcdf','রুপালি','silvery'],C:['#26292c','কালো','black'],S:['#efd21e','হলুদ','yellow'],P:['#f2efe0','সাদা','white'],
 CuO:['#25221f','কালো','black'],Fe2O3:['#9a3c1c','লালচে-বাদামি','reddish-brown'],Fe3O4:['#2e2b2b','কালো','black'],PbO:['#e5b33d','হলুদ','yellow'],HgO:['#c2401f','লাল','red'],Ag2O:['#4a3b30','কালচে-বাদামি','dark brown'],
 CuCO3:['#3f9f87','সবুজ','green'],AgCl:['#fbfbfb','সাদা','white'],AgBr:['#f1e7a2','হালকা হলুদ','pale yellow'],AgI:['#f0d54a','হলুদ','yellow'],PbI2:['#f3c91d','উজ্জ্বল হলুদ','bright yellow'],
 'Cu(OH)2':['#56a6e3','নীল','blue'],'Fe(OH)2':['#6f9152','সবুজ','green'],'Fe(OH)3':['#a5512b','লালচে-বাদামি','reddish-brown'],'Ni(OH)2':['#7cc47f','সবুজ','green'],I2:['#3e2a45','কালচে বেগুনি','dark purple'],
 FeS:['#2f2a26','কালো','black'],CuS:['#1f1d1c','কালো','black'],PbS:['#1f1d1c','কালো','black'],ZnS:['#f4f4f2','সাদা','white'],
 CuSO4:['#f1f1ec','সাদা','white'],'CuSO4·5H2O':['#2f7fd8','নীল','blue']}).map(([f,v])=>[keyOf(atomsOf(f)),v]));
const WHITE=['#f4f4f1','সাদা','white'],GREY=['#9aa3ad','ধূসর','grey'];
const GASCOL={NO2:['#a0522d','বাদামি','brown'],Cl2:['#c8d94a','হলদে-সবুজ','yellow-green'],Br2:['#c75b1f','কমলা-বাদামি','orange-brown']};
function solidLook(f){const a=atomsOf(f);return SOLID.get(keyOf(a))||(new Set(a).size===1&&METALS.has(a[0])?GREY:WHITE)}
function solnLook(c){return SOLN[c.k]||CLEAR}
function identify(sp){
 const k=keyOf(sp.atoms),els=[...new Set(sp.atoms)],base={f:sp.f,k,n:sp.n};
 if(sp.charge)return {...base,kind:'ion'};
 if(els.length===1){
  const e=els[0],di={H:'H2',O:'O2',N:'N2',Cl:'Cl2',Br:'Br2',I:'I2',F:'F2'}[e];
  if(ACT.includes(e)&&e!=='H')return {...base,kind:'metal',m:e,f:e};
  if(di)return {...base,kind:'element',f:di};
  if(['C','S','P'].includes(e))return {...base,kind:'element',f:e};
  return {...base,kind:'other'};
 }
 if(k==='H2O1')return {...base,kind:'water',f:'H2O'};
 const ion=IONIC.get(k),mol=MOL[k];
 if(mol){
  if(ACIDOXIDE[mol])return {...base,kind:'acidoxide',f:mol};
  return {...base,f:mol,kind:mol==='CO'||mol==='C6H12O6'?'fuel':mol==='NH3'?'ammonia':mol==='H2O2'?'peroxide':'other'};
 }
 if(ion){
  const {c,a,f}=ion;
  return {...base,f,c,a,kind:c.sym==='H'?'acid':a.sym==='OH'?'base':a.sym==='O'?'oxide':'salt',carbonate:['CO3','HCO3'].includes(a.sym)};
 }
 if(els.includes('C')&&els.every(e=>'CHO'.includes(e)))return {...base,kind:'fuel'};
 return {...base,kind:'other'};
}
// State symbols: reactants as used in the lab, products from the solubility table.
function tag(x){
 const f=x.f;
 if(x.kind==='metal')return f+(f==='Hg'?'(l)':'(s)');
 if(x.kind==='element')return f+(['C','S','P','I2'].includes(f)?'(s)':f==='Br2'?'(l)':'(g)');
 if(x.kind==='water')return 'H2O(l)';
 if(x.kind==='acid'||x.kind==='peroxide')return f+'(aq)';
 if(x.kind==='oxide')return f+'(s)';
 if(x.c)return f+(sol(x.c,x.a)==='n'?'(s)':'(aq)');
 if(GASES.has(f)||x.kind==='ammonia'||x.kind==='acidoxide')return f+'(g)';
 if(x.kind==='fuel')return f+(f==='C6H12O6'?'(s)':'(l)');
 return f;
}
const ptag=(c,a)=>salt(c,a)+(sol(c,a)==='y'?'(aq)':'(s)');
const T=(bn,en)=>[bn,en];
const join=(...parts)=>[parts.map(p=>p[0]).filter(Boolean).join(' '),parts.map(p=>p[1]).filter(Boolean).join(' ')];
function yes(rs,ps,type,ch,reason,observe,arrow='->'){return {ok:true,eq:rs.join(' + ')+' '+arrow+' '+ps.join(' + '),type,ch,reason,observe}}
const no=(reason,extra)=>({ok:false,none:true,reason,...extra});
const unknown=reason=>({ok:false,none:false,reason});
const colourChange=(from,to)=>from===to?T('',''):T(`দ্রবণের রং ${from[1]} থেকে ${to[1]} হয়।`,`The solution turns from ${from[2]} to ${to[2]}.`);
const pptSeen=f=>{const l=solidLook(f);return T(`${P(f)} এর ${l[1]} অধঃক্ষেপ (তলানি) পড়ে।`,`A ${l[2]} precipitate of ${P(f)} forms.`)};
const commonIon=(x,y,part)=>T(`${P(x.f)} আর ${P(y.f)} দুটিতেই ${part.bn} (${ionText(part)}) আয়ন আছে। আয়ন অদলবদল করলে আবার একই যৌগ পাওয়া যায়, তাই নতুন কোনো পদার্থ তৈরি হয় না।`,
 `${P(x.f)} and ${P(y.f)} both contain the ${part.en} ion (${ionText(part)}). Swapping ions gives back the same compounds, so nothing new forms.`);

function rule(x,y){
 const K=(...k)=>k.includes(x.kind),L=(...k)=>k.includes(y.kind);
 // metal + dilute acid
 if(K('metal')&&L('acid')){
  if(y.a.sym==='NO3')return unknown(T('নাইট্রিক এসিড (HNO₃) জারক এসিড। ধাতুর সাথে এটি সাধারণত H₂ দেয় না, NO বা NO₂ গ্যাস দেয়। এই হিসাব Bondhu এখনো করে না।','Nitric acid is an oxidising acid: with metals it usually gives NO or NO₂, not H₂. Bondhu does not work this out yet.'));
  if(rank(x.m)>rank('H'))return no(T(`${x.m} সক্রিয়তা সিরিজে হাইড্রোজেনের নিচে, তাই লঘু এসিড থেকে H₂ সরাতে পারে না। কোনো বিক্রিয়া হয় না।`,`${x.m} is below hydrogen in the reactivity series, so it cannot displace hydrogen from a dilute acid. No reaction.`));
  const c=CAT[x.m],s=salt(c,y.a);
  return yes([tag(x),tag(y)],[ptag(c,y.a),'H2(g)'],'metalAcid',9,
   T(`${x.m} সক্রিয়তা সিরিজে H এর উপরে। তাই এটি এসিডের H⁺ আয়নকে ইলেকট্রন দিয়ে H₂ গ্যাস বানায়, আর নিজে ${ionText(c)} আয়ন হয়ে ${P(s)} (${c.bn} ${y.a.bn}) লবণ তৈরি করে।`,
     `${x.m} is above H in the reactivity series, so it gives electrons to H⁺ to make H₂ gas and becomes ${ionText(c)} in the salt ${P(s)} (${c.en} ${y.a.en}).`),
   join(T(`বুদবুদ করে হাইড্রোজেন গ্যাস বের হয়, ${x.m} ধীরে ধীরে ক্ষয় হয়। মুখে জ্বলন্ত কাঠি ধরলে "পপ" শব্দ হয়।`,`Hydrogen bubbles off and the ${x.m} slowly wears away. A lit splint gives a squeaky pop.`),
    colourChange(CLEAR,solnLook(c)),rank(x.m)<=rank('Ca')?T('সাবধান: বিক্রিয়া খুব তীব্র, স্কুল ল্যাবে করা হয় না।','Caution: violent, not done in school labs.'):T('','')));
 }
 // acid + base or basic oxide: salt and water
 if(K('acid')&&L('base','oxide')){
  if(y.c.sym==='NH4')return null;
  const s=salt(y.c,x.a),st=sol(y.c,x.a);
  return yes([tag(x),tag(y)],[ptag(y.c,x.a),'H2O(l)'],'neutral',9,
   T(`এসিডের H⁺ আর ${y.kind==='base'?'ক্ষারকের OH⁻':'ক্ষারীয় অক্সাইডের O²⁻'} মিলে পানি তৈরি হয়। বাকি ${ionText(y.c)} আর ${ionText(x.a)} মিলে ${P(s)} লবণ হয়।`,
     `H⁺ from the acid and ${y.kind==='base'?'OH⁻ from the base':'O²⁻ from the basic oxide'} make water; ${ionText(y.c)} and ${ionText(x.a)} make the salt ${P(s)}.`),
   join(y.kind==='base'?T('তাপ উৎপন্ন হয়। নির্দেশক দিলে রং বদলায় (ফেনলফথালিন গোলাপি থেকে বর্ণহীন)।','The mixture warms up. An indicator changes colour (phenolphthalein pink to colourless).')
    :T(`${P(y.f)} (${solidLook(y.f)[1]} গুঁড়া) এসিডে গলে যায়।`,`The ${solidLook(y.f)[2]} ${P(y.f)} powder dissolves in the acid.`),
    st==='y'?colourChange(CLEAR,solnLook(y.c)):pptSeen(s)));
 }
 // acid + carbonate or hydrogen carbonate
 if(K('acid')&&y.carbonate){
  const s=salt(y.c,x.a),st=sol(y.c,x.a);
  return yes([tag(x),tag(y)],[ptag(y.c,x.a),'H2O(l)','CO2(g)'],'carbonate',9,
   T(`এসিডের H⁺ ${y.a.bn} আয়নকে ভেঙে পানি আর কার্বন ডাইঅক্সাইড বানায়। ${ionText(y.c)} আর ${ionText(x.a)} মিলে ${P(s)} লবণ হয়।`,`H⁺ from the acid breaks up the ${y.a.en} into water and carbon dioxide; ${ionText(y.c)} and ${ionText(x.a)} make ${P(s)}.`),
   join(T('ফেনা তুলে CO₂ গ্যাসের বুদবুদ বের হয়। গ্যাসটি চুনের পানিকে ঘোলা করে।','CO₂ fizzes off; it turns limewater milky.'),
    st==='y'?colourChange(CLEAR,solnLook(y.c)):T(`${P(s)} কম দ্রবণীয় বলে কঠিনের গায়ে স্তর জমে, তাই বিক্রিয়া কিছুক্ষণ পর ধীর হয়ে যায়।`,`${P(s)} is barely soluble and coats the solid, so the reaction soon slows down.`)));
 }
 if(K('acid')&&L('ammonia')){
  const s=salt(CAT.NH4,x.a);
  return yes([x.f==='HCl'?'HCl(g)':tag(x),'NH3(g)'],[x.f==='HCl'?'NH4Cl(s)':ptag(CAT.NH4,x.a)],'neutral',9,
   T(`অ্যামোনিয়া ক্ষারক: এসিডের H⁺ নিয়ে NH₄⁺ আয়ন হয়, ফলে ${P(s)} লবণ তৈরি হয়।`,`Ammonia is a base: it takes H⁺ from the acid to become NH₄⁺, giving ${P(s)}.`),
   x.f==='HCl'?T('দুই গ্যাস মিললে ঘন সাদা ধোঁয়া (NH₄Cl এর কণা) দেখা যায়।','The two gases meet as a thick white smoke of NH₄Cl.'):T('তাপ উৎপন্ন হয়।','The mixture warms up.'));
 }
 if(K('acid')&&L('acid'))return no(T(`${P(x.f)} আর ${P(y.f)} দুটিই এসিড। দুটিই H⁺ দেয়, একে অপরের সাথে বিক্রিয়া করে না।`,`${P(x.f)} and ${P(y.f)} are both acids; both give H⁺, so they do not react with each other.`));
 if(K('acid')&&L('salt')){
  if(y.a.sym===x.a.sym)return no(commonIon(x,y,y.a),{making:y});
  const s=salt(y.c,x.a),acid=salt(CAT.H,y.a);
  if(acid&&sol(y.c,x.a)!=='y'&&sol(y.c,y.a)!=='n')return yes([tag(x),tag(y)],[ptag(y.c,x.a),acid+'(aq)'],'ppt',7,
   T(`দুই দ্রবণের আয়ন অদলবদল হয়: ${ionText(y.c)} আর ${ionText(x.a)} মিলে ${P(s)} হয়, যা পানিতে অদ্রবণীয়। তাই এটি কঠিন হয়ে আলাদা হয়ে যায়।`,`The ions swap: ${ionText(y.c)} and ${ionText(x.a)} form ${P(s)}, which is insoluble, so it separates as a solid.`),pptSeen(s));
  return no(T(`${P(x.f)} আর ${P(y.f)} মেশালে সব আয়ন দ্রবণেই থেকে যায়। কোনো অধঃক্ষেপ, গ্যাস বা পানি তৈরি হয় না, তাই দৃশ্যমান বিক্রিয়া নেই।`,`Mixing ${P(x.f)} and ${P(y.f)} leaves every ion in solution: no precipitate, gas or water forms, so there is no visible reaction.`));
 }
 // acidic oxide + base or basic oxide
 if(K('acidoxide')&&L('base')){
  const [an]=ACIDOXIDE[x.f],a=AN[an],s=salt(y.c,a);
  return yes([tag(x),tag(y)],[ptag(y.c,a),'H2O(l)'],'neutral',9,
   T(`${P(x.f)} অম্লীয় অক্সাইড, তাই ক্ষারকের সাথে প্রশমিত হয়ে ${P(s)} লবণ আর পানি দেয়।`,`${P(x.f)} is an acidic oxide, so it neutralises the base to give ${P(s)} and water.`),
   sol(y.c,a)==='n'?(y.c.sym==='Ca'&&x.f==='CO2'?T('স্বচ্ছ চুনের পানি ঘোলা (দুধের মতো সাদা) হয়ে যায়। CO₂ শনাক্ত করার পরীক্ষা এটিই।','Clear limewater turns milky: the test for CO₂.'):pptSeen(s)):T('দ্রবণ স্বচ্ছ থাকে, গ্যাসটি শোষিত হয়।','The gas is absorbed and the solution stays clear.'));
 }
 if(K('acidoxide')&&L('oxide')&&['Na','K','Ca','Ba','Mg','Li'].includes(y.c.sym)){
  const a=AN[ACIDOXIDE[x.f][0]];
  return yes([tag(y),tag(x)],[salt(y.c,a)+'(s)'],'synth',7,T(`অম্লীয় অক্সাইড ${P(x.f)} আর ক্ষারীয় অক্সাইড ${P(y.f)} সরাসরি যুক্ত হয়ে ${P(salt(y.c,a))} লবণ হয়।`,`The acidic oxide ${P(x.f)} and basic oxide ${P(y.f)} combine into ${P(salt(y.c,a))}.`),T('কঠিন পদার্থ তৈরি হয়, গ্যাস শোষিত হয়।','A solid forms as the gas is taken up.'));
 }
 // water
 if(L('water')){
  if(K('metal')){
   if(['K','Na','Li','Ca'].includes(x.m)){
    const c=CAT[x.m],b=salt(c,AN.OH);
    return yes([tag(x),'H2O(l)'],[b+(sol(c,AN.OH)==='n'?'(s)':'(aq)'),'H2(g)'],'water',7,
     T(`${x.m} খুব সক্রিয় ধাতু। ঠান্ডা পানির H কে সরিয়ে ${P(b)} ক্ষার আর H₂ গ্যাস দেয়।`,`${x.m} is very reactive: it displaces hydrogen from cold water, giving the alkali ${P(b)} and H₂.`),
     join(x.m==='Ca'?T('বুদবুদ করে H₂ বের হয়, দ্রবণ সামান্য ঘোলা হয়।','H₂ bubbles off and the liquid turns slightly cloudy.'):T(`${x.m} পানির ওপর ছুটে বেড়ায়, হিস হিস শব্দ হয়, আগুনও ধরতে পারে।`,`The ${x.m} darts about on the water with a hiss and may catch fire.`),T('ফেনলফথালিন দিলে দ্রবণ গোলাপি হয় (ক্ষার)।','Phenolphthalein turns pink (alkali).'),T('সাবধান: স্কুল ল্যাবে শিক্ষক ছাড়া করা হয় না।','Caution: only as a teacher demonstration.')));
   }
   if(['Mg','Zn','Fe'].includes(x.m)){
    const o=x.m==='Fe'?'Fe3O4':salt(CAT[x.m],AN.O);
    return yes([tag(x),'H2O(g)'],[o+'(s)','H2(g)'],'water',7,
     T(`${x.m} ঠান্ডা পানির সাথে প্রায় বিক্রিয়া করে না, কিন্তু উত্তপ্ত জলীয় বাষ্প থেকে H কে সরিয়ে ${P(o)} আর H₂ দেয়।`,`${x.m} barely reacts with cold water, but hot steam gives ${P(o)} and H₂.`),
     T('উত্তপ্ত ধাতুর ওপর দিয়ে বাষ্প পাঠালে H₂ গ্যাস বের হয়।','Steam passed over the hot metal releases H₂.'));
   }
   return no(T(`${x.m} এর ওপর পানি বা জলীয় বাষ্পের কোনো প্রভাব নেই (সক্রিয়তা সিরিজে নিচের দিকে${x.m==='Al'?'; Al এর ওপর অক্সাইডের পাতলা স্তর বিক্রিয়া আটকায়':''})।`,`${x.m} does not react with water or steam${x.m==='Al'?' (a thin oxide layer protects Al)':''}.`));
  }
  if(K('oxide')){
   if(['Na','K','Li','Ca','Ba'].includes(x.c.sym)){
    const b=salt(x.c,AN.OH);
    return yes([tag(x),'H2O(l)'],[b+'(aq)'],'synth',7,T(`${P(x.f)} ক্ষারীয় অক্সাইড। পানির সাথে যুক্ত হয়ে ক্ষার ${P(b)} হয়।`,`${P(x.f)} is a basic oxide; with water it forms the alkali ${P(b)}.`),
     x.c.sym==='Ca'?T('প্রচুর তাপ বের হয়, হিস হিস শব্দ হয় (চুন কলি করা)। দ্রবণ ক্ষারীয়।','Lots of heat and hissing (slaking lime). The solution is alkaline.'):T('তাপ বের হয়, দ্রবণ ক্ষারীয় হয়।','Heat is given out and the solution is alkaline.'));
   }
   return no(T(`${P(x.f)} পানিতে অদ্রবণীয়, পানির সাথে বিক্রিয়া করে না।`,`${P(x.f)} is insoluble and does not react with water.`));
  }
  if(K('acidoxide')){
   const acid=ACIDOXIDE[x.f][1];
   return yes([tag(x),'H2O(l)'],[acid+'(aq)'],'synth',7,T(`${P(x.f)} অম্লীয় অক্সাইড। পানিতে দ্রবীভূত হয়ে ${P(acid)} এসিড তৈরি করে।`,`${P(x.f)} is an acidic oxide; in water it forms ${P(acid)}.`),
    T('দ্রবণ অম্লীয় হয়: নীল লিটমাস লাল হয়।','The solution turns blue litmus red.'),x.f==='CO2'?'⇌':'->');
  }
  if(K('ammonia'))return yes(['NH3(g)','H2O(l)'],['NH4OH(aq)'],'synth',7,T('অ্যামোনিয়া পানিতে খুব দ্রবণীয়, পানির সাথে অ্যামোনিয়াম হাইড্রক্সাইড (দুর্বল ক্ষার) তৈরি করে।','Ammonia dissolves readily, forming ammonium hydroxide, a weak alkali.'),T('দ্রবণ লাল লিটমাসকে নীল করে।','The solution turns red litmus blue.'),'⇌');
  if(K('acid','salt','base','fuel','peroxide'))return no(T(`${P(x.f)} পানিতে শুধু দ্রবীভূত বা মিশে যায়। এতে নতুন পদার্থ তৈরি হয় না, তাই রাসায়নিক সমীকরণ নেই।`,`${P(x.f)} just dissolves or mixes in water; no new substance forms.`));
 }
 // oxygen: burning
 if(x.f==='O2'){
  if(L('metal')){
   if(['Ag','Au'].includes(y.m))return no(T(`${y.m} নিষ্ক্রিয় ধাতু, বাতাস বা অক্সিজেনে জারিত হয় না।`,`${y.m} is unreactive and does not combine with oxygen.`));
   const c=y.m==='Fe'?CAT.Fe3:CAT[y.m],o=salt(c,AN.O);
   const seen={Mg:T('চোখ ধাঁধানো উজ্জ্বল সাদা আলোয় জ্বলে, সাদা ছাই (MgO) থাকে।','Burns with a blinding white flame, leaving white MgO ash.'),Cu:T('লালচে কপার গরম করলে ওপরে কালো CuO এর স্তর পড়ে।','Heated copper gets a black coat of CuO.'),
    Fe:T('লোহার ওপর লালচে-বাদামি অক্সাইড (মরিচার মতো) তৈরি হয়।','A reddish-brown oxide (like rust) forms on the iron.'),Na:T('হলুদ শিখায় জ্বলে।','Burns with a yellow flame.'),Ca:T('লালচে-কমলা শিখায় জ্বলে।','Burns with a brick-red flame.')}[y.m]
    ||T(`ধাতুর ওপর ${solidLook(o)[1]} ${P(o)} এর স্তর পড়ে।`,`A ${solidLook(o)[2]} layer of ${P(o)} forms.`);
   return yes([tag(y),'O2(g)'],[o+'(s)'],'synth',7,T(`${y.m} অক্সিজেনের সাথে যুক্ত হয়ে ${P(o)} হয়। ${y.m} ইলেকট্রন হারিয়ে জারিত হয়, অক্সিজেন বিজারিত হয়।`,`${y.m} combines with oxygen to form ${P(o)}: ${y.m} is oxidised and oxygen is reduced.`),seen);
  }
  if(L('element')){
   const p={C:['CO2',T('কয়লা লাল আভায় জ্বলে, CO₂ গ্যাস হয়।','Carbon glows red and gives CO₂.')],S:['SO2',T('উজ্জ্বল নীল শিখায় জ্বলে, ঝাঁঝালো গন্ধের SO₂ হয়।','Burns with a blue flame giving choking SO₂.')],
    H2:['H2O(l)',T('"পপ" শব্দে জ্বলে, পাত্রের গায়ে পানির ফোঁটা জমে।','Burns with a pop; drops of water collect.')],P:['P2O5',T('উজ্জ্বল শিখায় জ্বলে, ঘন সাদা ধোঁয়া হয়।','Burns brightly with thick white smoke.')],
    N2:['NO',T('শুধু খুব উচ্চ তাপে (যেমন বজ্রপাতে) বিক্রিয়া হয়।','Only at very high temperature, as in lightning.')]}[y.f];
   if(!p)return no(T(`${P(y.f)} অক্সিজেনের সাথে সহজে বিক্রিয়া করে না।`,`${P(y.f)} does not readily combine with oxygen.`));
   const prod=p[0].includes('(')?p[0]:p[0]+(p[0]==='P2O5'?'(s)':'(g)');
   return yes([tag(y),'O2(g)'],[prod],y.f==='H2'?'synth':'combust',7,T(`${P(y.f)} অক্সিজেনে পুড়ে (জারিত হয়ে) ${P(p[0].replace(/\(.*/,''))} তৈরি করে।`,`${P(y.f)} burns (is oxidised) in oxygen to form ${P(p[0].replace(/\(.*/,''))}.`),p[1]);
  }
  if(L('fuel')){
   if(y.f==='CO')return yes(['CO(g)','O2(g)'],['CO2(g)'],'combust',7,T('কার্বন মনোক্সাইড নীল শিখায় পুড়ে কার্বন ডাইঅক্সাইড হয়।','Carbon monoxide burns with a blue flame to CO₂.'),T('নীল শিখা, তাপ উৎপন্ন হয়।','A blue flame; heat is given out.'));
   return yes([tag(y),'O2(g)'],['CO2(g)','H2O(l)'],'combust',y.f==='C6H12O6'?7:11,
    T(`${P(y.f)} এ শুধু C, H${y.f.includes('O')?' ও O':''} আছে। পর্যাপ্ত অক্সিজেনে পুরোপুরি পুড়লে C থেকে CO₂ আর H থেকে H₂O হয়, সাথে তাপ ও আলো।`,`${P(y.f)} contains only C, H${y.f.includes('O')?' and O':''}. Burnt completely, C becomes CO₂ and H becomes H₂O, releasing heat and light.`),
    y.f==='C6H12O6'?T('দেহকোষে এই বিক্রিয়াই শ্বসন: ধীরে ধীরে শক্তি মুক্ত হয়।','In cells this is respiration: energy is released slowly.'):T('নীলাভ শিখা, প্রচুর তাপ। ঠান্ডা কাচে পানির ফোঁটা জমে, গ্যাসটি চুনের পানি ঘোলা করে।','A bluish flame and much heat. Water condenses on cold glass and the gas turns limewater milky.'));
  }
  if(L('ammonia'))return unknown(T('অ্যামোনিয়ার দহন শর্তভেদে N₂ বা NO দেয়; এটি Bondhu এখনো হিসাব করে না।','Ammonia burns to N₂ or NO depending on conditions; not covered yet.'));
 }
 // halogens
 if(HALOGEN.includes(x.f)){
  const h=x.f.slice(0,-1);
  if(y.f==='H2')return yes(['H2(g)',tag(x)],['H'+h+'(g)'],'synth',7,T(`হাইড্রোজেন আর ${P(x.f)} যুক্ত হয়ে হাইড্রোজেন ${AN[h].bn} (${P('H'+h)}) গ্যাস হয়।`,`Hydrogen and ${P(x.f)} combine to hydrogen ${AN[h].en} gas.`),
   x.f==='Cl2'?T('সূর্যালোকে বিস্ফোরণসহ বিক্রিয়া হয়। গ্যাসটি পানিতে দিলে হাইড্রোক্লোরিক এসিড হয়।','Explosive in sunlight; the gas dissolves to give hydrochloric acid.'):T('তাপ দিলে বিক্রিয়া হয়।','Reacts on heating.'));
  if(L('metal')){
   if(y.m==='Au')return no(T('সোনা হ্যালোজেনের সাথে সহজে বিক্রিয়া করে না।','Gold does not readily react.'));
   const c=y.m==='Fe'?CAT.Fe3:CAT[y.m],s=salt(c,AN[h]);
   return yes([tag(y),tag(x)],[s+'(s)'],'synth',7,T(`${y.m} ইলেকট্রন দিয়ে ${ionText(c)} হয়, ${h} ইলেকট্রন নিয়ে ${ionText(AN[h])} হয়। দুইয়ে মিলে আয়নিক যৌগ ${P(s)}।`,`${y.m} gives electrons to become ${ionText(c)}; ${h} takes them to become ${ionText(AN[h])}, forming ionic ${P(s)}.`),
    y.m==='Na'?T('উজ্জ্বল হলুদ শিখা, সাদা কঠিন লবণ তৈরি হয়।','A bright yellow flame and a white solid.'):T(`${solidLook(s)[1]} কঠিন ${P(s)} তৈরি হয়।`,`A solid ${P(s)} forms.`));
  }
  if(L('salt')&&AN[y.a.sym]&&HALOGEN.includes(y.a.sym+'2')){
   const other=y.a.sym+'2';
   if(HALOGEN.indexOf(x.f)>=HALOGEN.indexOf(other))return no(T(`${P(x.f)} এর সক্রিয়তা ${P(other)} এর চেয়ে কম বা সমান, তাই প্রতিস্থাপন হয় না।`,`${P(x.f)} is not more reactive than ${P(other)}, so no displacement happens.`));
   const s=salt(y.c,AN[h]);
   return yes([tag(x),tag(y)],[ptag(y.c,AN[h]),other+(other==='I2'?'(s)':'(aq)')],'displace',7,
    T(`হ্যালোজেনের সক্রিয়তা F > Cl > Br > I। বেশি সক্রিয় ${P(x.f)} কম সক্রিয় ${ionText(y.a)} আয়ন থেকে ইলেকট্রন কেড়ে নিয়ে ${P(other)} মুক্ত করে।`,`Halogen reactivity is F > Cl > Br > I: the more reactive ${P(x.f)} takes electrons from ${ionText(y.a)}, freeing ${P(other)}.`),
    T(`বর্ণহীন দ্রবণ ${(SOLN[other]||CLEAR)[1]} হয়ে যায় (${P(other)} মুক্ত হয়েছে)।`,`The colourless solution turns ${(SOLN[other]||CLEAR)[2]} as ${P(other)} is freed.`));
  }
 }
 // hydrogen
 if(x.f==='H2'){
  if(y.f==='N2')return yes(['N2(g)','H2(g)'],['NH3(g)'],'synth',7,T('হেবার পদ্ধতি: উচ্চ চাপ, প্রায় ৪৫০°C আর লোহা প্রভাবকে নাইট্রোজেন ও হাইড্রোজেন যুক্ত হয়ে অ্যামোনিয়া হয়। বিক্রিয়াটি উভমুখী।','Haber process: at high pressure, about 450°C and with an iron catalyst, N₂ and H₂ form ammonia. It is reversible.'),T('ঝাঁঝালো গন্ধের অ্যামোনিয়া গ্যাস তৈরি হয়।','Pungent ammonia gas forms.'),'⇌');
  if(y.f==='S')return yes(['H2(g)','S(s)'],['H2S(g)'],'synth',7,T('উত্তপ্ত সালফারের ওপর হাইড্রোজেন পাঠালে হাইড্রোজেন সালফাইড হয়।','Hydrogen over hot sulfur gives hydrogen sulfide.'),T('পচা ডিমের মতো গন্ধ।','A rotten-egg smell.'));
 }
 // reducing a metal oxide with H2, C or CO
 if(['H2','C','CO'].includes(x.f)&&L('oxide')){
  const m=y.c.sym;if(!ACT.includes(m))return null;
  const limit=x.f==='H2'?rank('Fe'):rank('Zn');
  if(rank(m)<limit)return no(T(`${m} খুব সক্রিয় ধাতু। এর অক্সাইড ${P(x.f)} দিয়ে বিজারিত হয় না; তড়িৎ বিশ্লেষণ লাগে।`,`${m} is too reactive: its oxide is not reduced by ${P(x.f)}; electrolysis is needed.`));
  const by=x.f==='H2'?'H2O(g)':'CO2(g)';
  return yes([tag(y),x.f==='C'?'C(s)':x.f+'(g)'],[m+(m==='Hg'?'(l)':'(s)'),by],'reduce',10,
   T(`${P(x.f)} অক্সাইড থেকে অক্সিজেন সরিয়ে নেয় (বিজারক)। ${P(y.f)} বিজারিত হয়ে ${m} ধাতু হয়, ${P(x.f)} জারিত হয়ে ${P(by.replace(/\(.*/,''))} হয়।`,`${P(x.f)} removes oxygen from the oxide (reducing agent): ${P(y.f)} is reduced to ${m}, and ${P(x.f)} is oxidised to ${P(by.replace(/\(.*/,''))}.`),
   T(`${solidLook(y.f)[1]} ${P(y.f)} উত্তাপে ${solidLook(m)[1]} ${m} এ পরিণত হয়${x.f==='H2'?'; নলের ঠান্ডা অংশে পানির ফোঁটা জমে':''}।`,`The ${solidLook(y.f)[2]} ${P(y.f)} turns into ${solidLook(m)[2]} ${m}${x.f==='H2'?'; water condenses in the cool part of the tube':''}.`));
 }
 // metal + oxide of a less reactive metal (thermite)
 if(K('metal')&&L('oxide')&&ACT.includes(y.c.sym)){
  if(rank(x.m)>=rank(y.c.sym))return no(T(`${x.m} সক্রিয়তা সিরিজে ${y.c.sym} এর উপরে নয়, তাই ${P(y.f)} থেকে অক্সিজেন নিতে পারে না।`,`${x.m} is not above ${y.c.sym}, so it cannot take oxygen from ${P(y.f)}.`));
  const o=salt(CAT[x.m],AN.O);
  return yes([tag(x),tag(y)],[o+'(s)',y.c.sym+'(s)'],'displace',7,T(`বেশি সক্রিয় ${x.m} কম সক্রিয় ${y.c.sym} এর অক্সাইড থেকে অক্সিজেন কেড়ে নেয়।`,`The more reactive ${x.m} takes oxygen from the oxide of the less reactive ${y.c.sym}.`),
   x.m==='Al'&&y.c.sym==='Fe'?T('থার্মিট বিক্রিয়া: প্রচণ্ড তাপে গলিত লোহা তৈরি হয় (রেললাইন জোড়া দিতে ব্যবহৃত)।','Thermite: so hot that molten iron forms (used to weld rails).'):T('গরম করলে তীব্র বিক্রিয়ায় তাপ ও আলো বের হয়।','On heating it reacts vigorously with heat and light.'));
 }
 if(K('metal')&&y.f==='S'){
  const s=salt(CAT[x.m],AN.S);
  return yes([tag(x),'S(s)'],[s+'(s)'],'synth',7,T(`${x.m} আর সালফার উত্তাপে সরাসরি যুক্ত হয়ে ${P(s)} হয়।`,`${x.m} and sulfur combine on heating to form ${P(s)}.`),T(`মিশ্রণ লাল আভায় জ্বলে, ${solidLook(s)[1]} কঠিন তৈরি হয়।`,`The mixture glows and a ${solidLook(s)[2]} solid forms.`));
 }
 // metal + salt solution: displacement by the reactivity series
 if(K('metal')&&L('salt')&&ACT.includes(y.c.sym)){
  if(['K','Na','Li','Ca'].includes(x.m))return no(T(`${x.m} লবণের দ্রবণে দিলে আগে পানির সাথেই বিক্রিয়া করে H₂ দেয়, ${y.c.sym} প্রতিস্থাপন করে না।`,`${x.m} reacts with the water first, giving H₂, rather than displacing ${y.c.sym}.`),{try:[x.m+' + H2O']});
  if(sol(y.c,y.a)==='n')return no(T(`${P(y.f)} পানিতে অদ্রবণীয়, তাই দ্রবণে ${ionText(y.c)} আয়ন মুক্ত নেই; প্রতিস্থাপন হয় না।`,`${P(y.f)} is insoluble, so there are no free ${ionText(y.c)} ions to displace.`));
  if(x.m===y.c.sym)return no(T(`${x.m} আর ${P(y.f)} এর ধাতু একই, তাই নতুন কিছু তৈরি হয় না।`,`The metal is the same, so nothing new forms.`));
  if(rank(x.m)>rank(y.c.sym))return no(T(`${x.m} সক্রিয়তা সিরিজে ${y.c.sym} এর নিচে, তাই ${y.c.sym} কে সরাতে পারে না। কোনো বিক্রিয়া হয় না।`,`${x.m} is below ${y.c.sym} in the reactivity series, so it cannot displace it. No reaction.`));
  const c=CAT[x.m],s=salt(c,y.a);
  return yes([tag(x),tag(y)],[ptag(c,y.a),y.c.sym+(y.c.sym==='Hg'?'(l)':'(s)')],'displace',7,
   T(`${x.m} সক্রিয়তা সিরিজে ${y.c.sym} এর উপরে। ${x.m} পরমাণু ইলেকট্রন দিয়ে ${ionText(c)} হয়, ${ionText(y.c)} সেই ইলেকট্রন নিয়ে ${y.c.sym} ধাতু হয়ে জমা হয়।`,`${x.m} is above ${y.c.sym}: ${x.m} atoms give electrons and become ${ionText(c)}, while ${ionText(y.c)} takes them and deposits as ${y.c.sym}.`),
   join(colourChange(solnLook(y.c),solnLook(c)),T(`${x.m} এর গায়ে ${solidLook(y.c.sym)[1]} ${y.c.sym} এর আস্তরণ পড়ে।`,`A ${solidLook(y.c.sym)[2]} coat of ${y.c.sym} forms on the ${x.m}.`)));
 }
 if(K('metal')&&L('metal'))return no(T('দুটি ধাতু মেশালে সংকর ধাতু হতে পারে, কিন্তু রাসায়নিক বিক্রিয়ায় নতুন যৌগ তৈরি হয় না।','Two metals can be melted into an alloy, but no new compound forms.'));
 if(K('metal')&&L('base'))return unknown(T('Zn বা Al এর মতো উভধর্মী ধাতু গাঢ় ক্ষারের সাথে বিক্রিয়া করে; এই হিসাব Bondhu এখনো করে না।','Amphoteric metals such as Zn or Al react with strong alkali; not covered yet.'));
 // two ionic compounds in water: swap partners
 if(K('salt','base')&&L('salt','base')&&x.c.sym!=='H'&&y.c.sym!=='H'){
  if(x.kind==='base'&&y.kind==='base')return no(T(`${P(x.f)} আর ${P(y.f)} দুটিই ক্ষারক, একে অপরের সাথে বিক্রিয়া করে না।`,`Both are bases; they do not react with each other.`));
  if(sol(x.c,x.a)==='n'||sol(y.c,y.a)==='n')return no(T(`${sol(x.c,x.a)==='n'?P(x.f):P(y.f)} পানিতে অদ্রবণীয়, তাই আয়ন অদলবদলের সুযোগ নেই। কোনো বিক্রিয়া হয় না।`,`${sol(x.c,x.a)==='n'?P(x.f):P(y.f)} is insoluble, so the ions cannot swap. No reaction.`));
  if(x.c.k===y.c.k)return no(commonIon(x,y,x.c));
  if(x.a.sym===y.a.sym)return no(commonIon(x,y,x.a));
  if(x.c.sym==='NH4'&&y.a.sym==='OH'){
   const s=salt(y.c,x.a);
   return yes([tag(x),tag(y)],[ptag(y.c,x.a),'NH3(g)','H2O(l)'],'gas',9,T(`ক্ষারের OH⁻ অ্যামোনিয়াম আয়ন (NH₄⁺) থেকে H⁺ কেড়ে নেয়, ফলে NH₃ গ্যাস আর পানি হয়।`,`OH⁻ from the alkali takes H⁺ from NH₄⁺, releasing NH₃ gas and water.`),
    T('গরম করলে ঝাঁঝালো গন্ধের অ্যামোনিয়া বের হয়, ভেজা লাল লিটমাস নীল হয়। অ্যামোনিয়াম লবণ শনাক্তের পরীক্ষা এটি।','On warming, pungent ammonia comes off and turns damp red litmus blue: the test for ammonium salts.'));
  }
  const p1=salt(x.c,y.a),p2=salt(y.c,x.a);
  if(!p1||!p2)return null;
  const s1=sol(x.c,y.a),s2=sol(y.c,x.a);
  if(s1==='y'&&s2==='y')return no(T(`${P(x.f)} আর ${P(y.f)} মেশালে সব আয়ন দ্রবণেই থেকে যায়; কোনো অধঃক্ষেপ, গ্যাস বা পানি তৈরি হয় না। তাই কোনো বিক্রিয়া হয় না।`,`All the ions stay in solution: no precipitate, gas or water forms, so there is no reaction.`));
  const ppt=s1!=='y'?p1:p2,pc=s1!=='y'?x.c:y.c,pa=s1!=='y'?y.a:x.a;
  return yes([tag(x),tag(y)],[p1+(s1==='y'?'(aq)':'(s)'),p2+(s2==='y'?'(aq)':'(s)')],'ppt',7,
   T(`দুই দ্রবণের আয়ন অদলবদল হয়। ${ionText(pc)} আর ${ionText(pa)} মিলে ${P(ppt)} হয়, যা পানিতে ${sol(pc,pa)==='s'?'খুব কম দ্রবণীয়':'অদ্রবণীয়'}। তাই এটি কঠিন অধঃক্ষেপ হয়ে নিচে জমে।`,
     `The ions swap: ${ionText(pc)} and ${ionText(pa)} form ${P(ppt)}, which is ${sol(pc,pa)==='s'?'only slightly soluble':'insoluble'}, so it settles as a solid.`),
   join(pptSeen(ppt),colourChange(SOLN[x.c.k]?solnLook(x.c):SOLN[y.c.k]?solnLook(y.c):CLEAR,s1==='y'&&SOLN[x.c.k]?solnLook(x.c):s2==='y'&&SOLN[y.c.k]?solnLook(y.c):CLEAR)));
 }
 return null;
}
// One substance alone: decomposition and electrolysis.
function single(x){
 const heat=(ps,reason,seen,type='decomp',ch=7)=>yes([tag(x).replace('(aq)','(s)')],ps,type,ch,reason,seen);
 if(x.kind==='water')return yes(['H2O(l)'],['H2(g)','O2(g)'],'electro',8,T('সামান্য এসিড মেশানো পানিতে বিদ্যুৎ চালালে পানি ভেঙে ক্যাথোডে H₂ আর অ্যানোডে O₂ হয়, আয়তনে ২:১।','Passing a current through slightly acidified water splits it: H₂ at the cathode, O₂ at the anode, 2:1 by volume.'),T('দুই তড়িৎদ্বারে বুদবুদ ওঠে; হাইড্রোজেনের নলে গ্যাস দ্বিগুণ।','Bubbles form at both electrodes; twice as much gas collects over the cathode.'));
 if(x.kind==='peroxide')return yes(['H2O2(aq)'],['H2O(l)','O2(g)'],'decomp',7,T('হাইড্রোজেন পারঅক্সাইড নিজে নিজেই ধীরে ভাঙে; MnO₂ প্রভাবক দিলে দ্রুত পানি আর অক্সিজেন হয়। এতে O একই সাথে জারিত ও বিজারিত হয়।','Hydrogen peroxide breaks down slowly, fast with an MnO₂ catalyst, into water and oxygen. Oxygen is both oxidised and reduced.'),T('দ্রুত বুদবুদ ওঠে; শিখাহীন জ্বলন্ত কাঠি আবার জ্বলে ওঠে (O₂ এর পরীক্ষা)।','Rapid bubbling; a glowing splint relights (test for O₂).'));
 if(x.f==='NH4Cl')return yes(['NH4Cl(s)'],['NH3(g)','HCl(g)'],'decomp',7,T('উত্তাপে অ্যামোনিয়াম ক্লোরাইড ভেঙে অ্যামোনিয়া আর হাইড্রোজেন ক্লোরাইড গ্যাস হয়; ঠান্ডায় আবার যুক্ত হয় (উভমুখী)।','On heating NH₄Cl splits into NH₃ and HCl, which recombine on cooling (reversible).'),T('নলের ঠান্ডা অংশে আবার সাদা কঠিন জমে।','White solid reappears in the cool part of the tube.'),'⇌');
 if(x.f==='NaCl')return yes(['NaCl(l)'],['Na(l)','Cl2(g)'],'electro',8,T('গলিত NaCl এ বিদ্যুৎ চালালে ক্যাথোডে Na⁺ ইলেকট্রন নিয়ে সোডিয়াম ধাতু আর অ্যানোডে Cl⁻ ইলেকট্রন দিয়ে ক্লোরিন গ্যাস হয়। একা গরম করলে NaCl ভাঙে না।','Electrolysis of molten NaCl: Na⁺ gains electrons at the cathode, Cl⁻ loses them at the anode. Heating alone does not split NaCl.'),T('অ্যানোডে হলদে-সবুজ ক্লোরিন গ্যাস।','Yellow-green chlorine at the anode.'));
 if(!x.c)return unknown(x.kind==='metal'||x.kind==='element'||x.kind==='fuel'
  ?T(`একা ${P(x.f)} থেকে নতুন কিছু তৈরি হয় না। সাথে আরেকটি বিক্রিয়ক লেখো, যেমন ${x.kind==='fuel'?'O2':x.kind==='metal'?'HCl বা O2':'O2'}।`,`${P(x.f)} alone does not react. Add a second reactant such as ${x.kind==='metal'?'HCl or O2':'O2'}.`)
  :T(`শুধু ${P(x.f)} দিয়ে কী হয় তা Bondhu-র যাচাই করা তালিকায় নেই।`,`What ${P(x.f)} does alone is not in Bondhu's checked list.`));
 if(x.kind==='acid')return unknown(T(`একা ${P(x.f)} পানিতে H⁺ আর ${ionText(x.a)} আয়ন দেয়, নতুন পদার্থ নয়। সাথে ধাতু, ক্ষারক বা কার্বনেট লেখো।`,`${P(x.f)} alone just ionises in water. Add a metal, base or carbonate.`));
 const m=x.c.sym,a=x.a.sym;
 if(a==='CO3'){
  if(GROUP1.includes(m))return no(T(`${P(x.f)} সাধারণ উত্তাপে ভাঙে না (গ্রুপ ১ ধাতুর কার্বনেট তাপে স্থিতিশীল)।`,`${P(x.f)} does not decompose on ordinary heating (group 1 carbonates are stable).`));
  const o=salt(x.c,AN.O);
  return heat([o+'(s)','CO2(g)'],T(`তাপ দিলে ${P(x.f)} ভেঙে ${P(o)} আর কার্বন ডাইঅক্সাইড হয়। একটি পদার্থ থেকে দুটি, তাই বিয়োজন।`,`Heated, ${P(x.f)} breaks down into ${P(o)} and CO₂: one substance gives two, so it is decomposition.`),
   join(solidLook(x.f)!==solidLook(o)?T(`${solidLook(x.f)[1]} কঠিন ${solidLook(o)[1]} হয়ে যায়।`,`The ${solidLook(x.f)[2]} solid turns ${solidLook(o)[2]}.`):T('',''),T('বের হওয়া গ্যাস চুনের পানি ঘোলা করে।','The gas turns limewater milky.')));
 }
 if(a==='HCO3'){
  const c=salt(x.c,AN.CO3);
  return heat([c+'(s)','H2O(g)','CO2(g)'],T(`উত্তাপে ${P(x.f)} ভেঙে ${P(c)}, জলীয় বাষ্প আর CO₂ হয়। কেকের বেকিং সোডা এভাবেই ফোলায়।`,`Heated, ${P(x.f)} gives ${P(c)}, steam and CO₂: this is how baking soda raises a cake.`),T('বের হওয়া CO₂ চুনের পানি ঘোলা করে, নলে পানির ফোঁটা জমে।','The CO₂ turns limewater milky and water condenses in the tube.'));
 }
 if(a==='ClO3'){
  const s=salt(x.c,AN.Cl);
  return heat([s+'(s)','O2(g)'],T(`উত্তাপে ${P(x.f)} ভেঙে ${P(s)} আর অক্সিজেন হয়; MnO₂ প্রভাবক দিলে দ্রুত হয়। ল্যাবে O₂ তৈরির পদ্ধতি।`,`Heated (faster with MnO₂ catalyst), ${P(x.f)} gives ${P(s)} and oxygen: the lab preparation of O₂.`),T('শিখাহীন জ্বলন্ত কাঠি আবার জ্বলে ওঠে।','A glowing splint relights.'));
 }
 if(a==='NO3'){
  if(['Na','K','Li'].includes(m)){const s=salt(x.c,AN.NO2);return heat([s+'(s)','O2(g)'],T(`উত্তাপে ${P(x.f)} ভেঙে ${P(s)} (নাইট্রাইট) আর অক্সিজেন হয়।`,`Heated, ${P(x.f)} gives the nitrite ${P(s)} and oxygen.`),T('শিখাহীন জ্বলন্ত কাঠি আবার জ্বলে ওঠে।','A glowing splint relights.'))}
  if(['NH4','Ag','Hg','Au'].includes(m))return unknown(T(`${P(x.f)} এর বিয়োজন অন্যরকম; এটি Bondhu-র তালিকায় নেই।`,`${P(x.f)} decomposes differently; not covered.`));
  const o=salt(x.c,AN.O);
  return heat([o+'(s)','NO2(g)','O2(g)'],T(`উত্তাপে ${P(x.f)} ভেঙে ${P(o)}, নাইট্রোজেন ডাইঅক্সাইড আর অক্সিজেন হয়।`,`Heated, ${P(x.f)} gives ${P(o)}, nitrogen dioxide and oxygen.`),T(`বাদামি রঙের NO₂ গ্যাস বের হয়, অবশেষ ${solidLook(o)[1]}।`,`Brown NO₂ fumes come off; the residue is ${solidLook(o)[2]}.`));
 }
 if(a==='OH'){
  if(GROUP1.includes(m)||m==='Ba')return no(T(`${P(x.f)} তাপে স্থিতিশীল, সহজে ভাঙে না।`,`${P(x.f)} is stable to heat.`));
  const o=salt(x.c,AN.O);
  return heat([o+'(s)','H2O(g)'],T(`উত্তাপে ${P(x.f)} পানি হারিয়ে ${P(o)} হয়।`,`Heated, ${P(x.f)} loses water to become ${P(o)}.`),T(`${solidLook(x.f)[1]} কঠিন ${solidLook(o)[1]} হয়, জলীয় বাষ্প বের হয়।`,`The ${solidLook(x.f)[2]} solid turns ${solidLook(o)[2]} as steam comes off.`));
 }
 if(a==='O'&&['Hg','Ag'].includes(m))return heat([m+(m==='Hg'?'(l)':'(s)'),'O2(g)'],T(`${P(x.f)} উত্তাপে ভেঙে ${m} ধাতু আর অক্সিজেন দেয় (কম সক্রিয় ধাতুর অক্সাইড)।`,`Heated, ${P(x.f)} gives ${m} and oxygen (oxide of an unreactive metal).`),T(m==='Hg'?'লাল গুঁড়া থেকে রুপালি পারদের ফোঁটা জমে, O₂ বের হয়।':'কালচে গুঁড়া রুপালি হয়ে যায়।',m==='Hg'?'Silvery mercury drops form from the red powder.':'The dark powder turns silvery.'));
 if(a==='O')return no(T(`${P(x.f)} সাধারণ উত্তাপে ভাঙে না।`,`${P(x.f)} does not break down on ordinary heating.`));
 return unknown(T(`শুধু ${P(x.f)} দিয়ে কী হয় তা Bondhu-র যাচাই করা তালিকায় নেই। সাথে আরেকটি বিক্রিয়ক লেখো।`,`${P(x.f)} alone is not in Bondhu's checked list. Add a second reactant.`));
}
// Left side only (or "A + B ->"): the reactants, or null when products were typed.
function reactantsOf(raw){
 const input=normalize(String(raw||'').slice(0,240)).replace(/[?？]+$/,'');
 const sides=input.split(/[→⇌]/);
 if(sides.length>2||sides.length===2&&sides[1].replace(/\?/g,''))return null;
 const left=sides[0];if(!left)return null;
 return splitSide(left).filter(Boolean);
}
function predictCore(raw){
 const toks=reactantsOf(raw);if(!toks)return null;
 let list;
 try{list=toks.map(t=>identify(species(t,true)))}catch{return {ok:false,bad:true,list:[],reason:T('সূত্রটি চেনা যায়নি। প্রতিটি পদার্থের সূত্র পরীক্ষা করো (যেমন h2so4, zn, cuso4)।','A formula was not recognised. Check each one (e.g. h2so4, zn, cuso4).')}}
 const done=r=>({...r,list});
 if(list.some(x=>x.kind==='ion'))return done(unknown(T('আয়নিক সমীকরণ হলে দুই পাশই লেখো, যেমন Zn + Cu^2+ -> Zn^2+ + Cu।','For ions, type both sides, e.g. Zn + Cu^2+ -> Zn^2+ + Cu.')));
 if(list.length>2)return done(unknown(T('তিন বা বেশি বিক্রিয়কের বিক্রিয়া Bondhu এখনো অনুমান করে না। দুটি বিক্রিয়ক লেখো, বা পুরো সমীকরণ লেখো।','Bondhu predicts from one or two reactants. Type two, or the whole equation.')));
 if(list.length===2&&list[0].k===list[1].k)return done(no(T('একই পদার্থ দুবার লেখা হয়েছে; নিজের সাথে কোনো বিক্রিয়া হয় না।','The same substance twice does not react.')));
 const r=list.length===1?single(list[0]):rule(list[0],list[1])||rule(list[1],list[0]);
 if(r?.ok&&list.length===2){
  const [left,arrow,right]=r.eq.split(/ (->|⇌) /),at=t=>{const f=t.replace(/\((?:aq|s|l|g)\)$/,'');const i=list.findIndex(x=>x.f===f);return i<0?9:i};
  r.eq=left.split(' + ').sort((a,b)=>at(a)-at(b)).join(' + ')+' '+arrow+' '+right;
 }
 return done(r||unknown(T('এই বিক্রিয়কগুলোর বিক্রিয়া Bondhu-র যাচাই করা তালিকায় এখনো নেই। ভুল উত্তর দেওয়ার চেয়ে আমরা সেটা স্পষ্ট বলি।','This combination is not in Bondhu\'s checked list yet, and Bondhu would rather say so than guess.')));
}
const PARTNERS=['HCl','H2SO4','NaOH','O2','H2O','Zn','Mg','Fe','CuSO4','AgNO3','BaCl2','Na2CO3','Ca(OH)2','CO2','H2','C','Cl2'];
// Nearby reactions that the same rules do cover: ways to make a salt first, then partners for each reactant.
function suggest(list){
 const out=[],seen=new Set();
 const add=(text,need)=>{
  if(out.length>=6||seen.has(text))return;seen.add(text);
  const r=predictCore(text);if(!r?.ok||need&&!r.eq.includes(need))return;
  try{const m=parse(r.eq);const id=m.eq.split(/[→⇌]/).map(s=>s.split(' + ').map(t=>t.trim().replace(/^\d+/,'')).sort().join('+')).join('>');if(!out.some(o=>o.id===id))out.push({text,eq:m.eq,type:r.type,id})}catch{}
 };
 for(const x of list)if(x.c&&x.a&&x.c.sym!=='H'&&ACT.includes(x.c.sym)){
  const acid=salt(CAT.H,x.a);
  if(acid)for(const r of [x.c.k==='Fe3'?null:x.c.sym,salt(x.c,AN.O),salt(x.c,AN.CO3),salt(x.c,AN.OH)])if(r)add(r+' + '+acid,x.f);
 }
 for(const x of list){
  const start=out.length;
  for(const p of PARTNERS){if(out.length-start>=3)break;add(x.f+' + '+p)}
  add(x.f);
 }
 return out.slice(0,6);
}
function predict(raw){
 const r=predictCore(raw);
 if(!r||r.ok)return r;
 const extra=(r.try||[]).map(t=>{const p=predictCore(t);try{return p?.ok?{text:t,eq:parse(p.eq).eq,type:p.type}:null}catch{return null}}).filter(Boolean);
 let suggestions=[...extra,...suggest(r.list)].slice(0,6);
 if(!suggestions.length)suggestions=['Zn + H2SO4','NaOH + HCl','AgNO3 + NaCl','CH4 + O2'].map(t=>({text:t,eq:parse(predictCore(t).eq).eq,type:predictCore(t).type}));
 return {...r,suggestions};
}
const colors={Zn:'#455ea9',Cu:'#ae511c',H:'#08776c',O:'#bf3948',C:'#35404a',N:'#225bb0',S:'#986702',Cl:'#287529',Fe:'#804a30'};
function layout(side){
 const groups=[],atoms=[];
 for(const t of side)for(let i=0;i<t.n;i++)groups.push(t);
 const cols=Math.min(4,Math.ceil(Math.sqrt(groups.length*1.6))),rows=Math.ceil(groups.length/cols);
 let bg='';
 groups.forEach((t,i)=>{
  const row=Math.floor(i/cols),w=600/Math.min(cols,groups.length-row*cols),h=300/rows,x=w*(i%cols),y=row*h;
  const n=Math.ceil(Math.sqrt(t.atoms.length*w/(h*.8))),m=Math.ceil(t.atoms.length/n);
  const step=Math.min(w/(n+.6),h*.72/m,52);
  t.atoms.forEach((e,j)=>atoms.push({e,x:x+w/2+((j%n)-(Math.min(n,t.atoms.length-Math.floor(j/n)*n)-1)/2)*step,y:y+h*.39+(Math.floor(j/n)-(m-1)/2)*step,r:step*.44}));
  bg+='<rect x="'+(x+3)+'" y="'+(y+3)+'" width="'+(w-6)+'" height="'+(h-6)+'" rx="14" fill="#edf6f3"/><text x="'+(x+w/2)+'" y="'+(y+h*.91)+'" font-size="'+Math.min(19,h*.18,w*1.35/t.label.length)+'" fill="#204641">'+t.label+'</text>';
 });
 return {atoms,bg};
}
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const mix=(a,b,t)=>'#'+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-t)+parseInt(b.slice(i,i+2),16)*t).toString(16).padStart(2,'0')).join('');
const rnd=i=>{const x=Math.sin(i*12.9898+4.1)*43758.5453;return x-Math.floor(x)};
function fmtOx(v){
 if(v==null)return '?';
 if(Math.abs(v-Math.round(v))<1e-9)return sign(Math.round(v));
 for(let d=2;d<=12;d++)if(Math.abs(v*d-Math.round(v*d))<1e-9)return sign(Math.round(v*d))+'/'+d;
 return v.toFixed(2);
}
function ionColour(t){
 if(t.state!=='aq')return null;
 if(t.charge>0&&new Set(t.atoms).size===1)return SOLN[t.f==='Fe'&&t.charge===3?'Fe3':t.f]||null;
 const ion=!t.charge&&IONIC.get(keyOf(t.atoms));
 return ion?SOLN[ion.c.k]||SOLN[ion.a.sym]||null:SOLN[t.f]||null;
}
// A simple picture of what is seen in the beaker or tube, from the balanced equation's states.
// Illustrative only: colours from the school tables, not a measurement.
function scene(model,tr){
 const {L,R}=model;
 const metal=t=>new Set(t.atoms).size===1&&METALS.has(t.atoms[0]);
 const wet=L.some(t=>t.state==='aq'||t.state==='l'&&t.f==='H2O');
 const gases=R.filter(t=>t.state==='g'||!t.state&&GASES.has(t.f));
 const solidIn=L.filter(t=>t.state==='s'),solidOut=R.filter(t=>t.state==='s'||t.state==='l'&&t.f!=='H2O');
 const look=t=>solidLook(t.f);
 const before=(L.map(ionColour).find(Boolean)||CLEAR)[0],after=(R.map(ionColour).find(Boolean)||CLEAR)[0];
 const strip=wet&&solidIn.find(metal),powder=wet&&solidIn.find(t=>!metal(t));
 const deposit=strip&&solidOut.find(metal);
 const ppt=wet?solidOut.filter(t=>t!==deposit):[];
 const pc=ppt[0]?look(ppt[0])[0]:'#ffffff';
 const gasCol=gases.map(t=>GASCOL[t.f]?.[0]).find(Boolean);
 const fire=!wet;
 let s='';
 const notes=[];
 if(wet){
  s+=`<rect class="bkliq" x="72" y="92" width="176" height="122" rx="10" fill="${before}"/>`;
  if(powder)s+=`<ellipse class="bkpow" cx="160" cy="208" rx="44" ry="7" fill="${look(powder)[0]}" stroke="#0002"/>`;
  if(strip)s+=`<rect class="bkstrip" x="150" y="40" width="20" height="150" rx="3" fill="${look(strip)[0]}" stroke="#0003"/>`+(deposit?`<rect class="bkcoat" x="149" y="110" width="22" height="80" rx="3" fill="${look(deposit)[0]}" opacity="0"/>`:'');
  if(ppt.length){
   s+=`<ellipse class="bkpl" cx="160" cy="209" rx="78" ry="7" fill="${pc}" stroke="#0002" opacity="0"/>`;
   for(let i=0;i<26;i++)s+=`<circle class="bkp" r="${2.4+rnd(i)*1.8}" fill="${pc}" stroke="#0003" stroke-width=".6" opacity="0"/>`;
   notes.push(`${ppt[0].label} ↓ ${tr(look(ppt[0])[1]+' অধঃক্ষেপ',look(ppt[0])[2]+' precipitate')}`);
  }
  s+=`<path d="M68 40 V206 Q68 218 80 218 H240 Q252 218 252 206 V40" fill="none" stroke="#5d7f7c" stroke-width="3"/><path d="M60 40 H76 M244 40 H260" stroke="#5d7f7c" stroke-width="3"/>`;
 }else{
  const solid=solidIn[0]||solidOut[0];
  if(solid){
   s+=`<path d="M108 118 H212 L198 176 H122 Z" fill="#eef3f2" stroke="#5d7f7c" stroke-width="3"/><path class="bksol" d="M117 150 Q160 134 203 150 L198 172 H122 Z" fill="${look(solidIn[0]||solidOut[0])[0]}"/>`;
  }else{
   s+=`<rect class="bkjar" x="112" y="52" width="96" height="140" rx="10" fill="${GASCOL[L.find(t=>GASCOL[t.f])?.f]?.[0]||'#eef6f8'}" stroke="#5d7f7c" stroke-width="3"/><circle class="bkflash" cx="160" cy="120" r="38" fill="#ffd34d" opacity="0"/>`;
  }
  if(fire)s+=`<g class="bkflame"><path d="M160 232 C140 214 150 202 160 186 C170 202 180 214 160 232Z" fill="#f59e0b"/><path d="M160 230 C152 220 156 212 160 204 C164 212 168 220 160 230Z" fill="#fde68a"/></g><rect x="146" y="230" width="28" height="8" rx="2" fill="#5d7f7c"/>`;
 }
 if(gases.length){
  for(let i=0;i<16;i++)s+=`<circle class="bkb" r="${2.5+rnd(i+7)*3}" fill="${gasCol||'#ffffff'}" fill-opacity="${gasCol?.8:.55}" stroke="${gasCol||'#7aa7b4'}" opacity="0"/>`;
  notes.unshift(gases.map(t=>t.label.replace(/\(g\)$/,'')).join(', ')+' ↑ '+tr('গ্যাস','gas'));
 }
 if(deposit)notes.push(tr(`${deposit.label.replace(/\(s\)$/,'')} এর ${look(deposit)[1]} আস্তরণ`,`${look(deposit)[2]} coat of ${deposit.label.replace(/\(s\)$/,'')}`));
 if(wet&&before!==after)notes.push(tr('দ্রবণের রং বদলায়','solution changes colour'));
 s+=`<text class="bknote" x="160" y="16" font-size="12.5" fill="#204641" opacity="0">${esc(notes.join(' · '))}</text>`;
 const hasNotes=notes.length>0;
 function update(svg,p){
  const q=c=>svg.querySelectorAll(c),one=c=>svg.querySelector(c);
  one('.bkliq')?.setAttribute('fill',mix(before,after,p));
  one('.bkcoat')?.setAttribute('opacity',p);
  if(strip&&!R.some(t=>t.f===strip.f))one('.bkstrip')?.setAttribute('height',150-45*p);
  if(powder&&!R.some(t=>t.f===powder.f))one('.bkpow')?.setAttribute('opacity',1-p);
  one('.bkpl')?.setAttribute('opacity',Math.min(1,p*1.3));
  q('.bkp').forEach((c,i)=>{
   const x=82+rnd(i)*156,y0=100+rnd(i+50)*70,y1=204-rnd(i+9)*7,k=Math.min(1,p*1.4);
   c.setAttribute('cx',x);c.setAttribute('cy',y0+(y1-y0)*k);c.setAttribute('opacity',Math.min(1,p*4)*(p>=.95?.6:1));
  });
  const sol=solidIn[0]&&solidOut[0]?mix(look(solidIn[0])[0],look(solidOut[0])[0],p):null;
  if(sol)one('.bksol')?.setAttribute('fill',sol);
  else if(!solidIn.length)one('.bksol')?.setAttribute('opacity',p);
  else if(!solidOut.length)one('.bksol')?.setAttribute('opacity',1-p*.9);
  const jarTo=GASCOL[R.find(t=>GASCOL[t.f])?.f]?.[0];
  if(jarTo)one('.bkjar')?.setAttribute('fill',mix('#eef6f8',jarTo,p));
  one('.bkflash')?.setAttribute('opacity',Math.sin(Math.PI*p)*.7);
  q('.bkb').forEach((c,i)=>{
   const ph=(p*3+rnd(i))%1,live=p>.04;
   const x=strip?150+rnd(i+20)*20+(rnd(i+3)-.5)*30*ph:wet?86+rnd(i+20)*148:130+rnd(i+20)*60;
   const y=wet?206-ph*112:(solidIn[0]||solidOut[0]?140:120)-ph*110;
   c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('opacity',live?(p>=1?.45:.95)*(1-ph*.6):0);
  });
  if(hasNotes)one('.bknote').setAttribute('opacity',Math.min(1,p*2));
 }
 return {svg:s,update,empty:!s};
}
function mount(el,values,lang){
 const tr=(bn,en)=>lang==='en'?en:bn;
 const pick=a=>a?(lang==='en'?a[1]:a[0]):'';
 const root=document.createElement('div');root.className='rxlab';el.replaceChildren(root);
 const get=s=>root.querySelector(s);
 root.innerHTML=`<div class="rxhead"><strong>⚗ ${tr('বিক্রিয়া ল্যাব','Reaction lab')}</strong><select aria-label="Reaction">${presets.map((p,i)=>'<option value="'+i+'">'+tr(p[1],p[2])+'</option>').join('')}<option value="-1">${tr('নিজের সমীকরণ','Custom')}</option></select></div>
 <form><input aria-label="Equation" maxlength="240" required autocomplete="off" spellcheck="false"><button>${tr('সমতা করো','Balance')}</button></form>
 <small>${tr('পুরো সমীকরণ লেখো, অথবা শুধু বিক্রিয়ক: Bondhu উৎপাদ বলে দেবে। ছোট-বড় হাতের অক্ষর যেকোনো, আয়নের জন্য Cu^2+।','Type a full equation, or only the reactants and Bondhu finds the products. Any letter case; Cu^2+ for ions.')} zn + h2so4 · agno3 + nacl · ch4 + o2</small>
 <p role="alert"></p><div class="rxpredict" hidden></div><div class="rxresult"><h3></h3><div class="rxframe"><strong class="rxphase"></strong>
 <div class="rxviews"><figure class="rxbk"><svg class="rxbeaker" viewBox="0 0 320 240" role="img" aria-label="${tr('বিকারে যা দেখা যায়','What you see in the beaker')}" text-anchor="middle"></svg><figcaption>${tr('যা দেখা যায় (সরল চিত্র)','What you see (simplified)')}</figcaption></figure>
 <figure><svg viewBox="0 0 600 300" role="img" aria-label="Atom rearrangement" text-anchor="middle"><g class="rxleft"></g><g class="rxright"></g><g class="rxdots"></g></svg><figcaption>${tr('পরমাণুর পুনর্বিন্যাস','Atoms rearranging')}</figcaption></figure></div></div>
 <div class="rxrow"><button type="button" class="rxplay"></button><input type="range" min="0" max="1000" value="0" aria-label="Reaction progress"><button type="button" class="rxreset">↺</button></div>
 <div class="rxdelta"></div><div class="rxredox"></div>
 <div class="rxtable"></div>
 <small>${tr('চিত্রে পরমাণু গোনা ও পুনর্বিন্যাস দেখানো হয়েছে। আসল আণবিক গঠন, বিক্রিয়ার পথ, গতি বা বিক্রিয়া সম্ভব কি না তা বোঝায় না।','Atoms are grouped by formula. This does not predict feasibility, molecular geometry, mechanism or rate.')}</small></div>`;
 const select=get('select'),input=get('form input'),slider=get('[type=range]'),play=get('.rxplay'),card=get('.rxpredict');
 let raf=0,draw=()=>{},model;
 function pause(){cancelAnimationFrame(raf);raf=0;play.textContent='▶ '+tr('চালাও','Play')}
 function animate(){
  if(raf){pause();return}
  if(+slider.value===1000)slider.value=0;
  const start=performance.now()-Number(slider.value)*6;
  play.textContent='Ⅱ '+tr('বিরতি','Pause');
  function tick(now){
   if(!root.isConnected)return;
   slider.value=Math.min(1000,(now-start)/6);draw();
   if(+slider.value===1000)pause();else raf=requestAnimationFrame(tick);
  }
  raf=requestAnimationFrame(tick);
 }
 function renderCard(g,m){
  card.hidden=false;
  if(g.ok){
   const redox=m?.changes?.length;
   card.innerHTML=`<div class="rxcard"><div class="rxbadges"><span class="rxbadge">${esc(pick(TYPES[g.type]))}</span>${redox?`<span class="rxbadge rxbred">${tr('জারণ-বিজারণ','Redox')}</span>`:''}<span class="rxch">${tr('নবম-দশম রসায়ন · অধ্যায় '+bnNum(g.ch),'Class 9-10 Chemistry · Chapter '+g.ch)}: ${esc(pick(CHAPTERS[g.ch]))}</span></div>
    <p><b>${tr('কেন:','Why:')}</b> ${esc(pick(g.reason))}</p><p><b>${tr('যা দেখবে:','What you see:')}</b> ${esc(pick(g.observe))}</p>
    <small>${tr('Bondhu-র যাচাই করা স্কুল-নিয়ম (সক্রিয়তা সিরিজ, দ্রবণীয়তা সারণি, এসিড-ক্ষারক) থেকে; AI অনুমান নয়।','From Bondhu\'s checked school rules (reactivity series, solubility table, acids and bases), not an AI guess.')}</small></div>`;
   return;
  }
  const head=g.bad?tr('সূত্র চেনা যায়নি','Formula not recognised'):g.none?tr('কোনো বিক্রিয়া হয় না','No reaction'):tr('এটি এখনো Bondhu-র তালিকায় নেই','Not covered yet');
  const hint=g.making?`<p>${esc(tr(`তুমি হয়তো ${P(g.making.f)} তৈরির বিক্রিয়া খুঁজছিলে। নিচের যেকোনোটিতে চাপ দাও।`,`Perhaps you wanted a reaction that makes ${P(g.making.f)}. Tap one below.`))}</p>`:'';
  card.innerHTML=`<div class="rxcard ${g.none?'rxno':'rxwarn'}"><strong>${head}</strong><p>${esc(pick(g.reason))}</p>${hint}
   ${g.suggestions?.length?`<div class="rxsugg"><span>${tr('এগুলো চেষ্টা করো:','Try one of these:')}</span>${g.suggestions.map(s=>`<button type="button" data-r="${esc(s.text)}"><b>${esc(s.eq)}</b><i>${esc(pick(TYPES[s.type]))}</i></button>`).join('')}</div>`:''}</div>`;
 }
 function show(raw,auto=false){
  pause();input.value=raw;
  select.value=String(presets.findIndex(p=>p[0]===raw));
  get('.rxresult').hidden=true;card.hidden=true;card.replaceChildren();
  get('[role=alert]').textContent='';
  const guess=predict(raw);
  if(guess&&!guess.ok){renderCard(guess);return}
  try{model=parse(guess?guess.eq:raw,true)}catch{
   get('[role=alert]').textContent=tr('সমতা করা যায়নি। সূত্র, আয়নের চার্জ ও দুই পাশ পরীক্ষা করো। সর্বোচ্চ ১২০ পরমাণু।','Check both sides, symbols and charges. Use one balanceable equation of up to 120 atoms per side.');
   const left=normalize(String(raw)).split(/[→⇌]/)[0],g=left&&predict(left);
   if(g?.ok){try{renderCard({ok:false,none:false,reason:T('তোমার লেখা উৎপাদ দিয়ে সমতা হয় না। এই বিক্রিয়কগুলো থেকে Bondhu-র নিয়মে যা তৈরি হয়:','The products you typed do not balance. From these reactants Bondhu\'s rules give:'),suggestions:[{text:left,eq:parse(g.eq).eq,type:g.type}]})}catch{}}
   else if(g)renderCard(g);
   return;
  }
  get('.rxresult').hidden=false;
  if(guess)renderCard(guess,model);
  const {L,R,all,eq,delta,changes}=model;
  get('h3').textContent=eq;
  const a=layout(L),b=layout(R),end=b.atoms.slice();
  const dots=a.atoms.map(p=>({...p,to:end.splice(end.findIndex(t=>t.e===p.e),1)[0]}));
  get('.rxleft').innerHTML=a.bg;get('.rxright').innerHTML=b.bg;
  get('.rxdots').innerHTML=dots.map(({e})=>`<g><circle r="20" fill="${colors[e]||'#654595'}"/><text y="5" font-weight="bold" font-size="15" fill="white">${e}</text></g>`).join('');
  const nodes=get('.rxdots').children;
  const sc=scene(model,tr),beaker=get('.rxbeaker');beaker.innerHTML=sc.svg;
  const energy=get('.rxdelta');
  energy.textContent=Number.isFinite(delta)?'ΔH° = '+sign(+delta.toFixed(2))+' kJ · '+(delta<0?tr('তাপোৎপাদী','Exothermic'):delta>0?tr('তাপগ্রাহী','Endothermic'):'0')+' · '+tr('প্রদর্শিত সমীকরণের জন্য, ২৫°C','as balanced, 25°C'):tr('ΔH° নির্ণয়ে প্রয়োজনীয় সব তথ্য নেই।','ΔH° unavailable for these species or phases.');
  if(model.aq)energy.textContent+=tr(' · পাতলা দ্রবণে নেট আয়নিক হিসাব',' · dilute solution, net ionic estimate');
  const red=get('.rxredox');red.replaceChildren();
  if(!changes)red.textContent=tr('জারণ সংখ্যা নিশ্চিত নয়।','Oxidation states unavailable.');
  else{
   const mark=(t,e,left)=>{const v=t.states[e],c=changes.find(c=>c.e===e&&Math.abs((left?c.x:c.y)-v)<1e-9);return c?(c.y>c.x?'rxup':'rxdn'):''};
   const arrow=eq.includes('⇌')?'⇌':'→';
   const row=document.createElement('div');row.className='rxoxrow';
   row.innerHTML=`<span class="rxoxt">${tr('জারণ সংখ্যা','Oxidation numbers')}</span>`+[L,R].map((side,si)=>side.map(t=>`<span class="rxsp"><b>${esc(t.label)}</b>${[...new Set(t.atoms)].map(e=>`<i class="${mark(t,e,si===0)}">${e} ${fmtOx(t.states[e])}</i>`).join('')}</span>`).join('<em>+</em>')).join(`<em>${arrow}</em>`);
   red.append(row);
   if(!changes.length){const p=document.createElement('div');p.textContent=tr('কোনো মৌলের জারণ সংখ্যা বদলায়নি। এটি রেডক্স (জারণ-বিজারণ) বিক্রিয়া নয়।','No oxidation number changes. This is not a redox reaction.');red.append(p)}
   else{
    const DI=new Set(['H','O','N','Cl','Br','I','F']);
    for(const c of changes){
     const up=c.y>c.x,n=Math.round(c.count*Math.abs(c.x-c.y)*1000)/1000;
     const line=document.createElement('div');line.className=up?'rxloss':'rxgain';
     line.textContent=(up?tr('জারণ','Oxidation'):tr('বিজারণ','Reduction'))+' · '+c.e+' ('+fmtOx(c.x)+' → '+fmtOx(c.y)+') · '+n+' e⁻ '+(up?tr('ত্যাগ','lost'):tr('গ্রহণ','gained'));
     const q=c.x===0?c.y:c.y===0?c.x:null;
     if(q&&Number.isInteger(q)){
      const k=DI.has(c.e)?2:1,el=DI.has(c.e)?c.e+'₂':c.e,ion=(k>1?k:'')+c.e+sup(q),e=(k*Math.abs(q)>1?k*Math.abs(q):'')+'e⁻';
      const half=up?(c.x===0?`${el} → ${ion} + ${e}`:`${ion} → ${el} + ${e}`):(c.x===0?`${el} + ${e} → ${ion}`:`${ion} + ${e} → ${el}`);
      const h=document.createElement('code');h.textContent=half;line.append(' ',h);
     }
     red.append(line);
    }
    const agent=up=>[...new Set(changes.filter(c=>(c.y>c.x)===up).flatMap(c=>L.filter(t=>t.atoms.includes(c.e)&&Math.abs(t.states[c.e]-c.x)<1e-9).map(t=>t.label)))].join(', ');
    const ag=document.createElement('div');ag.className='rxagent';
    ag.innerHTML=`<span><b>${tr('বিজারক','Reducing agent')}:</b> ${esc(agent(true))} <small>${tr('নিজে জারিত হয়, অন্যকে ইলেকট্রন দেয়','is oxidised, gives electrons')}</small></span><span><b>${tr('জারক','Oxidising agent')}:</b> ${esc(agent(false))} <small>${tr('নিজে বিজারিত হয়, ইলেকট্রন নেয়','is reduced, takes electrons')}</small></span>`;
    red.append(ag);
    const track=document.createElement('div');track.className='rxtrack';track.innerHTML='<b>− e⁻</b><span>e⁻ →</span><b>+ e⁻</b>';red.append(track);
   }
  }
  const electron=red.querySelector('.rxtrack span');
  draw=()=>{
   const t=+slider.value/1000,u=Math.min(1,Math.max(0,(t-.12)/.76)),p=u*u*(3-2*u);
   get('.rxphase').textContent=p===0?tr('বিক্রিয়ক','Reactants'):p===1?tr('উৎপাদ','Products'):tr('পরমাণুর পুনর্বিন্যাস','Rearrangement');
   get('.rxleft').style.opacity=Math.max(0,1-p*4);get('.rxright').style.opacity=Math.max(0,4*p-3);
   dots.forEach((d,i)=>{
    const x=d.x+(d.to.x-d.x)*p,y=d.y+(d.to.y-d.y)*p+Math.sin(p*Math.PI)*(i%2?1:-1)*Math.min(28,d.y*.45,(300-d.y)*.45);
    nodes[i].setAttribute('transform','translate('+x+' '+y+') scale('+((1-p)*d.r+p*d.to.r)/20+')');
   });
   sc.update(beaker,p);
   if(electron)electron.style.left=(14+p*72)+'%';
  };
  const table=get('.rxtable');
  table.innerHTML=`<table><thead><tr><th>${tr('পদার্থ','Species')}</th><th>${tr('গলনাঙ্ক','Melting')} °C</th><th>${tr('স্ফুটনাঙ্ক','Boiling')} °C</th><th>ΔH°f<br>kJ/mol</th></tr></thead><tbody></tbody></table>`;
  for(const t of new Map(all.map(x=>[x.label,x])).values()){
   const row=table.querySelector('tbody').insertRow(),d=t.charge||t.state==='aq'?null:data[t.f];
   const cell=row.insertCell();
   if(d){const link=document.createElement('a');link.href='https://webbook.nist.gov/cgi/cbook.cgi?ID=C'+d[4]+'&Units=SI&Mask=7';link.target='_blank';link.rel='noopener noreferrer';link.textContent=t.label+' ↗';cell.append(link)}
   else cell.textContent=t.label;
   for(const v of [d?.[1],d?.[2],t.hf])row.insertCell().textContent=v??'—';
  }
  const note=document.createElement('small');
  note.textContent=tr('বিশুদ্ধ পদার্থ, প্রায় ১ atm। — মান নেই বা প্রযোজ্য নয়।','Pure substances near 1 atm. — unavailable or inapplicable.')+(all.some(t=>t.f==='CO2')?tr(' CO₂ সরাসরি গ্যাস হয় (−৭৮.৫°C)।',' CO₂ sublimes at −78.5°C.'):'');
  table.append(note);
  slider.value=0;draw();if(auto&&!matchMedia('(prefers-reduced-motion: reduce)').matches)animate();
 }
 play.onclick=animate;slider.oninput=()=>{pause();draw()};get('.rxreset').onclick=()=>{pause();slider.value=0;draw()};
 card.onclick=e=>{const b=e.target.closest('[data-r]');if(b)show(b.dataset.r,true)};
 select.onchange=()=>{if(+select.value<0){input.focus();input.select()}else show(presets[+select.value][0],true)};
 get('form').onsubmit=e=>{e.preventDefault();show(input.value,true)};
 const initial=values?.reaction;
 show(({water:presets[2][0],ammonia:presets[4][0],carbon:presets[5][0]})[initial]||initial||presets[0][0],!!initial&&!root.closest('details:not([open])'));
 return {root};
}
function match(text){
 const s=String(text||'');
 if(s.length>4000)return null;
 for(const line of s.split(/[\n;:।?]/)){
  if(!/[=→⇌]|->/.test(line))continue;
  const piece=line.match(/[A-Z0-9০-৯][a-zA-Z0-9০-৯₀-₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻^()+\s<=>→⇌-]*/g)||[];
  for(const p of piece){
   const clean=p.trim().replace(/^(?:Balance|Solve|Reaction|Equation)\s+/i,'').replace(/\s+(?:is|find|calculate|explain|what|which|and)\b.*/i,'');
   const candidate=clean.replace(/^.*?\b(?:for|of|equation|reaction|balance|explain|simulate|when|calculate)\s+(?=[0-9A-Z])/i,'');
   try{parse(candidate);return candidate}catch{}
  }
 }
 const norm=s.normalize('NFKC').toLowerCase();
 if(/caco3|calcium carbonate|ক্যালসিয়াম কার্বনেট/.test(norm)&&/hcl|hydrochloric|হাইড্রোক্লোরিক/.test(norm))return presets[15][0];
 if(/hbr\b/i.test(s)&&/water|পানি|H2O/i.test(s))return presets[16][0];
 if(/\bHI\b/.test(s)&&/water|পানি|H2O/i.test(s))return presets[17][0];
 const rules=[[0,/zn\s*\+\s*cuso4|zinc.{0,25}copper sulfate|জিংক.{0,18}কপার সালফেট/],[6,/methane combustion|combustion of methane|মিথেনের দহন|ch4\s*\+\s*o2/],[7,/electrolysis of water|পানির তড়িৎ বিশ্লেষণ/],[2,/formation of water|পানি গঠন|পানি তৈরি|h2\s*\+\s*o2/],[4,/haber process|ammonia synthesis|অ্যামোনিয়া সংশ্লেষণ/],[10,/hcl\s*\+\s*naoh/],[12,/decomposition of calcium carbonate|ক্যালসিয়াম কার্বনেটের বিয়োজন/]];
 if(/[→⇌=]|->/.test(s))return null;
 const found=rules.find(([,re])=>re.test(norm));return found?presets[found[0]][0]:null;
}
function properties(text,bn){
 const s=String(text||'').normalize('NFKC');
 if(!/melting|boiling|enthalpy|গলনাঙ্ক|স্ফুটনাঙ্ক|এনথালপি|ΔH/i.test(s))return '';
 const names={water:'H2O','পানি':'H2O',oxygen:'O2',hydrogen:'H2',nitrogen:'N2',ammonia:'NH3',methane:'CH4',copper:'Cu',zinc:'Zn',iron:'Fe','কার্বন ডাইঅক্সাইড':'CO2','carbon dioxide':'CO2','অক্সিজেন':'O2','হাইড্রোজেন':'H2','মিথেন':'CH4','অ্যামোনিয়া':'NH3'};
 const found=new Set((s.match(/[A-Z][A-Za-z0-9]*/g)||[]).filter(x=>Object.hasOwn(data,x)));
 for(const [name,f] of Object.entries(names))if(new RegExp(/^[a-z]/.test(name)?'\\b'+name+'\\b':name,'i').test(s))found.add(f);
 return [...found].map(f=>{
  const [ph,m,b,h,id]=data[f];
  const phase=f==='H2O'&&/steam|vapou?r|H2O\(g\)|জলীয় বাষ্প/i.test(s)?'g':ph;
  const temp=v=>v==null?'—':v+' °C';
  return `<div class="rxlab"><div class="rxdelta"><a href="https://webbook.nist.gov/cgi/cbook.cgi?ID=C${id}&Units=SI&Mask=7" target="_blank" rel="noopener noreferrer">${pretty(f)} (${phase}) ↗</a> · ${bn?'গলনাঙ্ক':'Melting'} ${temp(m)} · ${bn?'স্ফুটনাঙ্ক':'Boiling'} ${temp(b)} · ΔH°f (25 °C) ${h[phase]===undefined?'—':h[phase]+' kJ/mol'}${f==='CO2'?' · '+(bn?'ঊর্ধ্বপাতন':'Sublimation')+' −78.5 °C':''}</div><small>${bn?'বিশুদ্ধ পদার্থ, প্রায় ১ atm। — তথ্য নেই বা প্রযোজ্য নয়।':'Pure substance near 1 atm. — unavailable or inapplicable.'}</small></div>`;
 }).join('');
}
window.ReactionLab={parse,match,mount,presets,properties,predict,fixCase};
})();
