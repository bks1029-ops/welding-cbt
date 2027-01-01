#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""그림으로 이해하기(materials.js) 생성 — 전 30토픽.

원문: projects/ai-collab-hub/welding/
  - 2027-01-01-materials-explainer.md            (기존 v1.0.5 용접재료 6토픽 — 이미 materials.js 에 있음)
  - 2027-01-01-engineering-explainer.md          (용접공학 11토픽)
  - 2027-01-01-materials-design-explainer.md     (재료 ce 1 + 설계시공 5토픽)
  - 2027-01-01-inspection-management-explainer.md(검사·자동화 3 + 공업경영 4토픽)

하는 일
  1) 위 MD 3개를 파싱해 새 토픽 24장 + 함정 OX 72문항을 만든다(bold → <b>, 코드 백틱 제거).
  2) 기존 materials.js 의 용접재료 5장 + OX 24문항은 그대로 살린다.
  3) ai-collab-hub/welding/diagrams/*.svg 24장을 PNG(폭 2000px · 256색 팔레트)로 렌더해
     assets/materials/<svg이름>.png 로 저장한다 (--render, MuPDF).
  4) ../materials.js 를 다시 쓴다.

사용: python3 tools/build_materials.py [--render]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HUB = os.path.normpath(os.path.join(ROOT, "..", "ai-collab-hub", "welding"))
DIAG = os.path.join(HUB, "diagrams")
ASSETS = os.path.join(ROOT, "assets", "materials")

GROUPS = [["all", "전체"], ["공학", "공학"], ["재료", "재료"], ["설계", "설계"], ["검사", "검사"], ["경영", "경영"]]
GL = {"공학": "용접공학", "재료": "용접재료", "설계": "용접설계시공", "검사": "검사·자동화", "경영": "공업경영"}

# 파일별 (경로, 챕터 g)
SOURCES = [
    ("2027-01-01-engineering-explainer.md", "공학"),
    ("2027-01-01-materials-design-explainer.md", None),  # 제목의 id 로 재료/설계를 가른다
    ("2027-01-01-inspection-management-explainer.md", None),  # id 로 검사/경영
]
ID_GROUP = {
    "ce": "재료",
    "joint": "설계", "dist": "설계", "res": "설계", "sym": "설계", "jig": "설계",
    "ndt": "검사", "dt": "검사", "auto": "검사",
    "chart": "경영", "qc": "경영", "work": "경영", "proc": "경영",
}

KEYS = {
    "rate": "허용사용률", "arc": "아크 자기제어", "pol": "정·역극성", "ac": "교류용접기 4종",
    "tig": "TIG", "mig": "MIG·CO₂", "spec": "특수용접", "def": "용접결함", "cov": "피복제",
    "gas": "가스용접·절단", "safety": "안전", "ce": "탄소당량·예열",
    "joint": "이음과 강도", "dist": "변형", "res": "잔류응력", "sym": "용접기호", "jig": "순서·지그",
    "ndt": "비파괴검사", "dt": "파괴시험", "auto": "자동화",
    "chart": "관리도", "qc": "샘플링·QC", "work": "동작경제", "proc": "공정·원가",
}

BOLD = re.compile(r"\*\*(.+?)\*\*")


def html(s):
    """마크다운 bold → <b>, 백틱 제거."""
    s = BOLD.sub(r"<b>\1</b>", s)
    return s.replace("`", "").strip()


def plain(s):
    return s.replace("**", "").replace("`", "").strip()


def parse_md(path, g_default):
    text = open(path, encoding="utf-8").read()
    # 교차 점검 요청 섹션은 토픽이 아니다
    text = text.split("\n## 교차 점검 요청")[0]
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    topics = []
    for part in parts:
        lines = part.splitlines()
        head = lines[0].strip()
        m = re.search(r"`([a-z]+)`", head)
        if not m:
            continue
        tid = m.group(1)
        g = g_default or ID_GROUP[tid]
        # 제목: 번호·id 표기를 떼고 나머지
        title = re.sub(r"^\d+\.\s*", "", head)
        title = re.sub(r"^`" + tid + r"`\s*·\s*", "", title)
        title = re.sub(r"\s*·\s*`" + tid + r"`\s*$", "", title)
        title = re.sub(r"\s*\(`" + tid + r"`\)\s*$", "", title).replace("`", "").strip()
        # 도식 파일
        img = None
        body = []
        quiz_raw = []
        in_quiz = False
        for ln in lines[1:]:
            mm = re.search(r"!\[[^\]]*\]\(diagrams/([^)]+)\)", ln)
            if mm:
                img = mm.group(1)
                continue
            if ln.startswith("**함정 OX**") or ln.strip().startswith("- **함정 OX**"):
                in_quiz = True
                continue
            if in_quiz:
                quiz_raw.append(ln)
            elif ln.startswith("- "):
                body.append(html(ln[2:]))
        if not img:
            raise SystemExit(f"{tid}: 도식 없음")
        # 퀴즈 파싱
        inline = []
        for ln in quiz_raw:
            s = ln.strip()
            m2 = re.match(r"^\d+\.\s*(.+)$", s)
            if m2:
                inline.append(m2.group(1).strip())
        details = "\n".join(quiz_raw)
        qa = []
        if "<details>" in details:
            # engineering 형식: 질문은 번호 목록, 정답은 <details> 안 "1. X — 해설"
            pre = details.split("<details>")[0]
            inside = details.split("<details>")[1].split("</details>")[0]
            qs = [m.group(1).strip() for m in re.finditer(r"^\s*\d+\.\s*(.+)$", pre, flags=re.M)]
            ans = {}
            for m in re.finditer(r"^\s*(\d+)\.\s*([OX])\s*(?:—|-)\s*(.+)$", inside, flags=re.M):
                ans[int(m.group(1))] = (m.group(2), m.group(3).strip())
            assert len(qs) == len(ans) == 3, f"{tid}: 질문 {len(qs)} 정답 {len(ans)}"
            for i, q in enumerate(qs, 1):
                a, w = ans[i]
                qa.append((plain(q), a, plain(w)))
        else:
            # 인라인 "… → **X**. 해설" (materials-design · inspection)
            for s in inline:
                m3 = re.match(r"^(.+?)\s*→\s*\*\*([OX])\*\*\.?\s*(.*)$", s)
                assert m3, f"{tid}: 퀴즈 형식 {s[:40]}"
                q, a, w = m3.group(1).strip(), m3.group(2), m3.group(3).strip()
                qa.append((plain(q), a, plain(w)))
            assert len(qa) == 3, f"{tid}: 퀴즈 {len(qa)}개"
        topics.append(dict(id=tid, g=g, gl=GL[g], key=KEYS[tid], title=title,
                           svg=img, png=img.replace(".svg", ".png"),
                           lines=body, quiz=qa))
    return topics


def render(svg, out_png, width=2000, colors=256):
    import pymupdf
    from PIL import Image
    d = pymupdf.open(svg)
    p = d[0]
    sc = width / p.rect.width
    pix = p.get_pixmap(matrix=pymupdf.Matrix(sc, sc))
    tmp = out_png + ".raw.png"
    pix.save(tmp)
    im = Image.open(tmp).convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                                 dither=Image.Dither.FLOYDSTEINBERG)
    im.save(out_png, optimize=True)
    os.remove(tmp)
    return im.size, os.path.getsize(out_png)


def main():
    do_render = "--render" in sys.argv
    new = []
    for fn, g in SOURCES:
        t = parse_md(os.path.join(HUB, fn), g)
        print(f"{fn}: {len(t)}토픽 — {[x['id'] for x in t]}")
        new += t
    assert len(new) == 24, len(new)

    # 기존 materials.js (용접재료 5장 + OX 24) 읽기
    old = None
    mp = os.path.join(ROOT, "materials.js")
    if os.path.exists(mp):
        s = open(mp, encoding="utf-8").read()
        m = re.search(r"window\.CBT_MATERIALS\s*=\s*(\{.*\})\s*;?\s*$", s, re.S)
        if m:
            old = json.loads(m.group(1))
    if old is None:
        raise SystemExit("기존 materials.js 를 읽지 못했습니다")
    old_topics = [t for t in old["topics"] if re.match(r"^m\d+$", t.get("id", ""))]
    old_quiz = [dict(q, g="재료") for q in old["quiz"] if q.get("n", 0) <= 24]
    assert len(old_topics) == 5 and len(old_quiz) == 24, (len(old_topics), len(old_quiz))
    for t in old_topics:
        t.setdefault("g", "재료")
        t.setdefault("gl", GL["재료"])

    by_id = {t["id"]: t for t in new}
    def mk(tid):
        t = by_id[tid]
        return dict(id=t["id"], g=t["g"], gl=t["gl"], key=t["key"], topicIds=[tid],
                    title=t["title"], img="assets/materials/" + t["png"],
                    alt=t["title"], lines=t["lines"])

    # 카드 순서: 공학 11 → 재료(ce + 기존 5) → 설계 5 → 검사 3 → 경영 4
    topics = []
    for tid in ["rate", "arc", "pol", "ac", "tig", "mig", "spec", "def", "cov", "gas", "safety"]:
        topics.append(mk(tid))
    topics.append(mk("ce"))
    for t in old_topics:
        topics.append(dict(id=t["id"], g="재료", gl=GL["재료"], key=t.get("key", ""), topicIds=t["topicIds"],
                           title=t["title"], img=t["img"], alt=t.get("alt", t["title"]),
                           lines=t.get("lines", []), **({"table": t["table"]} if t.get("table") else {})))
    for tid in ["joint", "dist", "res", "sym", "jig"]:
        topics.append(mk(tid))
    for tid in ["ndt", "dt", "auto"]:
        topics.append(mk(tid))
    for tid in ["chart", "qc", "work", "proc"]:
        topics.append(mk(tid))
    assert len(topics) == 29 and len({i for t in topics for i in t["topicIds"]}) == 30
    for i, t in enumerate(topics, 1):
        t["no"] = i

    # OX 퀴즈: 기존 24(재료) → 신규 72 (공학 → 재료 ce → 설계 → 검사 → 경영)
    quiz = []
    for q in old_quiz:
        quiz.append(dict(n=len(quiz) + 1, g="재료", gl=GL["재료"], key="용접재료", q=q["q"], a=q["a"], w=q["w"]))
    order = ["rate", "arc", "pol", "ac", "tig", "mig", "spec", "def", "cov", "gas", "safety", "ce",
             "joint", "dist", "res", "sym", "jig", "ndt", "dt", "auto", "chart", "qc", "work", "proc"]
    for tid in order:
        t = by_id[tid]
        for (q, a, w) in t["quiz"]:
            if tid == "ce" and q.startswith("0.3%C 이하"):
                w = "맞다. 0.3%C 이하 연강·순철은 예열 불필요, 중탄소강 이상은 예열·후열이 필요하다."
            if not w:
                w = "맞다." if a == "O" else "반대다."
            quiz.append(dict(n=len(quiz) + 1, g=t["g"], gl=t["gl"], key=t["key"], q=q, a=a, w=w))
    assert len(quiz) == 96, len(quiz)

    payload = {
        "title": "그림으로 이해하기",
        "intro": "외우는 법이 아니라 왜 그렇게 되는지를 잡는 정리입니다. 그림을 먼저 보고, 아래 한 줄을 읽으세요.",
        "credit": old.get("credit", "2027-01-01 · 피클 원문·시험 포인트 + 제미나이 비유 초안 + 뮤즈 도식·정리"),
        "chapters": GROUPS,
        "topics": topics,
        "quiz": quiz,
    }
    js = ("/* 그림으로 이해하기 · 전 30토픽 — 뮤즈·제미나이 2027-01-01 정리본을 tools/build_materials.py 로 앱 데이터로 옮김 */\n"
          "window.CBT_MATERIALS=" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(js)
    print(f"materials.js 작성 — 카드 {len(topics)}장(30토픽) · OX {len(quiz)}문항 · {os.path.getsize(mp):,} bytes")

    if do_render:
        tot = 0
        for t in new:
            svg = os.path.join(DIAG, t["svg"])
            png = os.path.join(ASSETS, t["png"])
            size, nb = render(svg, png)
            tot += nb
            print(f"  render {t['png']} {size[0]}x{size[1]} {nb // 1024}KB")
        print(f"PNG 24장 합계 {tot / 1048576:.2f}MB")


if __name__ == "__main__":
    main()
