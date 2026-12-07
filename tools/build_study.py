#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""학습실 데이터(study.js) 생성·검증.

`tools/study_topics.py`의 30주제 원고를 읽어
  - 최근 11회차(57·59·61·64·66·67·69·72·74·75·78)의 실제 문항과 대조해
    주제별 '최근 N회 출제' 빈도를 계산하고
  - 원고에 적어 둔 기출 문항 ID가 실제로 있는지(그리고 최근 회차인지) 확인한 뒤
  - ../study.js 로 쓴다 (window.CBT_STUDY).

사용: python3 tools/build_study.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from study_topics import TOPICS  # noqa: E402

RECENT_MIN = 57
GROUPS = ["공학", "재료", "설계", "검사", "경영"]
GROUP_LABEL = {"공학": "용접공학", "재료": "용접재료", "설계": "용접설계시공",
               "검사": "검사·자동화", "경영": "공업경영"}


def main():
    data = json.load(open(os.path.join(ROOT, "questions.json"), encoding="utf-8"))
    qs = data["questions"]
    recent = [q for q in qs if q["round"] >= RECENT_MIN]
    by_id = {q["id"]: q for q in qs}
    recent_rounds = sorted({q["round"] for q in recent})

    assert len(TOPICS) == len({t["id"] for t in TOPICS}), "주제 id 중복"
    out = []
    problems = []
    for t in TOPICS:
        key = t["id"]
        assert t["g"] in GROUPS, f"{key}: 잘못된 과목군 {t['g']}"
        pat = re.compile(t["pat"])
        hits = [q for q in recent if pat.search((q.get("topic") or "") + " " + q["q"])]
        rounds = sorted({q["round"] for q in hits})
        qids = t["q"]
        assert 2 <= len(qids) <= 3, f"{key}: 기출 {len(qids)}개"
        for qid in qids:
            q = by_id.get(qid)
            if not q:
                problems.append(f"{key}: 없는 문항 {qid}")
            elif q["round"] < RECENT_MIN:
                problems.append(f"{key}: 최근 회차 아님 {qid} ({q['round']}회)")
        out.append(dict(
            id=key, g=t["g"], gl=GROUP_LABEL[t["g"]], t=t["t"], e=t["e"], lead=t["lead"],
            why=t["why"], pts=[list(p) for p in t["pts"]], f=t.get("f", ""), fx=t.get("fx", ""),
            traps=t["traps"], q=qids,
            freq=len(rounds), rounds=rounds, n=len(hits),
        ))

    if problems:
        print("문제 발견:")
        for p in problems:
            print("  -", p)
        sys.exit(1)

    payload = {
        "version": "1.0.4",
        "built": "2026-12-07",
        "recentRounds": recent_rounds,
        "groups": [["all", "전체"]] + [[g, GROUP_LABEL[g]] for g in GROUPS],
        "topics": out,
    }
    js = "/* 학습실 — 최근 기출 원리 공부. build_study.py 가 questions.json 과 대조해 만든다. */\n" \
         "window.CBT_STUDY=" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    path = os.path.join(ROOT, "study.js")
    with open(path, "w", encoding="utf-8") as f:
        f.write(js)

    print(f"study.js 작성 — 주제 {len(out)}개 · {os.path.getsize(path):,} bytes")
    print(f"최근 회차 {recent_rounds} · 대상 문항 {len(recent)}")
    for t in out:
        print(f"  {t['id']:6s} {t['gl']:6s} 최근 {t['freq']:2d}회 출제 (관련 {t['n']:3d}문항) "
              f"기출 {','.join(t['q'])}  {t['t']}")
    from collections import Counter
    print("과목군:", dict(Counter(t["g"] for t in out)))


if __name__ == "__main__":
    main()
