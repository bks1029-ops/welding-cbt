#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""전체 1,853문항 심화 해설·도해 → explanations.js + assets/explain/*.svg

원본: projects/ai-collab-hub/welding/explanations/all-1853-v1.json (커밋 e907807)
     + 같은 저장소 welding/diagrams/ 의 도해 SVG

하는 일
 1. questions.json 과 1:1 대조 — 문항 ID 1,853개 완전 일치, 정답(ans) 불일치 0,
    보기별 오답 이유(wrong_why)가 정답을 뺀 3개 보기와 정확히 대응하는지 확인.
 2. 앱에 필요한 필드만 남긴다: correct_why · wrong_why · tip · note(있을 때) ·
    visual{file, alt}(있을 때). review 메타·kind·concept_key·shows 등은 뺀다.
 3. 실제 참조되는 고유 도해 파일만 assets/explain/ 으로 복사한다(원본의 PNG 변환본
    47.6MB 대신 벡터 SVG 4.1MB — 같은 도해를 11배 이상 가볍게, 확대해도 선명하게).
 4. explanations.js: window.CBT_EXPLAIN = { "...": {...} };  (오프라인 APK 즉시 동작)

실행: python3 tools/build_explanations.py
"""
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUB = os.path.normpath(os.path.join(ROOT, '..', 'ai-collab-hub'))
SRC_JSON = os.path.join(HUB, 'welding', 'explanations', 'all-1853-v1.json')
QUESTIONS = os.path.join(ROOT, 'questions.json')
OUT_JS = os.path.join(ROOT, 'explanations.js')
OUT_DIR = os.path.join(ROOT, 'assets', 'explain')
REL_DIR = 'assets/explain'


def main():
    if not os.path.exists(SRC_JSON):
        sys.exit(f'missing source: {SRC_JSON}')
    src = json.load(open(SRC_JSON, encoding='utf-8'))
    items = src['items']
    questions = json.load(open(QUESTIONS, encoding='utf-8'))['questions']
    qmap = {q['id']: q for q in questions}

    errors = []
    if len(items) != len(questions):
        errors.append(f'문항 수 불일치: 원본 {len(items)} vs questions {len(questions)}')
    ids = [it['id'] for it in items]
    if len(set(ids)) != len(ids):
        errors.append('중복 문항 ID')
    for it in items:
        qid = it['id']
        q = qmap.get(qid)
        if not q:
            errors.append(f'{qid}: questions.json 에 없음')
            continue
        if q['ans'] != it['ans']:
            errors.append(f'{qid}: 정답 불일치 (원본 {it["ans"]} vs questions {q["ans"]})')
        if not (it.get('correct_why') or '').strip():
            errors.append(f'{qid}: correct_why 비어 있음')
        if not (it.get('tip') or '').strip():
            errors.append(f'{qid}: tip 비어 있음')
        ww = it.get('wrong_why') or {}
        expect = {str(k) for k in (1, 2, 3, 4) if k != it['ans']}
        if set(ww.keys()) != expect:
            errors.append(f'{qid}: wrong_why 키 {sorted(ww.keys())} != {sorted(expect)}')
        for k, v in ww.items():
            if not (v or '').strip():
                errors.append(f'{qid}: wrong_why[{k}] 비어 있음')
        vis = it.get('visual') or {}
        if vis.get('file'):
            if not os.path.exists(os.path.join(HUB, vis['file'])):
                errors.append(f'{qid}: 도해 파일 없음 {vis["file"]}')
            if not (vis.get('alt') or '').strip():
                errors.append(f'{qid}: 도해 alt 비어 있음')

    missing = [qid for qid in qmap if qid not in set(ids)]
    if missing:
        errors.append(f'해설 없는 문항 {len(missing)}개: {missing[:5]}')
    if errors:
        print('검증 실패:')
        for e in errors[:30]:
            print('  -', e)
        sys.exit(1)

    # ── 앱용 경량 데이터 + 도해 복사 ─────────────────────────────
    os.makedirs(OUT_DIR, exist_ok=True)
    used = {}
    bundle = {}
    for it in items:
        vis = it.get('visual') or {}
        entry = {
            'correct_why': it['correct_why'].strip(),
            'wrong_why': {str(k): v.strip() for k, v in sorted(it['wrong_why'].items(), key=lambda kv: int(kv[0]))},
            'tip': it['tip'].strip(),
        }
        if (it.get('note') or '').strip():
            entry['note'] = it['note'].strip()
        f = vis.get('file')
        if f:
            name = os.path.basename(f)
            if not re.match(r'^[A-Za-z0-9._-]+\.svg$', name):
                sys.exit(f'{it["id"]}: 도해 파일 이름 확인 필요 {f}')
            used[name] = f
            entry['visual'] = {'file': f'{REL_DIR}/{name}', 'alt': (vis.get('alt') or '').strip()}
        bundle[it['id']] = entry

    copied = 0
    total_bytes = 0
    for name, rel in sorted(used.items()):
        s = os.path.join(HUB, rel)
        d = os.path.join(OUT_DIR, name)
        if (not os.path.exists(d)) or os.path.getsize(d) != os.path.getsize(s) or \
                open(d, 'rb').read() != open(s, 'rb').read():
            shutil.copyfile(s, d)
            copied += 1
        total_bytes += os.path.getsize(d)
    # 참조되지 않는 옛 파일 정리
    removed = 0
    for fn in os.listdir(OUT_DIR):
        if fn not in used:
            os.remove(os.path.join(OUT_DIR, fn))
            removed += 1

    payload = json.dumps(bundle, ensure_ascii=False, separators=(',', ':'))
    head = (
        '/* 용접기능장 필기 31회차 전체 1,853문항 심화 해설·도해 — tools/build_explanations.py 생성\n'
        '   원본: ai-collab-hub/welding/explanations/all-1853-v1.json (커밋 e907807) + welding/diagrams/*.svg\n'
        '   id → { correct_why, wrong_why{보기번호:이유}, tip, note?, visual{file,alt}? } */\n'
    )
    with open(OUT_JS, 'w', encoding='utf-8') as f:
        f.write(head)
        f.write('window.CBT_EXPLAIN=')
        f.write(payload)
        f.write(';\n')

    svg_bytes = sum(os.path.getsize(os.path.join(OUT_DIR, n)) for n in used)
    src_size = os.path.getsize(SRC_JSON)
    js_size = os.path.getsize(OUT_JS)
    png_bytes = 0
    png_n = 0
    for name, rel in used.items():
        p = os.path.join(HUB, rel[:-4] + '.png')
        if os.path.exists(p):
            png_n += 1
            png_bytes += os.path.getsize(p)
    print(f'문항: {len(bundle)} / {len(questions)} (ID·정답·wrong_why 3개 모두 일치)')
    print(f'도해: 고유 {len(used)}장 · SVG {svg_bytes / 1e6:.2f}MB ({len(used)}개 파일) · 복사 {copied} · 정리 {removed}')
    print(f'      (같은 도해의 PNG 변환본 {png_n}장은 {png_bytes / 1e6:.2f}MB → 벡터 SVG 를 그대로 씀)')
    print(f'원본 JSON {src_size / 1e6:.2f}MB → explanations.js {js_size / 1e6:.2f}MB (필드 축약)')
    print(f'추가 용량 합계: {(js_size + total_bytes) / 1e6:.2f}MB')
    print('sha256 explanations.js', hashlib.sha256(open(OUT_JS, 'rb').read()).hexdigest()[:16])


if __name__ == '__main__':
    main()
