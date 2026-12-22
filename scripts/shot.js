const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1280,height:800}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/index.html');await p.waitForTimeout(800);
await p.screenshot({path:'work/1.png'});
await p.fill('#q','pierre paquelet');await p.keyboard.press('Enter');await p.waitForTimeout(900);await p.screenshot({path:'work/2.png'});
await p.click('#fit');await p.waitForTimeout(700);await p.click('[data-l="0"]');await p.waitForTimeout(700);await p.click('#in');await p.click('#in');await p.click('#in');await p.waitForTimeout(100);await p.screenshot({path:'work/3.png'});
await p.click('#fc');await p.waitForTimeout(700);await p.screenshot({path:'work/5.png'});await p.click('#ry');await p.waitForTimeout(500);await p.screenshot({path:'work/7.png'});await p.fill('#q','catherine baillon');await p.keyboard.press('Enter');await p.waitForTimeout(800);await p.screenshot({path:'work/6.png'});const m=await b.newPage({viewport:{width:390,height:780},colorScheme:'dark'});await m.goto('file://'+process.cwd()+'/index.html');await m.waitForTimeout(700);await m.screenshot({path:'work/4.png'});
for(const l of[0,1,2,3])if(!await p.isVisible(`[data-l="${l}"]`))console.log('hidden',l);console.log(await p.textContent('#sum'),await p.evaluate(()=>{const l=document.querySelector('#lines');return [l.scrollWidth,l.clientWidth]}));await b.close()})()
