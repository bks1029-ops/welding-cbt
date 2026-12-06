#!/usr/bin/env python3
"""questions.json → data.js

Why two files: a mini-app's folder carries at most 80 pages' files and the page
cannot fetch a local JSON (its fetch only reaches the mini-app's own backend).
So the page loads one script that carries everything: the questions plus every
figure inlined as a data: URI. questions.json stays the editable source of
truth and keeps plain paths like "fig/r55_48_q.png".

The figure sources sit beside this folder (../welding-cbt/fig/), not inside it:
only index.html and data.js need to travel to the mini-app.

Run this after editing questions.json, then:

    mini-app update <mini-app> --file index.html --seen <marker>
"""
import base64, json, os, mimetypes

here = os.path.dirname(os.path.abspath(__file__))
FIGDIRS = [os.path.join(here, 'fig'), os.path.join(here, '..', 'welding-cbt', 'fig')]
data = json.load(open(os.path.join(here, 'questions.json'), encoding='utf-8'))

cache = {}
def inline(path):
    if not path:
        return path
    if path in cache:
        return cache[path]
    name = os.path.basename(path)
    for d in FIGDIRS:
        full = os.path.join(d, name)
        if os.path.exists(full):
            break
    else:
        raise SystemExit(f'missing figure: {path}')
    mime = mimetypes.guess_type(full)[0] or 'image/png'
    with open(full, 'rb') as f:
        uri = f'data:{mime};base64,' + base64.b64encode(f.read()).decode('ascii')
    cache[path] = uri
    return uri

for q in data['questions']:
    q['fig'] = inline(q['fig'])
    for c in q['choices']:
        c['img'] = inline(c['img'])

with open(os.path.join(here, 'data.js'), 'w', encoding='utf-8') as f:
    f.write('window.CBT_DATA=')
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')

kb = os.path.getsize(os.path.join(here, 'data.js')) // 1024
print(f"data.js: {len(data['questions'])} questions, {len(data['rounds'])} rounds, {len(cache)} figures inlined, {kb} KB")
