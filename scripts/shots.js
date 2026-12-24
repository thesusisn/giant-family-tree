// Screenshot every view. Usage: node scripts/shots.js <site dir> <out dir>
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');const [,,dir,out,only]=process.argv
const T={html:'text/html',css:'text/css',js:'text/javascript',json:'application/json',webp:'image/webp'}
const s=http.createServer((q,r)=>{const f=path.join(dir,decodeURIComponent(q.url.split(/[?#]/)[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':T[f.split('.').pop()]||''});r.end(b)})}).listen(0,async()=>{
const u='http://localhost:'+s.address().port+'/',b=await chromium.launch();fs.mkdirSync(out,{recursive:true})
await Promise.all([['d',1440,810,'light'],['m',390,800,'light'],['p',720,860,'dark']].filter(a=>!only||a[0]==only).map(async([n,w,h,cs])=>{
const p=await b.newPage({viewport:{width:w,height:h},colorScheme:cs,reducedMotion:'reduce'});p.setDefaultTimeout(6000);p.on('pageerror',e=>console.log(n,'ERR',e.message));p.on('console',m=>m.type()=='error'&&!/fonts|ERR_/.test(m.text())&&console.log(n,m.text()))
const shot=async k=>{await p.waitForTimeout(700);await p.screenshot({path:`${out}/${n}-${k}.png`});const o=await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth);if(o)console.log(n,k,'overflow')}
await p.goto(u);await p.waitForFunction(()=>document.getElementById('load').hidden);await shot('tree')
await p.click('#find');await p.fill('#q','couture');await shot('search');await p.keyboard.press('Enter');await shot('person')
await p.click('[data-tab=Family]');await shot('family');await p.click('[data-close]')
for(const v of['artifacts','timeline','places','summary']){await p.click(`#tabs a[href="#${v}"]`);await p.waitForTimeout(v=='places'?1800:300);await shot(v)
 if(v=='artifacts'&&await p.waitForSelector('.art',{timeout:1500}).catch(()=>0)){await p.click('.art >> nth=5');await shot('viewer');await p.click('#vclose')}
 if(v=='timeline'){await p.evaluate(()=>document.getElementById('v-timeline').scrollTop=1500);await shot('timeline2');await p.click('[data-seg="All events"]');await shot('events')}
 if(v=='summary'){await p.evaluate(()=>document.getElementById('v-summary').scrollTop=1500);await shot('summary2');await p.evaluate(()=>document.getElementById('v-summary').scrollTop=99999);await shot('summary3');await p.click('[data-royal]',{force:true});await shot('royal')}
 if(v=='places'){await p.click('#find');await p.fill('#q','riviere-ouelle');await p.keyboard.press('Enter');await shot('place')}}
}));await b.close();s.close()})
