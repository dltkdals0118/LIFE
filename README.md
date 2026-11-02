# LIFE — 현실 기반 인생 설계와 시뮬레이션

웹 프로그램 설계: [앱 설계 문서](docs/app/README.md) — UI·플랜 ABC·퀘스트·성장·동기화·보상. 현재 설계 단계.
현실 기준점과 목표, 실행 기록을 관리하는 개인 인생 설계 프로젝트.

**현재: 설계 v0.1 / 과거 기록 기반 프로필 초안 반영 / 현실 기준점 미확정 / 시뮬레이션 미실행.**

[현재 상태 초안](reality/PROFILE_DRAFT.md)을 읽고 달라진 부분부터 수정한다.
기준일 후보: 2026-10-28, 시간대 Asia/Seoul, 통화 KRW.
이 릴리스는 운영 가능한 문서 체계다. 재무 계산 프로그램·자동 에이전트·대시보드는 아직 구현하지 않았다.

## 먼저 읽기
1. [전체 설계](docs/MASTER_PLAN.md)
2. [운영 프롬프트](prompts/MASTER_PROMPT.md)
3. [진행 현황과 다음 행동](state/STATUS.md)
4. [TURN 1 조사 안내](intake/README.md)
5. [개발 로드맵](docs/ROADMAP.md)

## 핵심 흐름
조사 → 근거 정리 → 모순 확인 → 현실 기준점 확정 → 경로 비교 → 분기 시뮬레이션 → 실제 실행 → 재평가.
현실은 reality, 가상 결과는 simulation에 기록한다. 가상 결과로 현실을 덮어쓰지 않는다.

## 문서 지도
| 경로 | 책임 |
|---|---|
| AGENTS.md | 저장소 작업 규칙 |
| prompts/ | 세션을 재개하는 운영 프롬프트 |
| docs/ | 구조·데이터·재무·시뮬레이션·검수·개인정보·화면 설계 |
| docs/SESSION_PROVENANCE.md | 이 저장소가 나온 GPT 세션과 커밋 대조 기록 |
| tools/ | 보조 스크립트. **`next.py` 가 지금 이어갈 자리를 낸다** · `life.ps1` 재개 래퍼 · 계산기 3종 |
| skills/ | 에이전트 스킬 정본. `life/SKILL.md` — Codex `~/.codex/skills/life` 가 이것을 가리킨다 |
| intake/ | 9개 영역의 정밀 조사 질문 |
| templates/ | 사실·기준점·TURN·실행·결정 기록 양식 |
| reality/ | 출처를 갖춘 현실 기록과 확정 기준점 |
| simulation/ | 기준점에 연결되는 가상 경로 |
| execution/ | 실제 행동·관측·검토 |
| state/ | 현재 단계·열린 질문·인수인계 |
| decisions/ | 구조와 선택의 결정 이력 |

## 사용 방법
```
python tools/next.py          # 지금 이어갈 자리부터 본다
powershell -File tools/life.ps1     # 상태를 출력하고 Codex 대화를 시작한다
```
또는 새 대화에서 “LIFE 저장소의 AGENTS.md, state/STATUS.md, prompts/MASTER_PROMPT.md를 읽고 이어서 진행해줘”라고 요청한다.
Codex·Claude 둘 다 `skills/life/SKILL.md` 를 스킬 정본으로 쓴다.
대화에 저장소 접근이 없다면 접근 가능한 파일을 제공한 범위에서만 진행한다.
명령 목록은 [워크플로](docs/WORKFLOWS.md)의 대화용 명령이다. 설치된 CLI나 예약 자동화가 아니다.

## 이번 릴리스의 범위
- 9개 조사 영역, 역할별 검토 책임, 단계 전환 기준.
- 자금·부채·시간 계산 명세와 테스트 요구사항.
- 2036년까지 분기 시뮬레이션, 90일 실행, 주간·월간 검토 설계.
- 과거 진술과 저장소 관측을 출처별 draft 후보로 입력했다. 현재 값 확정 전이며 게임 저장값은 제외했다.
- 원본 증빙·인증정보·불필요한 식별정보는 저장하지 않는다.

## 실제 포커 기록
[포커 근거 요약](reality/poker/README.md) · [정합성 감사](reality/poker/RECONCILIATION_20261028.md) · [이벤트·입출금 원장 계약](docs/POKER_LEDGER_SPEC.md).

2026-10-28 역사적 파일 2개에서 41,436핸드 직접 재집계, Career/Gecko 이전 대화 자료를 출처가 붙은 draft로 반영했다. 수익/ROI 또는 최신 현금 잔액으로 확정하지 않는다.
