/* Self practice, open to every student: mock exam (MCQ / CQ), own question maker, past papers and the
   chapter question bank. No school or college code is needed, and marks stay in this browser only.
   Used by the open /practice page and by the student portal. */
window.SelfPractice = cfg => {
  'use strict';
  const BN = '০১২৩৪৫৬৭৮৯';
  const bn = v => String(v ?? '').replace(/\d/g, d => BN[d]);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const historyKey = () => 'bondhu.mock.history.v1.' + cfg.user();
  // Board importance (board-importance.js): counted from real SSC board papers, shown next to the chapter name.
  const importanceMark = key => {
    const [sub, no] = key.split('-'), s = window.BONDHU_BOARD_IMPORTANCE?.subjects?.[sub];
    const r = s?.chapters.find(c => c.no === Number(no));
    return !r ? '' : r.level === 'high' ? ' · 🔥 বোর্ডে বেশি এসেছে' : r.level === 'medium' ? ' · বোর্ডে মাঝে মাঝে' : '';
  };
  // Subjects with no counted board papers (maths: the 2025 PDFs print no chapter per question) say so instead of showing nothing.
  const boardNote = sub => {
    const d = window.BONDHU_BOARD_IMPORTANCE;
    if (!d) return '';
    if (d.subjects?.[sub]) return `অধ্যায়ের পাশের "বোর্ডে বেশি/মাঝে মাঝে" চিহ্ন SSC ২০২৫ ${sub === 'physics' ? 'পদার্থবিজ্ঞান' : sub === 'chemistry' ? 'রসায়ন' : ''} প্রশ্নপত্রের অধ্যায়-ট্যাগ গুনে বানানো।`;
    const why = d.not_counted?.find(x => x.subject === sub);
    return `এই বিষয়ে বোর্ড-গুরুত্বের তথ্য নেই। ${why ? why.reason_bn + ' ' : ''}বোর্ড-গুরুত্ব আছে শুধু SSC ২০২৫ পদার্থবিজ্ঞান ও রসায়নে।`;
  };
  function mockReview(result, expanded=false) {
    const box=document.createElement('details');
    box.className='mock-review';
    if(!Array.isArray(result.misses)){
      const note=document.createElement('small');
      note.textContent='এই পুরোনো পরীক্ষায় শুধু নম্বর রাখা হয়েছিল। কোন প্রশ্নে ভুল হয়েছে তা সংরক্ষিত নেই।';
      return note;
    }
    const wrong=result.misses.filter(m=>m.pick!=null).length;
    box.open=expanded;
    box.innerHTML='<summary>'+ (result.misses.length ?
      'ভুল '+bn(wrong)+'টি · উত্তর দাওনি '+bn(result.misses.length-wrong)+'টি · সমাধান দেখো' : 'সব উত্তর সঠিক!')+'</summary>';
    for(const m of result.misses){
      const item=document.createElement('article');
      const chapter=m.chapter;
      const subject=chapter.split('-')[0];
      const type=m.type||'';
      const topic=chapter==='math-3'&&/[²³]/.test(type)?'বীজগাণিতিক সরলীকরণ':type;
      item.innerHTML=`<small>প্রশ্ন ${bn(m.no)} · ${esc(type||m.name)}</small>
        <h3>${esc(m.stem)}</h3><div class="miss">তোমার উত্তর — ${esc(m.pick??'উত্তর দাওনি')}</div>
        <div class="key">সঠিক উত্তর — ${esc(m.correct)}</div>
        ${m.hint?'<p>'+esc(m.hint)+'</p>':''}
        ${m.steps.length?'<strong>ধাপে ধাপে সমাধান</strong><ol>'+m.steps.map(step=>'<li>'+esc(step)+'</li>').join('')+'</ol>':!m.hint?'<p>এই প্রশ্নে ব্যাখ্যা যোগ করা হয়নি।</p>':''}
        ${m.cite?'<small>'+esc(m.cite)+'</small>':''}`;
      const video=()=>window.BondhuVideos?.answerLessons({subject,lesson_chapter:Number(chapter.split('-')[1])},
        topic+' '+m.stem,10,true,'mock-'+result.at+'-'+m.no)||'';
      const load=()=>{if(box.open){item.insertAdjacentHTML('beforeend',video());box.removeEventListener('toggle',load)}};
      if(box.open)load();else box.addEventListener('toggle',load);
      box.append(item);
    }
    return box;
  }
  function cqReview(result, expanded=false) {
    const box=document.createElement('details');
    box.className='mock-review';
    box.open=expanded;
    box.innerHTML='<summary>নিজের উত্তর ও নমুনা সমাধান দেখো</summary><p>নিজে মিলিয়ে দেখো। নমুনা উত্তরগুলো এখনও যাচাই করা হয়নি।</p>';
    const load=()=>{
      if(!box.open)return;
      box.removeEventListener('toggle',load);
      result.cq.forEach((q,i)=>{
        const article=document.createElement('article');
        article.innerHTML=`<h3>${bn(i+1)}. ${esc(q.stem)}</h3>`+q.parts.map(p=>`
          <h4>${esc(p.label)}) ${esc(p.q)} · ${bn(p.marks)} নম্বর</h4>
          <small>তোমার উত্তর</small><p style="white-space:pre-wrap">${esc(p.response||'উত্তর দাওনি')}</p>
          <small>নমুনা সমাধান</small><p>${p.a.map(esc).join('<br>')}</p>`).join('');
        const [subject,n]=q.chapter.split('-');
        const parts=q.parts.map(p=>({subject,lesson_chapter:Number(n),question:p.q,part:p.label}));
        article.insertAdjacentHTML('beforeend',window.BondhuVideos?.answerLessons({parts},q.stem,10,true,'cq-'+result.at+'-'+i)||'');
        box.append(article);
      });
    };
    box.addEventListener('toggle',load);load();
    return box;
  }
  function mockPrint(result) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'small ghost';
    const full = result.cq || result.paper;
    button.textContent = full ? 'উত্তরসহ প্রিন্ট / PDF' : 'ভুল ও বাদ পড়া প্রশ্ন উত্তরসহ প্রিন্ট';
    button.onclick = () => printBondhuQuestions(result.topic, full || result.misses);
    return button;
  }
  function mockHistory() {
    const card = document.createElement('div');
    card.className = 'panel';
    let rows = [];
    try {
      const saved = JSON.parse(localStorage.getItem(historyKey()) || '[]');
      if (Array.isArray(saved)) rows = saved.filter(r => r && Number.isFinite(r.at));
    } catch { /* Practice still works without saved history. */ }
    card.dataset.mockHistory = '';
    card.innerHTML = '<h2>আমার মক পরীক্ষার ফলাফল</h2><small>এই ব্রাউজারে সর্বশেষ ২০টি পরীক্ষা</small>';
    if (!rows.length) card.insertAdjacentHTML('beforeend','<p>এখনও কোনো মক পরীক্ষার ফলাফল নেই।</p>');
    for (const r of rows) {
      const line = document.createElement('p');
      line.textContent = new Date(r.at).toLocaleDateString('bn-BD') + ' · ' + r.topic + ' · ' + bn(r.score) + '/' + bn(r.total);
      if(r.cq)line.textContent+=' অংশের উত্তর দিয়েছ · পূর্ণমান '+bn(r.cq.length*10);
      card.append(line,r.cq?cqReview(r):mockReview(r));
      if (r.cq || r.paper || r.misses?.length) line.append(' ',mockPrint(r));
      const share = !r.cq && cfg.share?.(r);
      if (share) line.append(' ', share);
    }
    return card;
  }

  let bankLoad;
  function practiceCard() {
    const card = document.createElement('div');
    card.className = 'panel';
    card.innerHTML = `<h2>নিজের অনুশীলন</h2><p>সবার জন্য খোলা। কোনো স্কুল, কলেজ বা কোচিংয়ের কোড লাগে না। নম্বর শুধু তোমার কাছে থাকে, কেউ দেখতে পায় না।</p>
      <div class="row"><button>মক পরীক্ষা দাও</button><button class="ghost">প্রশ্ন তৈরি করো</button>
      <a href="/papers">বোর্ড ও কলেজের প্রশ্নপত্র</a>
          <a href="questions.html?mode=student">অধ্যায়ভিত্তিক প্রশ্নব্যাংক</a></div><small role="status"></small>`;
    card.querySelectorAll('button').forEach((button,i) => button.onclick = async () => {
      const status = card.querySelector('small');
      status.textContent = 'প্রশ্ন লোড হচ্ছে…';
      bankLoad ??= new Promise((resolve,reject) => {
        const script = document.createElement('script');
        script.src = '/topic-sets.js';
        script.onload = resolve;
        script.onerror = reject;
        document.head.append(script);
      });
      try {
        await bankLoad;
        status.textContent = '';
        if (card.isConnected && !card.closest('[hidden]')) openPractice(window.BONDHU_TOPIC_SETS, i === 1);
      } catch {
        bankLoad = null;
        status.textContent = 'প্রশ্ন বা ব্রাউজার স্টোরেজ খোলা যায়নি। আবার চেষ্টা করো।';
      }
    });
    return card;
  }

  function openPractice(bank, writing) {
    if (document.querySelector('dialog.practice')) return;
    const key = 'bondhu.practice.v1.' + cfg.user();
    const saved = JSON.parse(localStorage.getItem(key) || '[]');
    const modal = document.createElement('dialog');
    modal.className = 'practice panel';
    modal.innerHTML = `<div class="row between"><h2 id="practiceTitle"></h2><button class="ghost small">বন্ধ করো</button></div><div class="practiceBody"></div>`;
    modal.setAttribute('aria-labelledby','practiceTitle');
    const body = modal.lastElementChild;
    let clock, running = false;
    function close() {
      if (!running || confirm('পরীক্ষা বন্ধ করলে উত্তর হারাবে। বন্ধ করবে?')) modal.close();
    }
    modal.querySelector('button').onclick = close;
    modal.oncancel = e => { e.preventDefault(); close(); };
    modal.onclose = () => { clearInterval(clock); modal.remove(); };
    document.body.append(modal);
    modal.showModal();
    let subject = bank.subjects[0], chapter = '';
    function setup(write, message = '') {
      modal.scrollTop = 0;
      modal.querySelector('h2').textContent = write ? 'প্রশ্ন তৈরি করো' : 'মক পরীক্ষা';
      body.innerHTML = `<form>
        ${write?'':`<fieldset class="mock-types"><legend>প্রশ্নের ধরন</legend>
          <label><input type="radio" name="format" value="mcq" checked>MCQ · বহুনির্বাচনি</label>
          <label><input type="radio" name="format" value="cq">CQ · সৃজনশীল</label></fieldset>`}
        <label>বিষয়<select name="sub">${bank.subjects.map(s => `<option value="${s.id}" ${s === subject ? 'selected' : ''}>${esc(s.name.bn)}</option>`).join('')}</select></label>
        <label>অধ্যায়<select name="chapter"></select></label>
        ${write ? `<label>প্রশ্ন<textarea name="stem" required maxlength="1200"></textarea></label>
          ${['ক','খ','গ','ঘ'].map(l => `<label>${l}<input name="opt" required maxlength="300"></label>`).join('')}
          <label>সঠিক উত্তর<select name="answer"><option>ক</option><option>খ</option><option>গ</option><option>ঘ</option></select></label>
          <label>ব্যাখ্যা (ঐচ্ছিক)<textarea name="why" maxlength="1500"></textarea></label>
          <small>প্রশ্ন শুধু এই ব্রাউজারে সংরক্ষিত থাকবে।</small>` :
          `<label>প্রশ্নের উৎস<select name="source"><option value="verified">বন্ধু · শুধু যাচাইকৃত প্রশ্ন</option><option value="bank">বন্ধু · সব প্রশ্ন (অযাচাইকৃতসহ)</option><option value="own">আমার প্রশ্ন</option></select></label>
          <label>প্রশ্ন সংখ্যা<input name="count" type="number" min="1" max="100" required value="10"></label>
          <label>সময় (মিনিট) · ০ দিলে সময়সীমা নেই<input name="minutes" type="number" min="0" max="180" required value="10"></label>
          <small id="available"></small>`}
        <div role="status">${message}</div><div class="row"><button>${write ? 'সংরক্ষণ করো' : 'শুরু করো'}</button>
        <button type="button" class="ghost">${write ? 'মক পরীক্ষা' : 'প্রশ্ন তৈরি করো'}</button></div></form>`;
      const form = body.querySelector('form'), f = form.elements, status = form.querySelector('[role=status]');
      let pool;
      function refresh() {
        chapter = f.chapter.value;
        if (write) return;
        const cq=f.format.value==='cq';
        f.source.parentElement.style.display=cq?'none':'';
        pool = cq ? bank.cq.filter(q=>chapter?q.chapter===chapter:subject.chapters.some(c=>c.key===q.chapter)) : (f.source.value === 'own' ? saved : bank.mcq).filter(q =>
          (f.source.value !== 'verified' || q.verified) &&
          (chapter ? q.chapter === chapter : subject.chapters.some(c => c.key === q.chapter)) &&
          q.opts.length === 4 && new Set(q.opts).size === 4 && q.opts.includes(q.correct));
        form.querySelector('#available').textContent = bn(pool.length) + 'টি প্রশ্ন আছে';
        f.count.max = Math.min(pool.length || 1,cq?10:100);
        f.count.value = Math.min(cq?1:10,pool.length || 1);
        form.querySelector('button').disabled = !pool.length;
        status.textContent = pool.length ? (cq?'প্রতি প্রশ্নে ক–ঘ মিলিয়ে ১০ নম্বর। জমা দিয়ে অযাচাইকৃত নমুনা উত্তরের সঙ্গে নিজে মিলিয়ে দেখো।':'') : 'এই নির্বাচনে প্রশ্ন নেই। অন্য অধ্যায় বেছে নাও।';
      }
      function chapters() {
        subject = bank.subjects[f.sub.selectedIndex];
        f.chapter.innerHTML = (write ? '' : '<option value="">সব অধ্যায়</option>') +
          subject.chapters.map(c => `<option value="${c.key}" ${chapter === c.key ? 'selected' : ''}>${esc(c.name.bn)}${importanceMark(c.key)}</option>`).join('');
        let note = form.querySelector('.board-note');
        if (!note) { note = document.createElement('small'); note.className = 'board-note muted'; note.style.display = 'block'; f.chapter.closest('label')?.after(note); }
        note.textContent = boardNote(subject.id);
        refresh();
      }
      f.sub.onchange = chapters;
      f.chapter.onchange = refresh;
      if (!write) {
        f.source.onchange = refresh;
        form.querySelector('.mock-types').onchange=()=>{
          f.minutes.value=f.format.value==='cq'?20:10;
          refresh();
        };
      }
      chapters();
      form.querySelector('.ghost').onclick = () => setup(!write);
      form.onsubmit = e => {
        e.preventDefault();
        if (!write) {
          const questions = [...pool];
          for (let i = questions.length-1; i>0; i--) {
            const j = Math.floor(Math.random()*(i+1));
            [questions[i], questions[j]] = [questions[j], questions[i]];
          }
          return start(questions.slice(0,Number(f.count.value)), Number(f.minutes.value),f.format.value==='cq');
        }
        const opts = new FormData(form).getAll('opt').map(o => o.trim());
        const stem = f.stem.value.trim();
        if (!stem || opts.includes('') || new Set(opts.map(o => o.normalize().toLowerCase())).size !== 4) {
          status.textContent = 'প্রশ্ন ও চারটি আলাদা অপশন লিখো।';
          return;
        }
        const q = {chapter,stem:{bn:stem},opts,correct:opts[f.answer.selectedIndex],hint:{bn:f.why.value.trim()}};
        try { localStorage.setItem(key, JSON.stringify([...saved,q])); }
        catch { status.textContent = 'সংরক্ষণ করা যায়নি। ব্রাউজার স্টোরেজ পরীক্ষা করো।'; return; }
        saved.push(q);
        setup(true,'প্রশ্ন সংরক্ষিত হয়েছে। মক পরীক্ষায় “আমার প্রশ্ন” বেছে নাও।');
      };
    }
    function start(questions, minutes, cq=false) {
      running = true;
      modal.scrollTop = 0;
      const title = modal.querySelector('h2');
      title.textContent = cq?'CQ · পূর্ণমান '+bn(questions.length*10):'MCQ মক পরীক্ষা';
      body.innerHTML = `<form>${questions.map((q,i) => cq ? `<fieldset class="cq-write"><legend>${bn(i+1)}. ${esc(q.stem)}</legend>
        ${q.parts.map((p,j)=>`<label>${esc(p.label)}) ${esc(p.q)} · ${bn(p.marks)} নম্বর<textarea rows="3" maxlength="4000" name="p${i}_${j}" placeholder="এখানে উত্তর লেখো"></textarea></label>`).join('')}</fieldset>` : `<fieldset><legend>${bn(i+1)}. ${esc(q.stem.bn)}</legend>
        ${q.opts.map((o,j) => `<label><input type="radio" name="q${i}" value="${j}"> ${esc(o)}</label>`).join('')}<div></div></fieldset>`).join('')}
        <button>জমা দাও</button></form>`;
      const form = body.querySelector('form');
      function finish() {
        if (!running) return;
        running = false;
        clearInterval(clock);
        const answers = new FormData(form);
        const misses=[], items=[];
        let score = 0;
        if(!cq)form.querySelectorAll('fieldset').forEach((field,i) => {
          const q = questions[i], pick = q.opts[answers.get('q'+i)];
          const ok = pick === q.correct;
          items.push({chapter:q.chapter, ok});
          if (ok) score++;
          else misses.push({no:i+1,chapter:q.chapter,name:subject.chapters.find(c=>c.key===q.chapter)?.name.bn||subject.name.bn,
            type:q.qtype,stem:q.stem.bn,pick:pick??null,correct:q.correct,hint:q.hint?.bn,steps:q.steps||[],cite:q.cite?.bn});
          field.disabled = true;
          field.lastElementChild.textContent = (ok ? '✓ সঠিক' : (pick == null ? 'উত্তর দাওনি' : 'ভুল') + ' · সঠিক উত্তর — ' + q.correct) + (q.hint?.bn ? ' · '+q.hint.bn : '');
        });
        title.textContent = 'ফলাফল · '+bn(score)+' / '+bn(questions.length);
        const topic = subject.name.bn + (chapter ? ' · ' + subject.chapters.find(c => c.key === chapter).name.bn : '');
        const result = {topic, at: Date.now(), score, total: questions.length,misses,items};
        if(cq){
          result.topic='CQ · '+topic;
          result.cq=questions.map((q,i)=>({...q,parts:q.parts.map((p,j)=>({...p,response:String(answers.get('p'+i+'_'+j)||'').trim()}))}));
          result.total=questions.length*4;
          result.score=result.cq.flatMap(q=>q.parts).filter(p=>p.response).length;
          title.textContent='উত্তর দিয়েছ · '+bn(result.score)+'/'+bn(result.total)+' অংশ';
          form.querySelectorAll('fieldset').forEach(field=>field.remove());
          form.prepend(cqReview(result,true));
        }else{
          result.topic='MCQ · '+topic;
          result.paper=questions.map(q=>({text:q.stem.bn,opts:q.opts,correct:q.correct,steps:q.steps,concept:q.hint?.bn}));
          form.prepend(mockReview(result,true));
        }
        try {
          const prev = JSON.parse(localStorage.getItem(historyKey()) || '[]');
          localStorage.setItem(historyKey(), JSON.stringify([result, ...prev].slice(0,20)));
          cfg.onSaved?.();
          document.querySelectorAll('[data-mock-history]').forEach(old => old.replaceWith(mockHistory()));
        } catch {
          form.insertAdjacentHTML('afterbegin','<p>ফলাফল সংরক্ষণ করা যায়নি।</p>');
        }
        const again = form.querySelector(':scope > button');
        again.type = 'button';
        again.textContent = 'নতুন মক পরীক্ষা';
        again.onclick = () => setup(false);
        again.before(mockPrint(result));
        modal.scrollTop = 0;
      }
      form.onsubmit = e => { e.preventDefault(); finish(); };
      if (minutes) {
        const end = Date.now()+minutes*60000;
        function tick() {
          const left = Math.ceil((end-Date.now())/1000);
          if (left <= 0) return finish();
          title.textContent = 'সময় বাকি '+bn(Math.floor(left/60))+':'+bn(String(left%60).padStart(2,'0'));
        }
        clock = setInterval(tick,500);
        tick();
      }
    }
    setup(writing);
  }
  return {card: practiceCard, history: mockHistory, open: openPractice};
};
