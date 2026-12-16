// Makes the sample "phone photo" of a printed question used in the photo scene (drawn here, not a real student's paper).
const {chromium} = require('playwright-core');
const html = `<html><body style="margin:0;width:1200px;height:900px;background:radial-gradient(circle at 30% 20%,#7a5a3c,#3e2a1a);display:flex;align-items:center;justify-content:center;font-family:'Kalpurush','Nirmala UI',sans-serif">
<div style="width:980px;padding:56px 64px;background:linear-gradient(170deg,#fbf8f0,#ece6d6);transform:rotate(-2.2deg);box-shadow:0 30px 60px rgba(0,0,0,.5);color:#1d1d1d">
<div style="font-size:26px;color:#555;border-bottom:2px solid #999;padding-bottom:10px;margin-bottom:26px">পদার্থবিজ্ঞান · অনুশীলনী · প্রশ্ন ৭</div>
<div style="font-size:44px;line-height:1.6">৫ kg ভরের একটি বস্তুর ওপর ৩৫ N বল প্রয়োগ করা হলো। ঘর্ষণ বল ৫ N হলে বস্তুটির ত্বরণ কত?</div>
</div></body></html>`;
(async () => {
  const b = await chromium.launch({executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const p = await b.newPage({viewport: {width: 1200, height: 900}});
  await p.setContent(html); await p.waitForTimeout(500);
  await p.screenshot({path: 'assets/sample-question-photo.jpg', type: 'jpeg', quality: 88});
  await b.close();
})();
