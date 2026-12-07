#!/usr/bin/env python3
"""tools/exp/*.json 의 해설을 questions.json exp에 병합한다."""
import glob, json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
Q = os.path.join(BASE, '..', 'questions.json')


def main():
    d = json.load(open(Q, encoding='utf-8'))
    by_id = {q['id']: q for q in d['questions']}
    total = 0
    for p in sorted(glob.glob(os.path.join(BASE, 'exp', '*.json'))):
        data = json.load(open(p, encoding='utf-8'))
        miss = [k for k in data if k not in by_id]
        for k, v in data.items():
            if k in by_id:
                by_id[k]['exp'] = v.strip()
                total += 1
        print(f"{os.path.basename(p)}: {len(data)}건" + (f" · 없는 ID {miss}" if miss else ""))
    json.dump(d, open(Q, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    noexp = [q['id'] for q in d['questions'] if not q.get('exp')]
    print(f"병합 {total}건 · 해설 있는 문항 {len(d['questions']) - len(noexp)}/{len(d['questions'])}")
    from collections import Counter
    c = Counter(q['round'] for q in d['questions'] if not q.get('exp'))
    print('아직 없는 회차:', dict(sorted(c.items())))


if __name__ == '__main__':
    main()
