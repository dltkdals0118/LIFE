# -*- coding: utf-8 -*-
"""앱에 넣을 초기 데이터를 만든다. 작성: WACUS

    python tools/build_app_import.py            # private_raw/life-app-import.json 생성
    python tools/build_app_import.py --print    # 내용만 출력

왜 스크립트인가: 출력 파일은 `private_raw/`(gitignore)라 이력이 남지 않는다.
**무엇을 넣었는지는 이 파일이 기록한다.** 값을 고치려면 여기를 고치고 다시 돌린다.

지킬 것
- **확인된 값만 넣는다.** 추정이면 note 에 적는다. 없는 값을 지어내지 않는다.
- **수면은 넣지 않는다** — 최근 3일치뿐이고 날짜 대응이 추정이다(FACT-0073). 본인이 오늘부터 적는다.
- 보상·예산은 비워 둔다. 본인이 정할 몫이다.
- 스키마는 `app/src/model.ts` 의 workspaceSchema 다. 바뀌면 여기도 바꾼다.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

DOMAINS = [
    {"id": "finance", "name": "재정 운영", "color": "sage", "icon": "wallet"},
    {"id": "recovery", "name": "회복 습관", "color": "teal", "icon": "sprout"},
    {"id": "career", "name": "일과 성장", "color": "blue", "icon": "briefcase"},
    {"id": "learning", "name": "배움", "color": "amber", "icon": "book"},
    {"id": "relationships", "name": "관계", "color": "rose", "icon": "heart"},
    {"id": "creative", "name": "창작", "color": "violet", "icon": "sparkles"},
]

# 확인된 관측만. 출처를 note 에 남긴다.
OBSERVATIONS = [
    ("obs-cash-20260730", "cash", 14_000_000, "2026-07-30", "자기보고 · 과거 기준점"),
    ("obs-cash-20261028", "cash", 6_000_000, "2026-10-28", "자기보고 · FACT-0062"),
    ("obs-cash-20261031", "cash", 5_000_000, "2026-10-31", "본인 확인 · FACT-0176"),
    ("obs-pokerout-202610", "poker-out", 2_600_000, "2026-10-31",
     "10월 은행→빗썸 합계 20만×13건 · FACT-0174 · 월 합계를 월말에 한 줄로"),
    ("obs-pokerin-202610", "poker-in", 1_674_593, "2026-10-31",
     "10월 빗썸→은행 실수령 4건 · FACT-0174 · 순유출 925,407원"),
    ("obs-hours-20261029", "hours", 16.5, "2026-10-29",
     "주 가용 추정 · 평일 6.5h(포커 5h/일 기준) + 주말 10h · FACT-0166·0168. 보수적인 쪽"),
]

# 반복 기록 습관과, 지금 비어 있는 칸을 채우는 확인 작업.
# due 를 흩어 두어 '오늘 할 일'이 3개를 넘지 않게 한다.
# (id, 제목, 분야, 분, XP, 마감, 완료기준, 플랜, 반복)
# 매일·매월 하는 것은 반복으로 둔다 — 완료하면 다음 회차가 자동으로 생긴다.
# (id, 제목, 분야, 분, XP, 마감, 완료기준, 플랜, 반복)
# **매일 하는 것은 반복으로 둔다** — 완료하면 다음 회차가 자동으로 생기고, 완료 기록은 그대로 남는다.
# 그래야 '몇 번 중 몇 번을 끝까지 했나'(완주율)를 셀 수 있다.
QUESTS = [
    ("q-cash-monthly", "월말 가용 현금 한 줄 적기", "finance", 1, 5, "2026-11-30",
     "기준일과 금액을 기록했다. 통장·증권·현금을 합한 가용액.", "plan-g1", "none"),
    ("q-sleep-daily", "잠들기 전, 오늘의 수면 기록", "recovery", 2, 5, "2026-11-03",
     "취침·기상 시각 또는 총 수면시간을 적었다.", "plan-sleep", "daily"),
    ("q-poker-log", "포커 입출금 그때그때 적기", "finance", 2, 5, "2026-11-30",
     "은행→거래소, 거래소→은행 금액과 날짜를 적었다. 게임 손익이 아니라 통장에서 오간 돈.", "plan-poker", "none"),
    ("q-math", "칸아카데미 수학 15분", "learning", 15, 10, "2026-11-03",
     "15분을 풀었다. 포커의 확률·기댓값과 겹치는 단원부터.", "plan-study", "daily"),
    ("q-english", "포커 중에 영어 자료 하나", "learning", 10, 8, "2026-11-03",
     "전략 글·포럼·핸드 리뷰 중 하나를 영어로 읽었다. 포커 시간 안에서 한다.", "plan-study", "daily"),
    ("q-read", "책 10쪽", "learning", 15, 10, "2026-11-03",
     "과학·사회 분야로 10쪽. 다 이해하지 않아도 된다.", "plan-study", "daily"),
    ("q-ledger-oct", "10월 월별 소비 분석 화면 저장", "finance", 5, 10, "2026-11-03",
     "가계부 앱의 10월 월 합계와 '이체' 줄이 보이는 화면을 남겼다. G1 비교 기준선이 된다.", "plan-g1", "none"),
    ("q-loan-toss", "토스 대출 조건 확인", "finance", 20, 15, "2026-11-08",
     "잔액·금리·고정변동·중도상환수수료·남은 기간을 적었다. 11월 예정에 3건이 보인다.", "plan-debt", "none"),
    ("q-loan-kb", "KB 대출 조건 확인", "finance", 20, 15, "2026-11-08",
     "같은 다섯 가지를 적었다. 10/26 KBSAVINGS 236,940원이 이 상환인지도 함께 확인.", "plan-debt", "none"),
    ("q-telecom", "통신 요금제와 약정 확인", "finance", 30, 15, "2026-11-08",
     "기본료 구성·약정 만료일·위약금을 적었다. 화면에 KT 24,800 과 U+ 164,907 이 따로 보인다.", "plan-g1", "none"),
    ("q-subscriptions", "쓰지 않는 정기결제 정리", "finance", 30, 15, "2026-11-09",
     "쿠팡·토스프라임·스포티파이·넷플릭스 합 29,880원. 해지한 것과 월 절감액을 적었다.", "plan-g1", "none"),
    ("q-housing", "주거 계약서에서 만료일과 통보 기한 확인", "finance", 15, 15, "2026-11-15",
     "만료일(2027-04 추정)과 갱신 통보 기한을 계약서로 확인했다. 결정 시점이 2027-01~02 다.", "plan-housing", "none"),
    ("q-review-nov", "11월 월간 검토", "career", 40, 20, "2026-11-30",
     "현금 잔액·실지출·포커 순유출·고정비 정리 결과를 모아 적었다.", "plan-g1", "none"),
]

# 플랜은 '지금 하는 것' 하나로 끝나지 않는다. **무너질 때와 열릴 때를 미리 적어 두는 것**이 ABC 다.
# 전부 저장소 기록에 근거가 있다. 활성 경로(active)는 지금 실제로 가고 있는 길로 맞췄다.
# rule 이 있으면 조건이 맞을 때 앱이 스스로 신호를 낸다.
def _p(pid, title, goal, domain, active, branches):
    return {"id": pid, "title": title, "goal": goal, "domainId": domain, "active": active,
            "branches": [{"key": k, "title": t, "cost": c, "hours": h, "duration": d,
                          "result": r, "trigger": tg, "rule": rl, "switchCost": 0}
                         for k, t, c, h, d, r, tg, rl in branches]}

PLANS = [
    # ── 1. 지출 (G1, 1순위) ──
    _p("plan-g1", "월 지출 100만 줄이기", "11·12월 지출을 10월보다 월 100만 낮춘다", "finance", "A", [
        ("A", "본인이 정한 배분대로", 0, 2, 90, "식비 30만 · 쇼핑 30만 · 포커 바이인 40만 축소",
         "두 달 연속 식비 상한을 못 지키면 B 로", {"when": "outcomes", "recent": 4, "weak": 3, "to": "B"}),
        ("B", "고정비 먼저 — 의지가 덜 드는 쪽", 0, 3, 90, "통신·보험·대출금리 조건을 바꿔 매달 자동으로 줄인다",
         "조건 변경이 불가하거나 절감이 10만 미만이면 A 로", None),
        ("C", "기록만 이어간다", 0, 0.5, 90, "월말 현금과 실지출만 빠짐없이 적는다",
         "세 번 연달아 해내면 다시 올라간다", {"when": "streak", "full": 3, "to": "A"}),
    ]),
    # ── 2. 부업 (G2, 후순위지만 적자 0 에는 필수) ──
    _p("plan-side", "부업 첫 거래 만들기", "돈이 입금된 유상 거래 1건. 금액은 상관없다", "career", "C", [
        ("A", "무상 진단서로 콜드 아웃리치", 0, 5, 90, "에이전트로 만든 SEO 진단서를 보내 첫 거래를 만든다",
         "30일 접촉 0건이면 접근을 바꾼다", {"when": "idle", "days": 30, "to": "C"}),
        ("B", "아는 경로부터", 0, 2, 90, "전 직장·지인 경로로 한 건을 먼저 만든다",
         "인맥 경로가 막히면 A 로", None),
        ("C", "자산만 쌓는다 (지금)", 0, 1, 90, "진단서 틀과 사례를 모아 두고 영업은 미룬다",
         "지출 절감이 두 달 연속 목표선을 넘으면 A 로 올린다", None),
    ]),
    # ── 3. 포커 (불가침 취미 FACT-0122. 줄이자는 제안이 아니라 '흔들렸을 때'를 미리 정해 두는 것) ──
    # 임계 300만은 10월 송금 실측 260만(FACT-0174)보다 위다. 지금 수준은 신호를 내지 않고
    # **그보다 더 나갈 때만** 알린다. 규칙이 보는 것은 송금액이고 회수는 보지 않는다 —
    # 10월 순유출은 92.5만이었다. 두 숫자를 섞지 않는다.
    _p("plan-poker", "포커 자금이 흔들릴 때", "통장에서 나가는 돈을 내가 정한 선 안에 둔다", "finance", "A", [
        ("A", "지금 선을 지킨다", 0, 0.2, 90, "월 통장 순유출을 본인이 정한 상한 안에서",
         "한 달 송금이 300만을 넘으면 B 로 (송금 기준 — 회수는 보지 않는다)",
         {"when": "observation", "kind": "poker-out", "op": "gt", "value": 3_000_000, "to": "B"}),
        ("B", "상한을 절반으로", 0, 0.2, 90, "같은 방식으로 하되 월 상한을 절반으로 낮춘다",
         "현금이 300만 아래로 내려가면 C 로", None),
        ("C", "기록만 하고 잠시 쉰다", 0, 0.1, 90, "입출금만 적고 신규 송금을 멈춘다",
         "현금이 회복되면 A 또는 B 로", None),
    ]),
    # ── 4. 이직·연봉 (퇴사 2027-01~03, 연봉협상 2027-01) ──
    _p("plan-job", "이직과 연봉", "근로소득을 지키거나 올린다", "career", "C", [
        ("A", "이직 준비를 시작한다", 0, 3, 120, "이력서·포트폴리오를 만들고 자리를 본다",
         "현금이 300만 아래로 내려가면 서두른다", {"when": "observation", "kind": "cash", "op": "lt", "value": 3_000_000, "to": "A"}),
        ("B", "연봉협상에 집중", 0, 1, 90, "2027-01 협상에서 올릴 근거를 모은다",
         "협상 결과가 세후 기준 지금과 같으면 A 로", None),
        ("C", "지금은 시점만 본다 (지금)", 0, 0.3, 120, "퇴사 시점과 조건만 정리해 둔다",
         "현금이 줄거나 협상 시점이 오면 올라간다", None),
    ]),
    # ── 5. 주거 (만료 2027-04, 결정 시점 2027-01~02 — 고정비의 40%) ──
    _p("plan-housing", "주거 2027-04 만료", "월 95만을 줄이거나, 줄일 수 없다면 그 이유를 안다", "finance", "C", [
        ("A", "더 싼 곳으로 옮긴다", 1_000_000, 4, 150, "통근 1시간 안에서 월세를 낮춘다",
         "통근 조건을 못 맞추면 B 로", None),
        ("B", "재계약하되 조건을 본다", 0, 2, 120, "인상 없이 재계약하거나 조건을 조정한다",
         "인상 요구가 있으면 A 로", None),
        ("C", "먼저 알아본다 (지금)", 0, 1, 90, "계약서의 만료일·통보 기한을 확인하고 시세만 본다",
         "2027-01 이 되면 A 또는 B 를 정해야 한다", None),
    ]),
    # ── 6. 채무 (4,700만 · 7.8% · 월 이자 30.6만) ──
    _p("plan-debt", "채무 조건 바꾸기", "납입액의 39%인 이자를 줄인다", "finance", "C", [
        ("A", "두 건 모두 전환을 시도", 0, 3, 90, "토스·KB 각각 더 낮은 금리로 갈아탄다",
         "한 쪽이라도 막히면 B 로", None),
        ("B", "금리 높은 쪽만", 0, 2, 90, "둘 중 비싼 쪽 하나만 바꾼다",
         "전환이 모두 불가하면 C 로", None),
        ("C", "조건부터 확인 (지금)", 0, 1, 60, "건별 금리·중도상환수수료·고정변동을 적는다",
         "조건이 모이면 A 또는 B 로", None),
    ]),
    # ── 7. 회복 (DEC-002 — 안정화의 둘째 축) ──
    _p("plan-sleep", "수면과 회복", "낮 졸림이 줄고 수면이 고르게", "recovery", "C", [
        ("A", "취침 시각을 고정한다", 0, 0.5, 90, "같은 시각에 눕고 7시간 이상",
         "수면이 6시간 아래로 내려가면 B 로", {"when": "observation", "kind": "sleep", "op": "lt", "value": 6, "to": "B"}),
        ("B", "주말만이라도 회복", 0, 0.3, 90, "주말에 몰아서라도 부족분을 메운다",
         "평일이 안정되면 A 로", None),
        ("C", "기록부터 (지금)", 0, 0.1, 90, "취침·기상 시각만 매일 적는다",
         "2주치가 모이면 A 또는 B 를 정한다", {"when": "streak", "full": 10, "to": "A"}),
    ]),
    # ── 8. 기초 학습 (FACT-0185) ──
    # **수능을 목표로 두지 않았다.** 목적이 밝혀지지 않았고(D-006) 수능 5영역 중 직접 덮는 것이 0이다.
    # 대신 '기초를 다시 쌓기'로 둔다 — 포커(확률·기댓값)·부업(영어 자료)·'책 출간'(FACT-0120)에 모두 붙는다.
    # 추가로 드는 시간은 하루 30분뿐이다. 영어는 포커 시간 안에서 간다.
    _p("plan-study", "기초를 다시 쌓기", "포커·일·읽기에 같이 쓰이는 기초를 매일 조금씩", "learning", "C", [
        ("A", "셋 다 — 수학·영어·책", 0, 3.5, 180, "수학 15분 + 포커 중 영어 + 책 10쪽",
         "다섯 번 중 세 번을 못 지키면 B 로", {"when": "outcomes", "recent": 5, "weak": 3, "to": "B"}),
        ("B", "포커에 바로 붙는 것만", 0, 1.8, 180, "수학과 영어만. 포커 실력으로 바로 돌아온다",
         "열 번 연달아 해내면 A 로", {"when": "streak", "full": 10, "to": "A"}),
        ("C", "책 10쪽부터 (지금)", 0, 1.8, 180, "가장 가벼운 하나만 매일",
         "일곱 번 연달아 해내면 B 로", {"when": "streak", "full": 7, "to": "B"}),
    ]),
]

# 보상은 '사실'이 아니라 **본인이 정하는 장치**다. 비워 두면 기능이 죽으므로 기본 세트를 넣는다.
# **전부 바꾸라고 둔 값이다** — 앱에서 제목·금액·조건을 고치고 지우면 된다.
#
# 고른 근거: 관심은 **음악·미술·포커**이고 하고 싶은 것은 **앨범 발매·책 출간·포커 대회 출전**이다(FACT-0120).
# 그래서 보상도 그 방향의 **작은 첫 걸음**으로 뒀다. 금액은 미확인이라(FACT-0141) 자리만 잡아 둔 값이다.
#
# XP 는 월 300 쯤 쌓인다고 보고 잡았다(퀘스트 20개 × 15XP).
#   250 ≈ 한 달 · 600 ≈ 두 달 · 900 ≈ 세 달(= 90일 계획 완주) · 1200 ≈ 넉 달
# 큰 보상일수록 멀리 둔 이유는, 오래 이어간 사람만 받는 것이 보상이기 때문이다.
REWARDS = [
    # ── 가까운 것 ── 시작하자마자 한 번은 받는다
    ("rw-first",   "첫 발자국",              "digital", 0,       30,  "",           "무엇이든 하나를 끝까지 해낸 날"),
    ("rw-morning", "알람 없는 주말 아침",      "real",    0,      100,  "recovery",   "돈이 들지 않는 가장 좋은 보상"),
    # ── 한두 달 ── 먹고 싶었던 것, 읽고 싶었던 것
    ("rw-meal",    "먹고 싶었던 한 끼",        "real",    50_000, 250,  "",           "벼르던 곳으로. 금액은 고쳐 주세요"),
    ("rw-book",    "읽고 싶었던 책 한 권",     "real",    20_000, 300,  "learning",   "다 읽지 않아도 된다"),
    ("rw-album",   "좋아하는 앨범 한 장",      "real",    30_000, 400,  "creative",   "음악은 관심 분야다(FACT-0120)"),
    ("rw-month",   "한 달을 이어간 사람",      "digital", 0,      500,  "",           "꾸준함은 크기보다 횟수다"),
    ("rw-show",    "보고 싶던 전시 한 번",     "real",    25_000, 600,  "creative",   "미술도 관심 분야다"),
    # ── 세 달 이상 ── 갖고 싶었던 것, 나가고 싶었던 자리
    ("rw-thing",   "갖고 싶었던 물건 하나",    "real",   200_000, 900,  "",           "90일을 이어간 보상. 무엇인지·얼마인지는 직접 적어 주세요"),
    ("rw-tourney", "포커 대회 출전",          "real",   300_000, 1200, "",           "일상 바이인이 아니라 '하고 싶은 것'의 대회(FACT-0120). 참가비는 대회마다 다릅니다"),
    ("rw-habit",   "끝까지 가는 습관",        "digital", 0,      1500, "",           "절반이 아니라 끝까지가 쌓였을 때"),
]
# 전체 누적 예산(월별로 초기화되지 않는다).
# **절감에 성공한 돈의 일부**를 보상으로 돌린다는 뜻의 자리값이다 — 써야 하는 돈이 아니라 쓸 수 있는 한도다.
# 큰 보상은 XP 조건이 높아 몇 달은 걸린다. **바꿀 값이다.**
REWARD_BUDGET = 300_000

EVENTS = [{"id": "ev-import", "at": "2026-11-02T14:00:00+09:00",
           "text": "확인된 10월 기록을 가져왔다 — 현금 3건, 포커 2건, 가용시간 1건"}]


def build():
    return {
        "schemaVersion": 1,
        "name": "나의 LIFE",
        "chapter": "선택지를 지키며 생활 안정화",
        "domains": DOMAINS,
        "quests": [{"id": i, "title": t, "domainId": d, "minutes": m, "xp": x, "due": due,
                    "status": "ready", "criterion": c, "partialCriterion": "", "minimumCriterion": "",
                    "planId": p, "repeat": rp, "completedAt": None, "outcome": None}
                   for i, t, d, m, x, due, c, p, rp in QUESTS],
        "plans": PLANS,
        "observations": [{"id": i, "kind": k, "value": v, "date": d, "note": n}
                         for i, k, v, d, n in OBSERVATIONS],
        "rewards": [{"id": i, "title": t, "type": ty, "cost": c, "requiredXp": xp,
                     "domainId": d, "note": n, "status": "wish", "spent": None,
                     "usedAt": None, "reservedAt": None}
                    for i, t, ty, c, xp, d, n in REWARDS],
        "reviews": [],
        "rewardBudget": REWARD_BUDGET,
        "events": EVENTS,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true", dest="show")
    a = ap.parse_args()
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    if a.show:
        print(text)
        return
    out_dir = os.path.join(ROOT, "private_raw")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "life-app-import.json")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    print(f"썼다: {out}")
    print(f"  분야 {len(data['domains'])} · 퀘스트 {len(data['quests'])} · "
          f"플랜 {len(data['plans'])} · 관측 {len(data['observations'])}")
    print(f"  보상 {len(data['rewards'])} · 예산 {REWARD_BUDGET:,}원")
    print("  수면은 넣지 않았다 — 3일치뿐이고 날짜 대응이 추정이다. 오늘부터 본인이 적는다.")
    print("  보상은 '사실'이 아니라 바꾸라고 둔 기본값이다. 제목·금액·조건을 앱에서 고치면 된다.")
    print("  관심(음악·미술·포커)과 하고 싶은 것(앨범·책·대회)을 근거로 골랐다 — FACT-0120.")


if __name__ == "__main__":
    main()
