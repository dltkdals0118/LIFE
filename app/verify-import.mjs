import {readFileSync} from 'node:fs';
import {parseBackup} from './src/model.ts';
const raw=JSON.parse(readFileSync('../private_raw/life-app-import.json','utf8'));
const ws=parseBackup(raw);
console.log('검증 통과');
console.log(`  퀘스트 ${ws.quests.length} · 관측 ${ws.observations.length} · 플랜 ${ws.plans.length}`);
const byDue={};
for(const q of ws.quests) (byDue[q.due] ??= []).push(q.title);
for(const [d,t] of Object.entries(byDue).sort()) console.log(`  ${d}  ${t.length}개  ${t.join(' / ')}`);
