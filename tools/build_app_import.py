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
QUESTS = [
    ("q-cash-monthly", "월말 가용 현금 한 줄 적기", "finance", 1, 5, "2026-11-30",
     "기준일과 금액을 기록했다. 통장·증권·현금을 합한 가용액.", "plan-g1"),
    ("q-sleep-daily", "잠들기 전, 오늘의 수면 기록", "recovery", 2, 5, "2026-11-02",
     "취침·기상 시각 또는 총 수면시간을 적었다.", ""),
    ("q-poker-log", "포커 입출금 그때그때 적기", "finance", 2, 5, "2026-11-30",
     "은행→거래소, 거래소→은행 금액과 날짜를 적었다. 게임 손익이 아니라 통장에서 오간 돈.", "plan-g1"),
    ("q-ledger-oct", "10월 월별 소비 분석 화면 저장", "finance", 5, 10, "2026-11-03",
     "가계부 앱의 10월 월 합계와 '이체' 줄이 보이는 화면을 남겼다. G1 비교 기준선이 된다.", "plan-g1"),
    ("q-loan-toss", "토스 대출 조건 확인", "finance", 20, 15, "2026-11-08",
     "잔액·금리·고정변동·중도상환수수료·남은 기간을 적었다.", "plan-g1"),
    ("q-loan-kb", "KB 대출 조건 확인", "finance", 20, 15, "2026-11-08",
     "같은 다섯 가지를 적었다. 10/26 KBSAVINGS 236,940원이 이 상환인지도 함께 확인.", "plan-g1"),
    ("q-telecom", "통신 요금제와 약정 확인", "finance", 30, 15, "2026-11-08",
     "기본료 구성·약정 만료일·위약금을 적었다. 할부는 없는 것으로 확인됐다(FACT-0179).", "plan-g1"),
    ("q-subscriptions", "쓰지 않는 정기결제 정리", "finance", 30, 15, "2026-11-09",
     "정기결제 목록을 보고 해지한 것과 월 절감액을 적었다.", "plan-g1"),
    ("q-housing", "주거 계약서에서 만료일과 통보 기한 확인", "finance", 15, 15, "2026-11-15",
     "만료일(2027-04 추정)과 갱신 통보 기한을 계약서로 확인했다. 결정 시점이 2027-01~02 다.", "plan-g1"),
    ("q-review-nov", "11월 월간 검토", "career", 40, 20, "2026-11-30",
     "현금 잔액·실지출·포커 순유출·고정비 정리 결과를 모아 적었다.", "plan-g1"),
]

PLANS = [{
    "id": "plan-g1", "title": "월 지출 100만 줄이기", "goal": "11·12월 지출을 10월보다 월 100만 낮춘다",
    "domainId": "finance", "active": "A",
    "branches": [
        {"key": "A", "title": "본인이 정한 배분대로", "cost": 0, "hours": 2, "duration": 90,
         "result": "식비 30만 · 쇼핑 30만 · 포커 바이인 40만 축소",
         "trigger": "두 달 연속 식비 상한을 못 지키면 B 로", "switchCost": 0},
        {"key": "B", "title": "고정비 먼저 — 의지가 덜 드는 쪽", "cost": 0, "hours": 3, "duration": 90,
         "result": "통신·보험·대출금리 조건을 바꿔 매달 자동으로 줄인다",
         "trigger": "조건 변경이 불가하거나 절감이 10만 미만이면 A 로 돌아간다", "switchCost": 0},
        {"key": "C", "title": "기록만 이어간다", "cost": 0, "hours": 0.5, "duration": 90,
         "result": "월말 현금과 실지출만 빠짐없이 적는다",
         "trigger": "여유가 생기면 A 또는 B 로", "switchCost": 0},
    ],
}]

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
                    "status": "ready", "criterion": c, "planId": p, "completedAt": None}
                   for i, t, d, m, x, due, c, p in QUESTS],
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
