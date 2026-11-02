import {chromium,devices} from '@playwright/test';
const URL='https://dltkdals0118.github.io/LIFE/';
const sum=s=>(s.match(/\d+/g)??['255','255','255']).slice(0,3).reduce((a,b)=>a+Number(b),0);
const b=await chromium.launch();
for(const [label,ctxOpts] of [['desktop',{}],['mobile',devices['iPhone 13']]]){
  const ctx=await b.newContext(ctxOpts);
  const p=await ctx.newPage();
  await p.goto(URL,{waitUntil:'networkidle'});
  const email=p.getByLabel('이메일');
  await email.click();
  await email.fill('dltkdals0118@example.com');
  const bg=await email.evaluate(el=>getComputedStyle(el).backgroundColor);
  const fg=await email.evaluate(el=>getComputedStyle(el).color);
  const bd=await email.evaluate(el=>getComputedStyle(el).borderColor);
  const ok=sum(bg)<150&&sum(fg)>450;
  console.log(`${label.padEnd(8)} 배경 ${bg.padEnd(22)} 글자 ${fg.padEnd(22)} 테두리 ${bd.padEnd(20)} → ${ok?'읽힌다 OK':'문제'}`);
  await p.screenshot({path:`test-results/live-${label}-typing.png`});
  await ctx.close();
}
await b.close();
