import {chromium} from '@playwright/test';
import {readFileSync} from 'node:fs';
const ws=JSON.parse(readFileSync('../private_raw/life-app-import.json','utf8'));
const b=await chromium.launch();
for(const [name,vw] of [['desktop',1440],['mobile',390]]){
 const ctx=await b.newContext({viewport:{width:vw,height:1000}});
 const p=await ctx.newPage();
 await p.addInitScript(()=>{localStorage.setItem('life:mode','personal');localStorage.setItem('life:gate','local');});
 await p.goto('http://127.0.0.1:4173/LIFE/',{waitUntil:'domcontentloaded'});
 await p.evaluate(async env=>{await new Promise((res,rej)=>{const r=indexedDB.open('keyval-store',1);
   r.onupgradeneeded=()=>r.result.createObjectStore('keyval');
   r.onsuccess=()=>{const tx=r.result.transaction('keyval','readwrite');
     tx.objectStore('keyval').put(env,'life:workspace:guest');tx.oncomplete=()=>res();tx.onerror=()=>rej(tx.error);};
   r.onerror=()=>rej(r.error);});},{data:ws,revision:0,dirty:false,requestId:'seed'});
 await p.reload({waitUntil:'networkidle'});
 await p.getByRole('button',{name:'나의 기록'}).first().click().catch(()=>{});
 await p.getByRole('heading',{name:'현금의 흐름'}).waitFor({timeout:15000});
 await p.waitForTimeout(1600);
 const texts=await p.locator('.cash-point text').allInnerTexts();
 const boxes=await p.locator('.cash-point text').evaluateAll(els=>els.map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.x),Math.round(r.right),Math.round(r.y)];}));
 let overlap=0;
 for(let i=0;i<boxes.length;i++)for(let j=i+1;j<boxes.length;j++){
  const [ax,ar,ay]=boxes[i],[bx,br,by]=boxes[j];
  if(Math.abs(ay-by)<8 && ax<br && bx<ar) overlap++;
 }
 const svg=await p.locator('.cash-chart svg').evaluate(e=>{const r=e.getBoundingClientRect();const vb=e.getAttribute('viewBox').split(' ');
   return {cssW:Math.round(r.width),vbW:Number(vb[2]),ratio:+(r.width/Number(vb[2])).toFixed(3)};});
 console.log(`${name.padEnd(8)} 라벨 ${texts.length}개 · 겹침 ${overlap}건 · SVG 폭 ${svg.cssW}px / viewBox ${svg.vbW} = 배율 ${svg.ratio}`);
 console.log(`         ${texts.join(' | ')}`);
 await p.screenshot({path:`test-results/chart-${name}.png`,fullPage:false});
 await ctx.close();
}
await b.close();
