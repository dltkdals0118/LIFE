# LIFE 작업 규칙
## 시작 순서
README.md → state/STATUS.md → prompts/MASTER_PROMPT.md → 작업 관련 docs 문서를 읽는다.
사용자의 최신 지시가 우선한다. 문서에서 '계획됨'인 기능을 구현·실행 완료로 말하지 않는다.

## 명령어로 이어가기
```
python tools/next.py              # 지금 이어갈 자리 (경과일·마일스톤·빈 칸·이번 주 행동·열린 결정)
python tools/next.py --json       # 기계용
powershell -File tools/life.ps1         # 위를 돌린 뒤 Codex 대화 시작
powershell -File tools/life.ps1 -StatusOnly
```
`next.py` 는 **판정하지 않고 관측값만 낸다.** 아무것도 쓰지 않는다.

**스킬 정본은 `skills/life/SKILL.md` 다.** Codex 는 `~/.codex/skills/life/SKILL.md` 로 그것을 가리키고,
그 파일은 **포인터이며 내용을 복제하지 않는다** — 복제본은 반드시 뒤처진다.
Codex·Claude 어느 쪽이든 이 디렉터리에서 시작해 `AGENTS.md` 가 적용되게 한다.

## 커밋하면 시뮬레이션이 돈다 (2026-11-09)
사용자 지시: *"내가 여기에 내용을 입력하고 깃에 커밋 → 자동으로 시뮬레이션 굴러가게끔."*

```
input/inbox.tsv 에 한 줄 적는다  ->  git commit  ->  훅이 sim/run.py 를 돌린다
   -> reality/ 에 사실·출처 추가 -> simulation/_derived.json 파생 -> state/NOW.md 다시 씀
   -> tools/build_app_import.py 재생성 -> 'sim:' 커밋 하나 더
```

| | |
|---|---|
| 사람이 쓰는 파일 | **`input/inbox.tsv`** — 한 줄 = 한 관측. 형식은 `input/README.md` |
| 기계가 소유하는 파일 | `state/NOW.md` · `simulation/FORECAST.md` · `simulation/_derived.json` · `_forecast.json` · `_predictions.jsonl` · `input/.applied.json` — **손으로 고치지 않는다** |
| 가정 | `sim/assumptions.json` (ASM-0101~) · `sim/scenarios.json` (레버·경로) — 값이 아니라 가정이므로 근거가 붙는다 |
| 켜기/끄기 | `git config core.hooksPath .githooks` / `--unset`. 한 번만 건너뛰려면 `LIFE_SIM_SKIP=1 git commit …` |
| 되돌리기 | 엔진 커밋은 제목이 `sim:` 으로 시작한다. `git revert <커밋>` |
| 직접 돌리기 | `python sim/run.py` (예측까지 같이 돈다) · 예측만 `python sim/forecast.py` |

**엔진이 지키는 것** — 이걸 깨는 변경은 하지 않는다.
1. **판정하지 않는다.** 숫자와 '왜 못 구했는지'만 낸다. 좋다·나쁘다·점수를 만들지 않는다.
2. **모르는 값을 0 으로 채우지 않는다.** 안 적으면 `NOW.md` 가 *'이 줄을 적으면 채워진다'* 로 남긴다.
   **퀘스트가 하던 일(가서 알아봐)을 여기가 한다.**
3. **파생값은 `reality/` 에 쓰지 않는다.** 계약상 `simulated` 는 `simulation/` 전용이다.
4. **모르는 항목 이름은 조용히 버리지 않고 막는다.** 오타가 기록을 날리는 것보다 낫다.
5. **자기 경로만 커밋한다.** 훅은 `sim:` 커밋·rebase·merge 중에는 돌지 않는다.

### 앞날 — `simulation/FORECAST.md`
`sim/forecast.py` 가 같은 커밋에서 같이 돈다. **경우의 수**(최선 / 그럴듯한 / 아무것도 안 하면),
**손잡이 순위**(레버 하나만 당겼을 때 몇 달 뒤 차이), 경로마다 **무엇이 참이어야 하는가**(체크박스)를 낸다.

**학습형이라는 말의 뜻은 하나다 — 예측을 적어 두고 실제가 들어오면 맞았는지 센다.**
예측은 `simulation/_predictions.jsonl` 에 (만든 날 · 대상 달 · 경로 · 예측 현금) 으로 쌓이고,
그 달의 `cash` 기록이 들어오면 `FORECAST.md` 의 「지난 예측은 맞았나」에서 자동으로 대 본다.
**맞히는 것이 목적이 아니라 어느 가정이 틀렸는지 보려는 것이다** — 같은 방향으로 계속 틀리면 `sim/scenarios.json` 을 고친다.

레버는 **겹치지 않게** 나눠야 한다(`_overlap`). STABILIZE 의 절감 100만 중 40만은 포커 바이인이라
`poker` 레버로 옮겼다. 겹쳐 세면 최선이 과대평가된다.

**GitHub Actions 로는 못 한다.** 저장소가 공개이고 개인 기록은 로컬 `main` 에만 있다.
Actions 에서 돌리려면 `reality/`·`state/` 를 공개 원격에 올려야 한다 — 그래서 **로컬 훅이다.**

## 데이터와 판단
- 현실·진술·추정·미확인·가상 결과를 구분한다. docs/DATA_CONTRACT.md가 정본이다.
- 사용자 요청에 따라 이전 대화·기억을 출처·기준일·접근 한계가 붙은 draft 후보로 먼저 정리할 수 있다. 현재 사실로 확정하지 않는다.
- 2026-10-28 사용자가 과거 기록 선반영 후 점진 수정을 요청했다. PROFILE_DRAFT를 먼저 읽고 변경·누락만 질문한다.
- 없는 값을 0으로 채우지 않는다. 모르거나 답변 보류면 null과 사유를 기록한다.
- 질문은 한 번에 5~8개, 이미 답한 항목은 변화 또는 모순이 있을 때만 재질문한다.
- 조사 기록의 검증은 인격 평가가 아니다. 사용자의 선택·감정·보류를 존중한다.
- 임의의 성공 확률, 건강 점수, 연봉 인상률을 사실처럼 제시하지 않는다.
- 실제 금융·의료·법률·제도 판단은 당시 공식 근거를 확인하고 출처·기준일을 남긴다.
- 의학적 진단이나 약물 변경을 시뮬레이션의 결론으로 만들지 않는다.

## 변경과 기록
- 본 저장소가 LIFE의 정본이다. WACUS_Agents는 참고 자료이며 수정·동기화 대상이 아니다.
- 현실 기준점은 사용자 검토 후 확정한다. 이는 개인 사실의 정확성 확인이지 모든 문서 편집의 승인 절차가 아니다.
- 원본 증빙과 인증정보는 커밋하지 않는다. 정리된 최소한의 사실만 저장한다.
- 대상 파일을 명시해 커밋한다. 다른 작업의 변경을 섞거나 force push하지 않는다.
- 재개할 다음 행동과 미확인 항목을 state에 남긴다.
- 역할 명세는 검토 관점이다. 실제 서브에이전트를 실행하지 않았다면 여러 에이전트가 검수했다고 말하지 않는다.
- 실제 외부 전송·예약·자동화는 별도 명시적 요청 범위에서만 한다.
