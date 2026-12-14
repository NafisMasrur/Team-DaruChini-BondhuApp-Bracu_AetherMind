global.window=global;global.addEventListener=()=>{};global.document={documentElement:{classList:{toggle(){}}},addEventListener(){},createElement(){return {}},head:{appendChild(){}}};require('./videos.js');require('./related-videos.js');
const {matchType,suggestion}=BondhuVideos;let n=0;
for(const [key,t] of Object.entries(BONDHU_VIDEOS.topics)){
for(const v of t.videos){if(!/^[\w-]{11}$/.test(v.id)||!v.channel)throw Error(key);
for(const s of v.segments){n++;const r=matchType(s.label,'',key.startsWith('hsc')?11:9);if(!r||r.s.start!==s.start||r.key!==key||r.video.id!==v.id)throw Error('mismatch',key,s.label,r?.s.label)}
}}
console.log(n,suggestion('12 V, 4 Ω','phy_ohm',10,true,'m1').includes('&amp;t=5954s'));

const assert=require('node:assert/strict');
const cq=BondhuVideos.answerLessons({parts:['ত্বরণ ও মন্দন','গড় দ্রুতি ও গড় বেগ','ত্বরণ ও মন্দন'].map((lesson_topic,i)=>({part:'abc'[i],lesson_topic,lesson_chapter:2,subject:'physics'}))},'',10,false,'cq');
assert.equal((cq.match(/data-rv-play/g)||[]).length,2);
assert.ok(cq.includes('Part a, c')&&cq.includes('youtube.com/watch'));
assert.ok(BondhuVideos.answerLessons({subject:'chemistry',source:{chapter_no:4}},'?',10,false,'test').includes('Chapter overview'));
assert.ok(BondhuVideos.answerLessons({},'?',10,false,'test').includes('lessons.html'));
for(const [q,type,seconds] of [['১২ ভোল্ট ও ৪ ওহম হলে প্রবাহ কত?', '',5954],['তুল্যরোধ নির্ণয় কর','phy_ohm',6552],['How many moles?', '',2347],['ঘর্ষণ বল কত?', 'phy_force',4356],['what about photosynthesis?', '',undefined],['চল বিদ্যুৎ','',undefined]])assert.equal(matchType(q,type,10)?.s.start,seconds,q);
