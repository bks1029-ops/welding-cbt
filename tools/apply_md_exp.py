#!/usr/bin/env python3
"""기출 md의 **해설**을 questions.json의 exp로 옮긴다 (2016~2025 복원 10회차 600문항)."""
import json, re, os

BASE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.join(BASE, '..', '..', '..', 'study', 'tig-master-welder')
FILES = {
    59: '2016_제59회_용접기능장_기출.md',
    61: '2017_제61회_용접기능장_기출.md',
    64: '2018_제64회_용접기능장_기출.md',
    66: '2019_제66회_용접기능장_기출.md',
    67: '2020_제67회_용접기능장_기출.md',
    69: '2021_제69회_용접기능장_기출.md',
    72: '2022_제72회_용접기능장_기출.md',
    74: '2023_제74회_용접기능장_기출.md',
    75: '2024_제75회_용접기능장_기출.md',
    78: '2025_제78회_용접기능장_기출.md',
}


def clean(s):
    s = s.replace('**', '')
    lines = []
    for ln in s.split('\n'):
        ln = ln.strip()
        if not ln or ln == '---':
            continue
        if ln.startswith('- '):
            ln = '· ' + ln[2:]
        lines.append(ln)
    out = ' '.join(lines)
    out = re.sub(r'[ \t]+', ' ', out)
    out = re.sub(r'\s+([,.)])', r'\1', out)
    return out.strip()


def parse(path):
    txt = open(path, encoding='utf-8').read()
    parts = re.split(r'\n### (\d{1,2})\. ', txt)
    out = {}
    for i in range(1, len(parts), 2):
        no = int(parts[i])
        block = parts[i + 1]
        m = re.search(r'\*\*해설\*\*\s*(.*?)(?=\n### |\Z)', block, re.S)
        if not m:
            continue
        exp = clean(m.group(1))
        if len(exp) >= 15:
            out[no] = exp
    return out


def main():
    qpath = os.path.join(BASE, '..', 'questions.json')
    d = json.load(open(qpath, encoding='utf-8'))
    filled, missing = 0, []
    for rnd, fn in FILES.items():
        exps = parse(os.path.join(STUDY, fn))
        qs = [q for q in d['questions'] if q['round'] == rnd]
        got = 0
        for q in qs:
            e = exps.get(q['no'])
            if e:
                q['exp'] = e
                got += 1
            else:
                missing.append(f"{rnd}-{q['no']:02d}")
        filled += got
        avg = sum(len(exps[k]) for k in exps) / max(1, len(exps))
        print(f"{rnd}회: {got}/{len(qs)}  (평균 {avg:.0f}자)")
    json.dump(d, open(qpath, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('총', filled, '건 채움 · 누락', len(missing), missing[:10])


if __name__ == '__main__':
    main()
