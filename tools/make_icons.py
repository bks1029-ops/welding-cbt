#!/usr/bin/env python3
"""용접기능장 CBT 아이콘 생성.

한 가지 그림(답안지 + 정답 체크 + 스패너 불꽃 점)을 만들어 웹 파비콘·PWA 아이콘과
안드로이드 런처 아이콘(mipmap 밀도별 · adaptive 전경/단색)을 모두 만든다.

산출물 (projects/welding-cbt/)
- favicon.svg, icon-180.png, icon-192.png, icon-512.png, icon-maskable-512.png
산출물 (projects/welding-cbt/android-app/app/src/main/res/)
- mipmap-{m,h,xh,xxh,xxxh}dpi/ic_launcher.png (48·72·96·144·192)
- mipmap-{...}/ic_launcher_round.png
- mipmap-{...}/ic_launcher_foreground.png (108dp 전경, 투명)
- mipmap-{...}/ic_launcher_monochrome.png (테마 아이콘용 실루엣)
- mipmap-anydpi-v26/ic_launcher.xml · ic_launcher_round.xml

실행: python3 projects/welding-cbt/tools/make_icons.py
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)                       # projects/welding-cbt/
RES = os.path.join(PROJ, 'android-app', 'app', 'src', 'main', 'res')

SS = 4                                             # 슈퍼샘플링
NAVY_TOP = (26, 52, 80)
NAVY_BOT = (10, 22, 36)
PAPER = (246, 249, 253)
LINE = (198, 210, 225)
STEEL = (47, 111, 159)
GREEN = (11, 122, 82)
SPARK = (245, 166, 35)

DENSITIES = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}


def gradient(size):
    img = Image.new('RGB', (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        c = tuple(round(NAVY_TOP[i] * (1 - t) + NAVY_BOT[i] * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=c)
    return img


def art(size, bg=True, mask='none'):
    """size×size 아이콘. mask: 'none' | 'squircle' | 'circle'.

    bg=False 이면 전경 레이어(투명 배경)만 그린다.
    """
    S = size * SS
    canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    if bg:
        g = gradient(S).convert('RGBA')
        m = Image.new('L', (S, S), 0)
        dm = ImageDraw.Draw(m)
        if mask == 'circle':
            dm.ellipse([0, 0, S - 1, S - 1], fill=255)
        elif mask == 'squircle':
            dm.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=255)
        else:
            dm.rectangle([0, 0, S, S], fill=255)
        canvas.paste(g, (0, 0), m)

    d = ImageDraw.Draw(canvas)

    # 답안지 — 살짝 기울여 시험지 느낌
    def u(v):                       # 512 기준 좌표 → 현재 크기
        return int(round(v * S / 512))

    pw, ph = u(252), u(300)
    px, py = u(130), u(104)
    paper = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    dp = ImageDraw.Draw(paper)
    # 그림자
    dp.rounded_rectangle([px + u(8), py + u(12), px + pw + u(8), py + ph + u(12)],
                         radius=u(30), fill=(0, 0, 0, 60))
    dp.rounded_rectangle([px, py, px + pw, py + ph], radius=u(30), fill=PAPER)
    # 머리글 띠
    dp.rounded_rectangle([px, py, px + pw, py + u(64)], radius=u(30), fill=STEEL)
    dp.rectangle([px, py + u(38), px + pw, py + u(64)], fill=STEEL)
    # 문제 줄 3개
    dy = py + u(96)
    for w in (u(168), u(140), u(168)):
        dp.rounded_rectangle([px + u(34), dy, px + u(34) + w, dy + u(16)],
                             radius=u(8), fill=LINE)
        dy += u(34)
    # 정답 표시 — 초록 원 + 흰 체크
    cx, cy, r = px + pw // 2, py + u(232), u(46)
    dp.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN)
    dp.line([(cx - u(21), cy + u(2)), (cx - u(6), cy + u(19)), (cx + u(23), cy - u(18))],
            fill=(255, 255, 255), width=u(13), joint='curve')

    paper = paper.rotate(-7, resample=Image.BICUBIC, center=(px + pw / 2, py + ph / 2))
    canvas.alpha_composite(paper)

    # 용접 불꽃 점 — 오른쪽 위 모서리
    sx, sy, sr = u(392), u(120), u(26)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=SPARK)
    d.ellipse([sx - u(9), sy - u(9), sx + u(9), sy + u(9)], fill=(255, 233, 178))

    return canvas.resize((size, size), Image.LANCZOS)


def silhouette(size):
    """adaptive 단색 아이콘 — 배경 없이 답안지+체크 실루엣만 흰색."""
    img = art(size, bg=False)
    px = img.load()
    out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    po = out.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = px[x, y]
            if a > 40:
                po[x, y] = (255, 255, 255, 255)
    return out


def foreground(size):
    """adaptive 전경(108dp) — 안전 영역(가운데 66/108) 안에 그림을 줄여 앉힌다."""
    S = size * SS
    inner = art(int(size * 0.62), bg=False)
    canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    fg = inner.resize((S, S), Image.LANCZOS)
    off = (S - fg.size[0]) // 2
    canvas.alpha_composite(fg, (off, off))
    return canvas.resize((size, size), Image.LANCZOS)


SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="용접기능장 CBT">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1a3450"/><stop offset="1" stop-color="#0a1624"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="112" fill="url(#g)"/>
  <g transform="rotate(-7 256 254)">
    <rect x="138" y="116" width="252" height="300" rx="30" fill="#f6f9fd"/>
    <path d="M138 146a30 30 0 0 1 30-30h192a30 30 0 0 1 30 30v34H138z" fill="#2f6f9f"/>
    <rect x="172" y="212" width="168" height="16" rx="8" fill="#c6d2e1"/>
    <rect x="172" y="246" width="140" height="16" rx="8" fill="#c6d2e1"/>
    <rect x="172" y="280" width="168" height="16" rx="8" fill="#c6d2e1"/>
    <circle cx="264" cy="358" r="46" fill="#0b7a52"/>
    <path d="M243 359l15 17 24-27" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <circle cx="392" cy="120" r="26" fill="#f5a623"/>
  <circle cx="392" cy="120" r="9" fill="#ffe9b2"/>
</svg>
'''

MANIFEST = '''{
  "name": "용접기능장 CBT 모의고사",
  "short_name": "용접기능장 CBT",
  "description": "공개 기출 21회차 1,253문항 — 60분 실전 타이머·OMR 답안지·오답 노트",
  "lang": "ko",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#eef1f6",
  "theme_color": "#0f2338",
  "icons": [
    {"src": "./icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "./icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "./icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
'''

ADAPTIVE = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />
    <monochrome android:drawable="@mipmap/ic_launcher_monochrome" />
</adaptive-icon>
'''


def main():
    with open(os.path.join(PROJ, 'favicon.svg'), 'w', encoding='utf-8') as f:
        f.write(SVG)
    with open(os.path.join(PROJ, 'manifest.webmanifest'), 'w', encoding='utf-8') as f:
        f.write(MANIFEST)

    art(180).save(os.path.join(PROJ, 'icon-180.png'))
    art(192).save(os.path.join(PROJ, 'icon-192.png'))
    art(512).save(os.path.join(PROJ, 'icon-512.png'))
    # maskable: 안전 영역 안에만 그림이 앉도록 배경을 꽉 채우고 테두리 여백을 둔다
    mask = Image.new('RGBA', (512, 512), (13, 28, 46, 255))
    inner = art(360)
    mask.alpha_composite(inner, (76, 76))
    mask.save(os.path.join(PROJ, 'icon-maskable-512.png'))

    for name, px in DENSITIES.items():
        d = os.path.join(RES, f'mipmap-{name}')
        os.makedirs(d, exist_ok=True)
        art(px, mask='squircle').save(os.path.join(d, 'ic_launcher.png'))
        art(px, mask='circle').save(os.path.join(d, 'ic_launcher_round.png'))
        foreground(px).save(os.path.join(d, 'ic_launcher_foreground.png'))
        silhouette(px).save(os.path.join(d, 'ic_launcher_monochrome.png'))

    anydpi = os.path.join(RES, 'mipmap-anydpi-v26')
    os.makedirs(anydpi, exist_ok=True)
    for n in ('ic_launcher.xml', 'ic_launcher_round.xml'):
        with open(os.path.join(anydpi, n), 'w', encoding='utf-8') as f:
            f.write(ADAPTIVE)

    print('icons written')


if __name__ == '__main__':
    main()
