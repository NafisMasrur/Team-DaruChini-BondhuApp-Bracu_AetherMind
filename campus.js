/* Institution pilot. Answers, deadlines and access decisions are checked by the API. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const staffPortal = location.pathname === '/college';
  const portalRole = staffPortal ? 'teacher' : 'student';
  document.title = staffPortal ? 'Bondhu · Institution administration' : 'Bondhu · Student portal';
  document.querySelector('.hero h1').textContent = staffPortal ? 'প্রতিষ্ঠানের পোর্টাল' : 'আমার প্রতিষ্ঠান';
  $(staffPortal ? 'joinForm' : 'createForm').closest('details').hidden = true;
  let recoveryItems=[];
  let current, sitting, reportData=[], timer, offset=0, saveQueue=Promise.resolve(), saveError=false;
  const base = window.BONDHU_API || (location.protocol==='file:' ? 'http://127.0.0.1:8000' : '');
  async function api(path, method='GET', body) {
    const response=await fetch(base+path,{method,headers:{'Content-Type':'application/json',Authorization:'Bearer '+(localStorage.getItem('bondhu_token')||'')},body:body===undefined?undefined:JSON.stringify(body)});
    const data=await response.json();
    if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail));
    return data;
  }
  function notice(text,error=false){$('notice').textContent=text;$('notice').classList.toggle('error',error);}
  function safe(fn){return async event=>{event?.preventDefault();try{await fn(event);}catch(error){notice(error.message,true);}};}
  function tab(name){for(const id of ['exams','report','builder'])$(id).hidden=id!==name;}
  async function load(){
    const data=await api('/campus/mine');$('auth').hidden=true;$('workspace').hidden=false;$('logout').hidden=false;
    $('plan').textContent=data.personal_learning?'Personal learning active':'Institution access · Personal learning separate';
    $('institutions').replaceChildren();
    for(const c of data.institutions.filter(c=>c.role===portalRole)){const b=document.createElement('button');b.className='secondary';b.textContent=c.name+' · '+c.role;b.onclick=safe(()=>select(c));$('institutions').append(b);}
    if(!data.institutions.some(c=>c.role===portalRole))$('institutions').textContent=staffPortal?'Create your institution workspace.':'Join with your institution invitation.';
  }
  async function select(c){current=c;$('selected').hidden=false;$('institutionName').textContent=c.name;$('invitation').textContent=c.join_code?'Student invitation: '+c.join_code+' · Trial ends '+new Date(c.access_until*1000).toLocaleString():'';$('reportTab').textContent=staffPortal?'Support dashboard':'My report';$('builderTab').hidden=!staffPortal;$('export').hidden=!staffPortal;tab('exams');await refresh();}
  async function refresh(){
    const exams=await api('/campus/'+current.id+'/exams');$('examList').replaceChildren();
    for(const e of exams){const card=document.createElement('article');card.className='card';card.innerHTML=`<span class="badge">${esc(e.classroom)}</span><h3>${esc(e.title)}</h3><p>${e.count} questions · ${e.duration_minutes} minutes</p><p>${esc(new Date(e.opens_at*1000).toLocaleString())}<br>to ${esc(new Date(e.closes_at*1000).toLocaleString())}</p>`;
      if(current.role==='student'){const b=document.createElement('button');b.textContent='Open / resume exam';b.onclick=safe(()=>start(e));card.append(b);}$('examList').append(card);}
    if(!exams.length)$('examList').textContent='No class exams yet.';
    reportData=(await api('/campus/'+current.id+(staffPortal?'/report':'/my-report'))).students;renderReport();await loadAttendance();
  }
  const register=document.createElement('details');
  register.className='panel';
  register.innerHTML='<summary>Attendance</summary><label>Date<input type="date"></label><div class="cards"></div>';
  $('selected').append(register);
  const day=register.querySelector('input');
  const today=new Date();
  day.value=new Date(today.getTime()-today.getTimezoneOffset()*60000).toISOString().slice(0,10);
  day.onchange=safe(loadAttendance);
  async function loadAttendance(){
    const rows=await api('/campus/'+current.id+(staffPortal?'/attendance/':'/my-attendance/')+day.value);
    const box=register.querySelector('.cards');
    box.replaceChildren();
    for(const row of rows){
      const card=document.createElement('article');
      card.className='card';
      card.textContent=row.name+' · '+row.classroom+' · '+(row.status||'Unmarked');
      if(staffPortal){
        const select=document.createElement('select');
        select.setAttribute('aria-label','Attendance for '+row.name);
        select.add(new Option('Select attendance',''));
        for(const value of ['present','absent','late','excused'])select.add(new Option(value,value));
        select.value=row.status||'';
        select.onchange=safe(async()=>{if(select.value){await api('/campus/'+current.id+'/attendance/'+day.value+'/'+row.user_id,'PUT',{status:select.value});await loadAttendance();}});
        card.append(select);
      }
      box.append(card);
    }
    if(!rows.length)box.textContent='No enrolled students.';
  }
  function renderReport(){
    const query=$('reportSearch').value.toLowerCase();$('reportRows').replaceChildren();
    for(const row of reportData.filter(r=>JSON.stringify(r).toLowerCase().includes(query))){
      const card=document.createElement('article');card.className='card '+(row.signal==='on_track'?'':'support');
      card.innerHTML=`<span class="badge">${esc(row.signal.replaceAll('_',' '))}</span><h3>${esc(row.name)} · ${esc(row.classroom)}</h3><p>${esc(row.subject)} / ${esc(row.topic)}<br>${esc(row.question_type)}</p><div class="stats">${row.accuracy}% <small>accuracy</small></div><p>${row.correct} correct · ${row.incorrect} incorrect · ${row.unanswered} unanswered<br>${row.evidence_count} questions of evidence</p>`;
      const label=document.createElement('label');label.textContent='Consultation status';const status=document.createElement('select');for(const v of ['open','scheduled','resolved']){const o=new Option(v,v);o.selected=v===row.support.status;status.add(o);}label.append(status);
      const notes=document.createElement('textarea');notes.setAttribute('aria-label','Teacher consultation note');notes.placeholder='Consultation plan / follow-up';notes.maxLength=1000;notes.value=row.support.note;
      const save=document.createElement('button');save.textContent='Save support plan';save.onclick=safe(async()=>{await api('/campus/'+current.id+'/support','PUT',{user_id:row.user_id,topic:row.topic,question_type:row.question_type,status:status.value,note:notes.value});notice('Consultation plan saved.');await refresh();});if(staffPortal)card.append(label,notes,save);else{const info=document.createElement('p');info.textContent='Consultation: '+row.support.status;card.append(info);}$('reportRows').append(card);
    }
    if(!reportData.length)$('reportRows').textContent='Reports appear after students submit an exam. No invented student results.';
  }
  function addQuestion(){
    const field=document.createElement('fieldset');field.innerHTML=`<legend>Question ${$('questionBuilder').children.length+1}</legend><label>Question<textarea data-key="text" required maxlength="3000"></textarea></label><div class="fields"><label>Subject<select data-key="subject"><option value="math">General Math</option><option value="higher_math">Higher Math</option><option value="physics">Physics</option><option value="chemistry">Chemistry</option></select></label><label>Topic<input data-key="topic" required maxlength="100" placeholder="e.g. Trigonometry / height"></label><label>Question type<input data-key="question_type" required maxlength="100" placeholder="e.g. Single angle, find height"></label></div><label>Options (one per line)<textarea data-key="options" required placeholder="10 m&#10;20 m&#10;30 m&#10;40 m"></textarea></label><label>Correct option number<input data-key="correct" type="number" min="1" max="6" value="1" required></label><details><summary>Concept and exact-type video (optional)</summary><label>Concept explanation<textarea data-key="concept" maxlength="3000"></textarea></label><label>Reviewed YouTube video ID<input data-key="video_id" pattern="[A-Za-z0-9_-]{11}" placeholder="11-character video ID"></label><label>Start at second<input data-key="video_start" type="number" min="0" max="86400" value="0"></label></details><button type="button" class="secondary remove">Remove question</button>`;field.querySelector('.remove').onclick=()=>field.remove();$('questionBuilder').append(field);
  }
  function addSimulationSelectors(){
    document.querySelectorAll('#questionBuilder fieldset').forEach(field=>{
      if(field.querySelector('[data-key="simulation_id"]'))return;
      const label=document.createElement('label');label.textContent='Matching concept simulation';
      const select=document.createElement('select');select.dataset.key='simulation_id';
      for(const [value,name] of [['','None'],['trig_height','Height and angle'],['mole_mass','Mass and moles'],['ohm','Ohm law'],['motion','Motion'],['freefall','Free fall'],['incline','Forces on a slope'],['quadratic','Quadratic graph']])select.add(new Option(name,value));
      label.append(select);field.querySelector('details').append(label);
    });
  }
  async function start(e){
    if(sitting&&!sitting.submitted)throw new Error('Submit the current assessment before opening another.');
    sitting=await api('/campus/exams/'+e.id+'/start','POST');sitting.exam=e;offset=sitting.server_time*1000-Date.now();saveError=false;
    $('sitting').hidden=false;$('sittingTitle').textContent=e.title;$('result').replaceChildren();$('recovery').replaceChildren();$('recover').hidden=true;
    $('sittingQuestions').replaceChildren();
    sitting.questions.forEach((q,i)=>{const f=document.createElement('fieldset');f.disabled=sitting.submitted;const l=document.createElement('legend');l.textContent=(i+1)+'. '+q.text;f.append(l);q.options.forEach((option,j)=>{const label=document.createElement('label');label.className='option';const radio=document.createElement('input');radio.type='radio';radio.name='q'+i;radio.value=j;radio.checked=sitting.answers[String(i)]===j;radio.onchange=()=>{sitting.answers[String(i)]=j;queueSave();};label.append(radio,document.createTextNode(option));f.append(label);});$('sittingQuestions').append(f);});
    $('submitExam').hidden=sitting.submitted;clearInterval(timer);
    if(sitting.submitted)showResult(sitting.result);else {timer=setInterval(tick,500);tick();}
    $('sitting').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
  }
  function queueSave(){
    const snapshot={...sitting.answers},id=sitting.sitting_id;$('saveState').textContent='Saving…';
    saveQueue=saveQueue.then(async()=>{try{await api('/campus/sittings/'+id+'/answers','PUT',{answers:snapshot});saveError=false;$('saveState').textContent='Answers saved.';}catch(error){saveError=true;$('saveState').textContent='Not saved: '+error.message;}});return saveQueue;
  }
  function tick(){const left=Math.max(0,Math.ceil((sitting.deadline*1000-Date.now()-offset)/1000));$('timer').textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0');if(left===0){clearInterval(timer);safe(()=>submit(true))();}}
  async function submit(expired=false){
    if(sitting.submitted)return;$('submitExam').disabled=true;
    try{await saveQueue;if(saveError&&!expired){await queueSave();if(saveError)throw new Error('Answers are not saved. Restore connection and submit again.');}
      const data=await api('/campus/sittings/'+sitting.sitting_id+'/submit','POST');sitting.submitted=true;clearInterval(timer);showResult(data.result);
    }finally{$('submitExam').disabled=false;}
  }
  function showResult(result){$('submitExam').hidden=true;$('timer').textContent='Submitted';$('saveState').textContent='Submission recorded.';$('sittingQuestions').querySelectorAll('fieldset').forEach(f=>f.disabled=true);$('result').innerHTML=`<h3>${result.filter(r=>r.outcome==='correct').length} / ${result.length} correct</h3><p>Your teacher can now see your topic and question-type evidence.</p>`;for(const r of result){const p=document.createElement('p');p.textContent=(r.question+1)+'. '+r.topic+' / '+r.question_type+' — '+r.outcome;$('result').append(p);}$('recover').hidden=false;}
  $('recover').onclick=safe(async()=>{const data=await api('/campus/sittings/'+sitting.sitting_id+'/recovery');recoveryItems=data.items;$('recovery').replaceChildren();for(const item of data.items){const card=document.createElement('article');card.className='card';
    if(!item.unlocked){
      const button=document.createElement('button');
      button.textContent=data.remaining?'Explain this question ('+data.remaining+' free remaining)':'Personal plan required';
      button.disabled=!data.remaining;
      button.onclick=safe(async()=>{await api('/campus/sittings/'+sitting.sitting_id+'/recovery/'+item.index,'POST');$('recover').click();});
      card.textContent=item.question;card.append(document.createElement('br'),button);$('recovery').append(card);continue;
    }
    card.innerHTML=`<span class="badge">${esc(item.question_type)}</span><h3>${esc(item.question)}</h3><p>Answer: ${esc(item.answer)}</p><p>${esc(item.concept||'No teacher concept explanation added yet.')}</p>`;if(item.video_id){const a=document.createElement('a');a.href='https://www.youtube.com/watch?v='+encodeURIComponent(item.video_id)+'&t='+item.video_start+'s';a.target='_blank';a.rel='noopener';a.textContent='Watch the teacher-matched type explanation ↗';card.append(a);}else{const p=document.createElement('p');p.textContent=item.video_match;card.append(p);}const ai=document.createElement('button');ai.textContent='Explain with Bondhu AI';ai.onclick=safe(async()=>{ai.disabled=true;try{const answer=await api('/ask','POST',{text:('Explain the concept for '+item.topic+'; question type '+item.question_type+'. '+item.question).slice(0,1000)});const pre=document.createElement('pre');pre.style.whiteSpace='pre-wrap';pre.textContent=typeof answer.answer==='string'?answer.answer:JSON.stringify(answer,null,2);card.append(pre);}finally{ai.disabled=false;}});card.append(ai);$('recovery').append(card);}if(!data.items.length)$('recovery').textContent='All answers correct. No recovery items for this exam.';});
  $('authForm').onsubmit=safe(async event=>{const f=new FormData(event.target),action=event.submitter.value;const result=await api('/auth/'+action,'POST',{phone:f.get('phone'),pin:f.get('pin'),name:f.get('name')});localStorage.setItem('bondhu_token',result.token);event.target.reset();notice('Signed in.');await load();});
  $('logout').onclick=()=>{localStorage.removeItem('bondhu_token');location.reload();};
  $('createForm').onsubmit=safe(async e=>{const result=await api('/campus','POST',{name:new FormData(e.target).get('name')});notice('Institution pilot created. No payment was taken.');await load();const data=await api('/campus/mine');await select(data.institutions.find(c=>c.id===result.id));});
  $('joinForm').onsubmit=safe(async e=>{await api('/campus/join','POST',Object.fromEntries(new FormData(e.target)));notice('Joined your institution.');await load();});
  $('examForm').onsubmit=safe(async e=>{const f=new FormData(e.target);const questions=[...$('questionBuilder').children].map(field=>{const q=Object.fromEntries([...field.querySelectorAll('[data-key]')].map(i=>[i.dataset.key,i.value]));q.options=q.options.split('\n').map(v=>v.trim()).filter(Boolean);q.correct=Number(q.correct)-1;q.video_start=Number(q.video_start);q.video_id=q.video_id.trim()||null;q.simulation_id=q.simulation_id||null;return q;});if(!questions.length)throw new Error('Add at least one question.');await api('/campus/'+current.id+'/exams','POST',{title:f.get('title'),classroom:f.get('classroom'),duration_minutes:Number(f.get('duration')),opens_at:new Date(f.get('opens')).getTime()/1000,closes_at:new Date(f.get('closes')).getTime()/1000,questions});notice('Exam published to the selected class.');e.target.reset();$('questionBuilder').replaceChildren();addQuestion();tab('exams');await refresh();});
  $('sittingForm').onsubmit=safe(()=>submit());$('addQuestion').onclick=addQuestion;$('refresh').onclick=safe(refresh);$('reportSearch').oninput=renderReport;
  document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));
  $('export').onclick=()=>{const columns=['name','classroom','subject','topic','question_type','correct','incorrect','unanswered','accuracy','signal'];const cell=v=>'"'+String(v??'').replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';const csv=[columns,...reportData.map(r=>columns.map(k=>r[k]))].map(row=>row.map(cell).join(',')).join('\r\n');const url=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='bondhu-topic-support.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
  new MutationObserver(addSimulationSelectors).observe($('questionBuilder'),{childList:true});
  new MutationObserver(()=>{
    document.querySelectorAll('#recovery .card:not([data-sim-ready])').forEach(card=>{
      card.dataset.simReady='true';
      const index=[...$('recovery').children].indexOf(card),item=recoveryItems[index];
      if(item?.simulation_id){const a=document.createElement('a');a.href='sims.html?sim='+encodeURIComponent(item.simulation_id);a.target='_blank';a.rel='noopener';a.textContent='Explore the matching concept simulation ↗';card.append(document.createElement('br'),a);}
    });
  }).observe($('recovery'),{childList:true});
  addQuestion();if(localStorage.getItem('bondhu_token'))safe(load)();
})();
