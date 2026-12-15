/* Print a separate document so quiz state and private dashboard details stay off paper. */
window.printBondhuQuestions = async function (title, questions, english = false) {
  if (!questions.length) return;
  const frame = document.createElement('iframe');
  frame.title = title;
  frame.style.cssText = 'position:fixed;left:-10000px;top:0;width:790px;height:1100px;border:none';
  document.body.append(frame);
  const doc = frame.contentDocument, win = frame.contentWindow;
  doc.title = title;
  doc.documentElement.lang = english ? 'en' : 'bn';
  function add(parent, tag, text) {
    const node = doc.createElement(tag);
    if (text != null) node.textContent = text;
    parent.append(node);
    return node;
  }
  add(doc.head, 'style', `
    @page{size:A4;margin:16mm}
    body{font:12pt/1.6 "Noto Sans Bengali","Nirmala UI",sans-serif;color:#142334;overflow-wrap:anywhere;margin:0}
    header{font-weight:bold;border-bottom:2px solid;padding-bottom:8px}
    h1{font-size:18pt;margin:8px 0}article{padding:12px 0;border-bottom:1px solid #bbb;break-inside:avoid}
    h2{font-size:13pt;margin:0;break-after:avoid}p,h2{white-space:pre-wrap}p{margin:4px 0}
    div{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}
    strong{display:block;margin-top:6px;white-space:pre-wrap}
    img{max-width:100%;max-height:75mm}
  `);
  add(doc.body,'header',english ? 'Bondhu • Questions and answers' : 'বন্ধু • প্রশ্ন ও উত্তর');
  add(doc.body,'h1',title);
  const answer = english ? 'Answer — ' : 'উত্তর — ';
  const missing = english ? 'Answer unavailable' : 'উত্তর দেওয়া নেই';
  const labels = english ? 'ABCDEF' : 'কখগঘঙচ';
  const lines = value => Array.isArray(value) ? value.join('\n') : value;
  questions.forEach((q,i) => {
    const block = add(doc.body,'article');
    const stem = q.text || q.stem?.bn || q.stem;
    add(block,'h2',(i+1)+'. '+[q.stimulus,stem].filter(Boolean).join('\n'));
    if (/^data:image\/(png|jpe?g|webp);base64,/i.test(q.image_data)) add(block,'img').src=q.image_data;
    const opts = q.options || q.opts || [];
    if (opts.length) {
      const grid = add(block,'div');
      opts.forEach((o,j)=>add(grid,'p',(labels[j] || j+1)+') '+o));
    }
    if (q.parts?.length) {
      for (const p of q.parts) {
        add(block,'p',p.label+') '+(p.q || p.text));
        const model = lines(p.a || p.model_answer || ('outcome' in p || 'student_text' in p || 'response' in p ? '' : p.answer));
        if (model || !q.solution) add(block,'strong',answer+(model || missing));
      }
    } else {
      const correct = q.correct_answer ?? (Number.isInteger(q.correct) ? opts[q.correct] : q.correct);
      const j = opts.indexOf(correct);
      add(block,'strong',answer+(j>=0 ? (labels[j] || j+1)+') ' : '')+(correct ?? missing));
    }
    const explanation = lines(q.solution) || lines(q.steps) || q.concept || q.hint?.bn || (typeof q.hint === 'string' ? q.hint : '');
    if (explanation) add(block,'p',explanation);
  });
  await Promise.all([...doc.images].map(img=>img.decode().catch(()=>{})));
  await doc.fonts.ready;
  win.onafterprint = () => setTimeout(()=>frame.remove(), 0);
  win.print();
};
