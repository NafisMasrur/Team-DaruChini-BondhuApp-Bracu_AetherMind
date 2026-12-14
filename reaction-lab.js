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
function species(raw){
 const m=raw.match(/^(\d{0,3})([A-Z(][A-Za-z0-9()]*?)(?:\^(\d?)([+-]))?(?:\((aq|g|s|l)\))?$/);
 check(m&&Number(m[1]||1)>0);
 const f=m[2],charge=m[4]?Number(m[3]||1)*(m[4]==='+'?1:-1):0;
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
 const atoms=stack[0],state=m[5]||(charge?'':data[f]?.[0]||'');
 const states=new Set(atoms).size===1?{[atoms[0]]:charge/atoms.length}:charge?(f==='H3O'&&charge===1?{H:1,O:-2}:null):ox[f];
 const label=pretty(f)+(charge?(Math.abs(charge)>1?String(Math.abs(charge)).replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]):'')+(charge>0?'⁺':'⁻'):'')+(state?'('+state+')':'');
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
function parse(raw){
 check(raw.length<=240);
 const input=raw.replace(/[০-৯]/g,d=>'০১২৩৪৫৬৭৮৯'.indexOf(d)).replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]/g,s=>'^'+s.normalize('NFKC')).normalize('NFKC').replace(/−/g,'-').replace(/\s/g,'').replace(/<=>|<->/g,'⇌').replace(/->|=>|=/g,'→');
 const sides=input.split(/[→⇌]/);check(sides.length===2);
 const [L,R]=sides.map(x=>x.replace(/(\^\d?)\+/g,'$1@').split('+').map(t=>species(t.replace('@','+'))));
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
 return {L,R,all,eq,aq,delta,size,changes:known?changes:null};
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
function mount(el,values,lang){
 const tr=(bn,en)=>lang==='en'?en:bn;
 const root=document.createElement('div');root.className='rxlab';el.replaceChildren(root);
 const get=s=>root.querySelector(s);
 root.innerHTML=`<div class="rxhead"><strong>⚗ ${tr('বিক্রিয়া ল্যাব','Reaction lab')}</strong><select aria-label="Reaction">${presets.map((p,i)=>'<option value="'+i+'">'+tr(p[1],p[2])+'</option>').join('')}<option value="-1">${tr('নিজের সমীকরণ','Custom')}</option></select></div>
 <form><input aria-label="Equation" maxlength="240" required autocomplete="off" spellcheck="false"><button>${tr('সমতা করো','Balance')}</button></form>
 <small>${tr('দুই পাশের সূত্র লেখো। আয়নের জন্য Cu^2+ লেখো।','Enter both sides. Use Cu^2+ for ions.')} H2 + O2 → H2O(l)</small>
 <p role="alert"></p><div class="rxresult"><h3></h3><div class="rxframe"><strong class="rxphase"></strong><svg viewBox="0 0 600 300" role="img" aria-label="Atom rearrangement" text-anchor="middle"><g class="rxleft"></g><g class="rxright"></g><g class="rxdots"></g></svg></div>
 <div class="rxrow"><button type="button" class="rxplay"></button><input type="range" min="0" max="1000" value="0" aria-label="Reaction progress"><button type="button" class="rxreset">↺</button></div>
 <div class="rxdelta"></div><div class="rxredox"></div>
 <div class="rxtable"></div>
 <small>${tr('চিত্রে পরমাণু গোনা ও পুনর্বিন্যাস দেখানো হয়েছে। আসল আণবিক গঠন, বিক্রিয়ার পথ, গতি বা বিক্রিয়া সম্ভব কি না তা বোঝায় না।','Atoms are grouped by formula. This does not predict feasibility, molecular geometry, mechanism or rate.')}</small></div>`;
 const select=get('select'),input=get('form input'),slider=get('[type=range]'),play=get('.rxplay');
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
 function show(raw,auto=false){
  pause();input.value=raw;
  select.value=String(presets.findIndex(p=>p[0]===raw));
  get('.rxresult').hidden=true;
  try{model=parse(raw)}catch{
   get('[role=alert]').textContent=tr('সমতা করা যায়নি। সূত্র, আয়নের চার্জ ও দুই পাশ পরীক্ষা করো। সর্বোচ্চ ১২০ পরমাণু।','Check both sides, symbols and charges. Use one balanceable equation of up to 120 atoms per side.');return
  }
  get('[role=alert]').textContent='';get('.rxresult').hidden=false;
  const {L,R,all,eq,delta,changes}=model;
  get('h3').textContent=eq;
  const a=layout(L),b=layout(R),end=b.atoms.slice();
  const dots=a.atoms.map(p=>({...p,to:end.splice(end.findIndex(t=>t.e===p.e),1)[0]}));
  get('.rxleft').innerHTML=a.bg;get('.rxright').innerHTML=b.bg;
  get('.rxdots').innerHTML=dots.map(({e})=>`<g><circle r="20" fill="${colors[e]||'#654595'}"/><text y="5" font-weight="bold" font-size="15" fill="white">${e}</text></g>`).join('');
  const nodes=get('.rxdots').children;
  const energy=get('.rxdelta');
  energy.textContent=Number.isFinite(delta)?'ΔH° = '+sign(+delta.toFixed(2))+' kJ · '+(delta<0?tr('তাপোৎপাদী','Exothermic'):delta>0?tr('তাপগ্রাহী','Endothermic'):'0')+' · '+tr('প্রদর্শিত সমীকরণের জন্য, ২৫°C','as balanced, 25°C'):tr('ΔH° নির্ণয়ে প্রয়োজনীয় সব তথ্য নেই।','ΔH° unavailable for these species or phases.');
  if(model.aq)energy.textContent+=tr(' · পাতলা দ্রবণে নেট আয়নিক হিসাব',' · dilute solution, net ionic estimate');
  const red=get('.rxredox');
  red.textContent=!changes?tr('জারণ সংখ্যা নিশ্চিত নয়।','Oxidation states unavailable.'):!changes.length?tr('জারণ সংখ্যা অপরিবর্তিত। এটি রেডক্স নয়।','No oxidation state change. Non-redox.'):'';
  if(changes?.length){
   for(const c of changes){
    const up=c.y>c.x,n=c.count*Math.abs(c.x-c.y);
    const line=document.createElement('div');line.className=up?'rxloss':'rxgain';
    line.textContent=(up?tr('জারণ','Oxidation'):tr('বিজারণ','Reduction'))+' · '+c.e+' ('+sign(c.x)+' → '+sign(c.y)+') · '+n+' e⁻ '+(up?tr('ত্যাগ','lost'):tr('গ্রহণ','gained'));
    red.append(line);
   }
   const track=document.createElement('div');track.className='rxtrack';track.innerHTML='<b>− e⁻</b><span>e⁻ →</span><b>+ e⁻</b>';red.append(track);
  }
  const electron=red.querySelector('span');
  draw=()=>{
   const t=+slider.value/1000,u=Math.min(1,Math.max(0,(t-.12)/.76)),p=u*u*(3-2*u);
   get('.rxphase').textContent=p===0?tr('বিক্রিয়ক','Reactants'):p===1?tr('উৎপাদ','Products'):tr('পরমাণুর পুনর্বিন্যাস','Rearrangement');
   get('.rxleft').style.opacity=Math.max(0,1-p*4);get('.rxright').style.opacity=Math.max(0,4*p-3);
   dots.forEach((d,i)=>{
    const x=d.x+(d.to.x-d.x)*p,y=d.y+(d.to.y-d.y)*p+Math.sin(p*Math.PI)*(i%2?1:-1)*Math.min(28,d.y*.45,(300-d.y)*.45);
    nodes[i].setAttribute('transform','translate('+x+' '+y+') scale('+((1-p)*d.r+p*d.to.r)/20+')');
   });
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
window.ReactionLab={parse,match,mount,presets,properties};
})();
