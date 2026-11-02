import {chromium} from '@playwright/test';
const URL='https://dltkdals0118.github.io/LIFE/';
const b=await chromium.launch();const p=await (await b.newContext()).newPage();
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(URL,{waitUntil:'networkidle'});
await p.getByRole('button',{name:'로그인 없이 둘러보기'}).click();
await p.getByRole('heading',{name:'오늘도, 나의 속도로'}).waitFor();
// 결과 등급 모달
await p.getByRole('button',{name:/완료$/}).first().click();
const modal=await p.getByRole('button',{name:/절반쯤 했어요/}).isVisible().catch(()=>false);
console.log('결과 선택 모달:', modal?'뜬다':'안 뜬다');
if(modal){await p.getByRole('button',{name:/절반쯤 했어요/}).click();
  await p.waitForTimeout(600);
  console.log('절반 선택 후 토스트:', await p.getByRole('status').first().innerText().catch(()=>'(없음)'));}
// 차트
await p.getByRole('button',{name:'나의 기록'}).first().click();
await p.getByRole('heading',{name:'현금의 흐름'}).waitFor();
await p.waitForTimeout(1500);
const pts=await p.locator('.cash-point').count();
const line=await p.locator('.cash-line').count();
console.log(`차트: 선 ${line}개 · 점 ${pts}개`);
await p.screenshot({path:'test-results/live-records.png',fullPage:true});
console.log('페이지 에러:', errs.length?errs:'없음');
await b.close();
