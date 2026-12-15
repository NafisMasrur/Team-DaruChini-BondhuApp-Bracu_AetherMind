const fs=require('fs'),assert=require('node:assert/strict');
global.window=global;require('./videos.js');require('./lesson-topics.js');
class El{
 constructor(text='',value=''){this.children=[];this.textContent=text;this.value=value;this.dataset={}}
 replaceChildren(...c){this.children=c}
 append(...c){this.children.push(...c)}
 setAttribute(){}
 scrollIntoView(){}
}
global.Option=global.Image=El;const els={};
global.document={createElement:()=>new El(),getElementById:id=>els[id]??=new El()};
global.location={search:'',protocol:'file:'};global.setInterval=()=>{};
const js=fs.readFileSync('lessons.html','utf8').split('<script>')[1].split('</script>')[0];
eval(js+`
let n=0;
for(const sub of ['physics','chemistry','higher_math']){
 $('level').value='HSC';$('level').onchange();$('subject').value=sub;$('subject').onchange();
 for(const p of ['1','2']){
 $('paper').value=p;$('paper').onchange();
 assert(!$('paper').hidden&&$('chapter').children.length);
 for(const o of $('chapter').children){assert(o.value.startsWith('hsc-'+sub+'-'+p+'-'));n++}
 $('search').value='ম';list();
 for(const b of $('list').children)if(b.dataset.key)assert(b.dataset.key.startsWith('hsc-'+sub+'-'+p+'-'));
 }}
 assert.equal(n,Object.keys(BONDHU_VIDEOS.topics).filter(k=>k.startsWith('hsc-')&&BONDHU_VIDEOS.topics[k].videos.length).length);
 for(const l of lessons){selectLesson(l);assert($('types').children.length>0);assert.equal($('paper').hidden,l.level==='SSC')}
 selectLesson(lessons.find(l=>l.key==='physics-11'));
 $('types').children.find(x=>x.textContent.includes('শ্রেণি সংযোগ')).onclick();
 assert(!$('exercise').hidden&&$('exercise').children.length>5);
 const played=[];
 play=()=>played.push([lesson.video.id,active.start]);
 for(const l of lessons)for(const p of l.parts){
   jump(l,p);
   assert.deepEqual(played.at(-1),[p.video.id,p.start]);
   assert($('external').href.includes('v='+p.video.id+'&t='+p.start+'s'));
 }
 console.log('PASS',n,lessons.length,played.length)
`);
