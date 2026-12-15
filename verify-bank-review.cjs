const fs=require('fs'),assert=require('node:assert/strict');
require('./verify-videos.cjs');require('./topic-sets.js');
class Elem {
 constructor(text='',value=''){this.textContent=text;this.value=value;this.children=[];this.innerHTML=''}
 append(...c){this.children.push(...c)}
 replaceChildren(){this.children=[]}
 add(o){if(!this.children.length)this.value=o.value;this.append(o)}
 get options(){return this.children}
 get selectedOptions(){return this.children.filter(o=>o.value===this.value)}
 setAttribute(){} addEventListener(){} removeEventListener(){}
 insertAdjacentHTML(_,html){this.innerHTML+=html}
 querySelector(){return frameStub}
 showModal(){this.open=true}
}
const elements={},frameStub=new Elem();
global.Option=Elem;global.location={protocol:'http:'};
document.createElement=()=>new Elem();document.getElementById=id=>elements[id]??=new Elem();
const bn=String,esc=String;
const js=fs.readFileSync('student.js','utf8');
const review=eval('('+js.slice(js.indexOf('function mockReview('),js.indexOf('function cqReview('))+')');
const misses=Object.values(BONDHU_TOPIC_SETS.mcq).filter(q=>q.chapter==='math-3'&&q.steps.length).slice(0,7).map((q,i)=>({...q,no:i+1,pick:i?q.opts.find(o=>o!==q.correct):null,hint:q.hint.bn,type:q.qtype,stem:q.stem.bn,cite:q.cite.bn}));
const out=review({score:3,total:10,at:1,misses},true);
assert.equal(out.children.length,7);assert.match(out.innerHTML,/6টি.*1টি/);
for(const e of out.children){assert.match(e.innerHTML,/(data-rv-play|rv-yt-link)/);assert.match(e.innerHTML,/<ol>/)}
assert.ok(review({score:3}).textContent.includes('পুরোনো'));
eval(fs.readFileSync('question-bank/index.html','utf8').split('<script>')[1].split('</script>')[0]+`
assert.equal(rows.length,54);
while(!$('more').hidden)$('more').onclick();
assert.equal(cards.children.length,54);
for(const el of cards.children){el.children.at(-1).onclick();assert.ok(frameStub.src.startsWith('/question-bank/pdfs/'));assert.ok(fs.existsSync('.'+frameStub.src.split('#')[0]))}
$('practice').onclick();assert.equal(practice.length,2275);
const first=cards.children[0];first.children[2].onclick();assert.ok(first.children.at(-1).children.length);
console.log('7 reviews, 54 local paper links and practice feedback passed');
`);


const cqReviewTest=eval('('+js.slice(js.indexOf('function cqReview('),js.indexOf('function mockHistory('))+')');
for(const q of BONDHU_TOPIC_SETS.cq){
 const item=cqReviewTest({at:1,cq:[q]},true).children[0];
 assert.equal(item.innerHTML.split('<h4>').length,5);
 assert.equal(q.parts.reduce((n,p)=>n+p.marks,0),10);
}
console.log('CQ reviews passed',BONDHU_TOPIC_SETS.cq.length);
