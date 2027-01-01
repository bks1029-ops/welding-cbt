#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.0.6 기능 회귀 검증 — 그림으로 이해하기 전 30토픽 · 보기 선택 즉시 정오답 피드백(기본 ON).

검사 항목
 A. 데이터 — CBT_MATERIALS 29장(30토픽) · OX 96(공학33 재료27 설계15 검사9 경영12) · 학습실 30주제 연결 100%
 B. 홈 — 그림으로 이해하기 카드(전 30토픽 · 96문제) · 학습실 카드 1개
 C. 그림 정리 — 카드 29장 · 그림 29장 로드(2000/2778px) · 챕터 필터(전체/공학/재료/설계/검사/경영)
    · 칩 이동 · 확대(줌) · 뒤로가기
 D. 학습실 30주제 전부 — 상세 화면 [이 주제를 그림으로 보기] → 해당 도해 카드로 이동 → 뒤로
 E. 함정 OX — 96문제 · 챕터 필터(검사 9) · 즉시 정오답/해설 · 점수 · 오답만 다시 풀기 · 초기화 · 전체 96
 F. 시험 — 선택 즉시 토글 기본 ON · 오답 즉시: 빨간 테두리+오답이에요+정답 초록+해설 자동 펼침
    · 정답 즉시: 정답이에요 배지 · 토글 OFF 저장/유지 · 수동 [정답·해설 보기] · OMR/제출/채점
 G. 오답 노트 — 기본 ON(저장값 없음 상태) · 오답 즉시 피드백 화면
 H. 콘솔 오류 0 · 390/360px 가로 넘침 0
 I. download.html — v1.0.8 APK 링크 200

실행: python3 tools/verify-v106.py [--live]
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8800
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.normpath(os.path.join(ROOT, "..", "..", "downloads", "welding-cbt-v106"))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'
fails, oks = [], []
ANSWER_KEY = 'XOXXXOXXXXOXXXOXOXXXXOXO'   # 기존 용접재료 OX 24 (v1.0.5 원문)


def check(name, cond, detail=''):
    if cond:
        oks.append(name)
        print(f'  ok   {name}' + (f' — {detail}' if detail else ''))
    else:
        fails.append(name + (f' — {detail}' if detail else ''))
        print(f'  FAIL {name}' + (f' — {detail}' if detail else ''))


def shot(page, name):
    os.makedirs(SHOTS, exist_ok=True)
    try:
        page.screenshot(path=os.path.join(SHOTS, name))
        print(f'  shot {name}')
    except Exception as e:  # noqa: BLE001
        print(f'  note 스크린샷 생략({name}) — {str(e).splitlines()[0][:60]}')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def overflow(page):
    return page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')


def main():
    print(f'대상: {BASE}')
    httpd = None if IS_LIVE else serve()
    errs = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        page = ctx.new_page()
        page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='networkidle')
        page.wait_for_timeout(350)

        # ── A. 데이터 ───────────────────────────────────────────
        mt = page.evaluate('() => window.CBT_MATERIALS')
        check('그림 자료 로드 — 카드 29장', isinstance(mt, dict) and len(mt.get('topics', [])) == 29,
              str(len(mt.get('topics', [])) if mt else None))
        tids = page.evaluate('''() => { const s = new Set();
            (window.CBT_MATERIALS.topics || []).forEach(t => (t.topicIds || []).forEach(id => s.add(id)));
            return [...s]; }''')
        study_ids = page.evaluate('() => window.CBT_STUDY.topics.map(t => t.id)')
        check('도해가 학습실 30개 주제 전부를 덮음(누락 0)',
              len(tids) == 30 and set(tids) == set(study_ids), f'{len(tids)}/{len(study_ids)}')
        check('모든 학습실 주제 → 그림 카드 매핑',
              page.evaluate('() => window.CBT_STUDY.topics.every(t => MAT_OF_TOPIC[t.id] != null)'))
        ch = mt.get('chapters', [])
        check('챕터 6개(전체/공학/재료/설계/검사/경영)',
              [c[0] for c in ch] == ['all', '공학', '재료', '설계', '검사', '경영'], str([c[1] for c in ch]))
        cards_by_g = page.evaluate('''() => { const o = {}; for (const g of ["공학","재료","설계","검사","경영"])
            o[g] = matCards(g).length; o.all = matCards("all").length; return o; }''')
        check('챕터별 카드 수 — 11·6·5·3·4 = 29',
              cards_by_g == {'공학': 11, '재료': 6, '설계': 5, '검사': 3, '경영': 4, 'all': 29}, str(cards_by_g))
        topics_by_g = page.evaluate('''() => { const o = {}; for (const g of ["공학","재료","설계","검사","경영"])
            o[g] = matTopicCount(g); o.all = matTopicCount("all"); return o; }''')
        check('챕터별 주제 수 — 11·7·5·3·4 = 30',
              topics_by_g == {'공학': 11, '재료': 7, '설계': 5, '검사': 3, '경영': 4, 'all': 30}, str(topics_by_g))
        quiz = mt.get('quiz', [])
        check('함정 OX 96문제', len(quiz) == 96, str(len(quiz)))
        qbyg = page.evaluate('''() => { const o = {}; for (const g of ["공학","재료","설계","검사","경영"])
            o[g] = matQuiz(g).length; o.all = matQuiz("all").length; return o; }''')
        check('챕터별 OX — 공학33 재료27 설계15 검사9 경영12',
              qbyg == {'공학': 33, '재료': 27, '설계': 15, '검사': 9, '경영': 12, 'all': 96}, str(qbyg))
        check('기존 용접재료 OX 24 정답키 보존', ''.join(q['a'] for q in quiz[:24]) == ANSWER_KEY,
              ''.join(q['a'] for q in quiz[:24]))
        check('OX 문제·정답·해설 빠짐없음(96)',
              all(q.get('q') and q.get('w') and q.get('a') in ('O', 'X') and q['n'] == i + 1
                  for i, q in enumerate(quiz)))
        check('카드마다 그림 경로·제목·핵심 정리·챕터',
              all(t.get('img', '').startswith('assets/materials/') and t.get('title') and t.get('lines') and t.get('g')
                  for t in mt['topics']))
        check('열처리 4형제 표 보존', bool(mt['topics'][13].get('table')) and len(mt['topics'][13]['table']['rows']) == 4)
        check('신규 24장 도해 파일명 연결',
              sorted(t['img'].split('/')[-1] for t in mt['topics'][:12] + mt['topics'][17:])
              == sorted(['eng-rate.png', 'eng-arc.png', 'eng-pol.png', 'eng-ac.png', 'eng-tig.png', 'eng-mig.png',
                         'eng-spec.png', 'eng-def.png', 'eng-cov.png', 'eng-gas.png', 'eng-safety.png', 'mat-ce.png',
                         'des-joint.png', 'des-dist.png', 'des-res.png', 'des-sym.png', 'des-jig.png',
                         'ins-ndt.png', 'ins-dt.png', 'ins-auto.png', 'mgt-chart.png', 'mgt-qc.png', 'mgt-work.png',
                         'mgt-proc.png']))

        # ── B. 홈 ───────────────────────────────────────────────
        card = page.locator('.mat-entry')
        check('홈 그림으로 이해하기 카드 1개', card.count() == 1)
        ct = card.inner_text().replace('\n', ' ')
        check('홈 카드 — 전 30토픽 · 그림 29장 · OX 96문제',
              '전 30토픽' in ct and '그림 29장' in ct and '96문제' in ct, ct[:90])
        check('홈 학습실 카드 그대로 1개', page.locator('.study-card').count() == 1)

        # ── C. 그림 정리 ────────────────────────────────────────
        card.click()
        page.wait_for_timeout(500)
        check('그림 화면 진입 · 전체 필터', page.evaluate('() => view') == 'materials' and page.evaluate('() => matFilter') == 'all')
        check('그림 카드 29장', page.locator('.mat-card').count() == 29, str(page.locator('.mat-card').count()))
        imgs = page.evaluate('''() => [...document.querySelectorAll('.mat-fig img')].map(i =>
            ({src: i.getAttribute('src').split('/').pop(), w: i.naturalWidth, ok: i.complete}))''')
        check('그림 29장 모두 로드 · broken 0', len(imgs) == 29 and all(i['ok'] and i['w'] >= 1990 for i in imgs),
              f"{len(imgs)}장 · 폭 {sorted(set(i['w'] for i in imgs))}")
        check('신규 도해 24장 2000px · 기존 5장 2778px',
              sum(1 for i in imgs if i['w'] == 2000) == 24 and sum(1 for i in imgs if i['w'] == 2778) == 5,
              str({w: sum(1 for i in imgs if i['w'] == w) for w in set(i['w'] for i in imgs)}))
        check('그림 이동 칩 29개', page.locator('.mat-chips button').count() == 29)
        check('챕터 필터 칩 6개', page.locator('.matfilter button').count() == 6)
        check('학습실 주제로 이어 보기 버튼(카드마다)', page.locator('.mat-card .mat-more').count() == 29)

        # 챕터 필터
        for g, n in (('공학', 11), ('재료', 6), ('설계', 5), ('검사', 3), ('경영', 4), ('all', 29)):
            page.locator(f'[data-act="mat-filter"][data-g="{g}"]').click()
            page.wait_for_timeout(180)
            cnt = page.locator('.mat-card').count()
            chips = page.locator('.mat-chips button').count()
            gl_ok = page.evaluate('''g => [...document.querySelectorAll('.mat-card')].every(c =>
                g === "all" || c.getAttribute('data-g') === g)''', g)
            check(f'필터 {g} — 카드 {n}장 · 칩 {n} · 챕터 일치', cnt == n and chips == n and gl_ok, f'{cnt}장')
        check('필터 전체 칩 강조', 'on' in (page.locator('[data-act="mat-filter"][data-g="all"]').get_attribute('class') or ''))
        page.locator('[data-act="mat-filter"][data-g="공학"]').click()
        page.wait_for_timeout(250)
        check('필터 공학 칩 강조', 'on' in (page.locator('[data-act="mat-filter"][data-g="공학"]').get_attribute('class') or '')
              and 'on' not in (page.locator('[data-act="mat-filter"][data-g="all"]').get_attribute('class') or ''))
        page.evaluate('() => window.scrollTo(0, 0)')
        page.wait_for_timeout(120)
        shot(page, '01-materials-engineering.png')
        titles = page.locator('.mat-title').all_inner_texts()
        check('공학 첫 카드 — 허용사용률', titles[0] == '허용사용률 — 열이 쌓이는 시간의 비율', titles[0])

        # 칩 → 해당 카드로 스크롤 (공학 3번째 pol = 전체 3번째)
        page.locator('.mat-chips button').nth(2).click()
        page.wait_for_timeout(450)
        top3 = page.evaluate('() => document.getElementById("mat-2").getBoundingClientRect().top')
        check('칩 누르면 해당 카드로 이동', -5 <= top3 <= 120, f'top={top3:.0f}')
        check('pol 카드 내용 — 정극성·역극성', 'DCRP' in page.locator('#mat-2').inner_text())

        # 확대(줌)
        page.locator('#mat-2 .mat-fig').click()
        page.wait_for_timeout(250)
        check('그림 확대 열림', page.locator('.zoomveil').count() == 1)
        zw = page.evaluate('() => { const i = document.querySelector(".zoom-stage img"); return i ? i.naturalWidth : 0; }')
        check('확대 그림 로드(2000px)', zw == 2000, str(zw))
        check('확대에서 뒤로가기 → 닫힘', page.evaluate('() => cbtBack()') is True
              and page.locator('.zoomveil').count() == 0 and page.evaluate('() => view') == 'materials')
        page.locator('#mat-2 .mat-fig').click()
        page.wait_for_timeout(200)
        page.locator('.zoom-close').click()
        page.wait_for_timeout(150)
        check('확대 ✕ 닫기', page.locator('.zoomveil').count() == 0)

        # 390/360 가로 넘침 (그림 정리 · 공학)
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.wait_for_timeout(120)
            ov = overflow(page)
            check(f'{w}px 그림 정리 가로 넘침 0', ov <= 0, f'{ov}px')
        page.set_viewport_size({'width': 390, 'height': 844})

        # 뒤로 → 홈
        page.locator('[data-act="mat-back"]').click()
        page.wait_for_timeout(200)
        check('그림에서 뒤로 → 홈', page.evaluate('() => view') == 'home')

        # 학습실 목록 배너 문구
        page.locator('.study-card').click()
        page.wait_for_timeout(250)
        check('학습실 목록 배너 — 전 30토픽 · 96문제',
              page.locator('.mat-banner').count() == 1
              and '전 30토픽' in page.locator('.mat-banner').inner_text()
              and '96문제' in page.locator('.mat-banner').inner_text())

        # ── D. 학습실 30주제 전부 → 그림 카드 바로가기 ───────────
        topics30 = page.evaluate('() => window.CBT_STUDY.topics.map(t => ({id: t.id, t: t.t, gl: t.gl}))')
        page.wait_for_timeout(150)
        bad_btn, bad_nav, shot_done = [], [], False
        for idx, t in enumerate(topics30):
            page.locator('.srow').nth(idx).click()
            page.wait_for_timeout(110)
            btn = page.locator('.sd-matbtn')
            mi = page.evaluate('id => MAT_OF_TOPIC[id]', t['id'])
            expect_title = page.evaluate('i => MT.topics[i].title', mi)
            if not (btn.count() == 1 and expect_title in btn.inner_text()):
                bad_btn.append(t['id'])
            if t['id'] == 'tig' and not shot_done:
                shot(page, '02-study-topic-button.png')
                shot_done = True
            btn.click()
            page.wait_for_timeout(260)
            ok = (page.evaluate('() => view') == 'materials'
                  and page.locator(f'#mat-{mi}').count() == 1
                  and page.evaluate('i => matFilter === MT.topics[i].g', mi))
            if ok:
                pos = page.evaluate('''i => { const r = document.getElementById("mat-" + i).getBoundingClientRect();
                    return { top: r.top, bottom: r.bottom, vh: window.innerHeight }; }''', mi)
                ok = pos['top'] >= -5 and pos['top'] < pos['vh'] - 80
            if not ok:
                bad_nav.append(t['id'])
            page.evaluate('() => cbtBack()')
            page.wait_for_timeout(150)
            if page.evaluate('() => view') != 'studyDetail':
                bad_nav.append(t['id'] + ':back')
            page.locator('.back').click()
            page.wait_for_timeout(100)
        check('학습실 30주제 상세 전부 — [이 주제를 그림으로 보기] 버튼 1개', not bad_btn, str(bad_btn[:5]))
        check('30주제 전부 — 버튼 → 해당 도해 카드로 바로 이동 → 뒤로', not bad_nav, str(bad_nav[:5]))
        check('학습실 목록 복귀', page.evaluate('() => view') == 'study')
        page.locator('.back').click()
        page.wait_for_timeout(150)

        # ── E. 함정 OX 96 ───────────────────────────────────────
        page.locator('.mat-entry').click()
        page.wait_for_timeout(350)
        page.locator('[data-act="mat-tab"][data-tab="quiz"]').click()
        page.wait_for_timeout(250)
        check('OX 전체 96문제', page.locator('.oxq').count() == 96, str(page.locator('.oxq').count()))
        check('점수 초기 — 맞힘 0 / 96', '맞힘 0 / 96' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '))
        check('처음엔 다시풀기·초기화 비활성',
              page.locator('[data-act="ox-retry"]').is_disabled() and page.locator('[data-act="ox-reset"]').is_disabled())
        check('OX 카드에 챕터·주제 태그', page.locator('.oxq[data-ox="25"] .ox-tag').inner_text() == '용접공학 · 허용사용률',
              page.locator('.oxq[data-ox="25"] .ox-tag').inner_text())

        page.locator('[data-act="mat-filter"][data-g="검사"]').click()
        page.wait_for_timeout(200)
        check('OX 검사 필터 — 9문제', page.locator('.oxq').count() == 9
              and '맞힘 0 / 9' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '))
        check('검사 OX 첫 문제 Q76', page.locator('.oxq').first.get_attribute('data-ox') == '76')
        # 76번 정답 X → 일부러 O
        page.locator('.oxq[data-ox="76"] [data-v="O"]').click()
        page.wait_for_timeout(200)
        fb = page.locator('.oxq[data-ox="76"] .ox-fb').inner_text()
        check('OX 오답 즉시 표시 + 정답·해설', '아쉬워요' in fb and '정답 X' in fb and 'PT' in fb, fb[:60])
        check('OX 76 카드 오답 스타일 · 버튼 강조',
              'wrong' in (page.locator('.oxq[data-ox="76"]').get_attribute('class') or '')
              and 'wrongpick' in (page.locator('.oxq[data-ox="76"] [data-v="O"]').get_attribute('class') or '')
              and 'trueans' in (page.locator('.oxq[data-ox="76"] [data-v="X"]').get_attribute('class') or ''))
        check('OX 점수 0/9 · 풀이 1', '맞힘 0 / 9' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and '풀이 1 / 9' in page.locator('#oxHead .oxsub').inner_text())
        shot(page, '04-ox-quiz-wrong.png')

        # 나머지 8문제 정답으로
        for qn in page.evaluate('() => matQuiz("검사").map(q => q.n)'):
            if qn == 76:
                continue
            a = page.evaluate('n => MT.quiz.find(q => q.n === n).a', qn)
            page.locator(f'.oxq[data-ox="{qn}"] [data-v="{a}"]').click()
        page.wait_for_timeout(250)
        check('8문제 정답 후 점수 8/9 · 오답 1개 안내',
              '맞힘 8 / 9' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and '오답만 다시 풀기 (1)' in page.locator('[data-act="ox-retry"]').inner_text())
        page.locator('[data-act="ox-retry"]').click()
        page.wait_for_timeout(250)
        check('오답만 다시 풀기 — 76번만 초기화',
              page.locator('.oxq[data-ox="76"] .ox-fb').count() == 0
              and page.locator('.oxq[data-ox="76"] [data-v="O"]').is_enabled()
              and page.locator('.oxq[data-ox="77"] .ox-fb').count() == 1
              and '맞힘 8 / 9' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '))
        page.locator('.oxq[data-ox="76"] [data-v="X"]').click()
        page.wait_for_timeout(200)
        check('76번 다시 맞힘 → 9/9', '맞힘 9 / 9' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and '모두 맞혔습니다' in page.locator('#oxHead .oxsub').inner_text())
        check('챕터 초기화 버튼 라벨', page.locator('[data-act="ox-reset"]').inner_text() == '이 챕터 초기화',
              page.locator('[data-act="ox-reset"]').inner_text())
        page.locator('[data-act="ox-reset"]').click()
        page.wait_for_timeout(250)
        check('이 챕터 초기화 — 검사 9문제 0/9', '맞힘 0 / 9' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and page.locator('.ox-fb').count() == 0 and page.locator('.oxq').count() == 9)
        page.locator('[data-act="mat-filter"][data-g="all"]').click()
        page.wait_for_timeout(250)
        check('전체 필터 — 96문제 · 초기화 라벨', page.locator('.oxq').count() == 96
              and page.locator('[data-act="ox-reset"]').inner_text() == '전체 초기화')

        # 전체에서 앞 10문제: 1번만 오답, 2~6·25~28 정답
        total = 0
        page.locator('.oxq[data-ox="1"] [data-v="O"]').click()   # 정답 X → 오답
        for qn in list(range(2, 7)) + list(range(25, 29)):
            a = page.evaluate('n => MT.quiz.find(q => q.n === n).a', qn)
            page.locator(f'.oxq[data-ox="{qn}"] [data-v="{a}"]').click()
            total += 1
        page.wait_for_timeout(250)
        check('전체 96 안에서 점수 누적', f'맞힘 {total} / 96' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '),
              page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '))
        page.locator('[data-act="ox-reset"]').click()
        page.wait_for_timeout(250)
        check('전체 초기화 — 0/96 · 96문제 유지', '맞힘 0 / 96' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and page.locator('.ox-fb').count() == 0 and page.locator('.oxq').count() == 96)
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.wait_for_timeout(120)
            ov = overflow(page)
            check(f'{w}px OX 퀴즈 가로 넘침 0', ov <= 0, f'{ov}px')
        page.set_viewport_size({'width': 390, 'height': 844})
        page.locator('[data-act="mat-back"]').click()
        page.wait_for_timeout(200)
        check('그림 화면 뒤로 → 홈', page.evaluate('() => view') == 'home')

        # ── F. 시험 — 즉시 정오답 피드백 기본 ON ─────────────────
        page.goto(BASE, wait_until='networkidle')
        page.wait_for_timeout(300)
        check('저장된 토글 값 없음(기본 상태)', page.evaluate('() => localStorage.getItem("cbt_exam_auto")') is None)
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').first.click()
        page.wait_for_timeout(350)
        check('78회 시험 진입', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.qs.length') == 60)
        check('선택 즉시 토글 기본 ON', page.locator('.autotog').get_attribute('aria-pressed') == 'true'
              and 'on' in (page.locator('.autotog').get_attribute('class') or ''))
        check('시작 시엔 해설 접힘·정답 강조 없음', not page.locator('#solBody').is_visible()
              and page.locator('#opts .ans, #opts .wrongpick').count() == 0)
        check('버튼은 보기 아래에', page.evaluate('''() => {
            const o = document.getElementById("opts"), s = document.getElementById("solArea");
            return !!(o && s && (o.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING));
        }'''))

        # 78-01 정답 ③ → 일부러 ② 선택
        page.locator('[data-act="pick"]').nth(1).click()
        page.wait_for_timeout(300)
        check('오답 선택 즉시 해설 자동 펼침', page.locator('#solBody').is_visible()
              and '정답·해설 숨기기' in page.locator('.solbtn .lbl').inner_text())
        check('선택한 보기 빨간 테두리(wrongpick) + sel',
              'wrongpick' in (page.locator('[data-act="pick"]').nth(1).get_attribute('class') or '')
              and 'sel' in (page.locator('[data-act="pick"]').nth(1).get_attribute('class') or ''))
        wm = page.locator('[data-act="pick"]').nth(1).locator('.ngmark')
        check('"오답이에요" 배지 표시', wm.count() == 1 and wm.inner_text() == '오답이에요' and wm.is_visible())
        am = page.locator('[data-act="pick"]').nth(2).locator('.ansmark')
        check('실제 정답 초록 강조 + "정답" 배지',
              'ans' in (page.locator('[data-act="pick"]').nth(2).get_attribute('class') or '')
              and am.count() == 1 and am.inner_text() == '정답' and am.is_visible()
              and page.locator('#opts .opt.ans').count() == 1)
        check('오답 안내 배너 — 정답 번호', '오답이에요' in page.locator('.solres').inner_text()
              and '③' in page.locator('.solres').inner_text(), page.locator('.solres').inner_text())
        exp_real = page.evaluate('() => CBT_DATA.questions.find(q => q.id === "78-01").exp')
        # v1.0.8: 기출 원본 해설은 심화 해설 카드 아래 접힌 details 안에 있다 → 펼쳐서 확인
        page.evaluate('() => { const d = [...document.querySelectorAll("#solBody details")].find(x => x.querySelector(".sol-exp")); if (d) d.open = true; }')
        page.wait_for_timeout(120)
        check('해설 전문 표시', page.locator('.sol-exp').inner_text() == exp_real,
              f"{len(page.locator('.sol-exp').inner_text())}자")
        check('내 선택 표시(오답) · AI 질문 버튼', '내 선택 ② · 오답' in page.locator('.sol-ans .my').inner_text()
              and page.locator('#solBody .aibtn').count() == 1)
        page.wait_for_timeout(1100)
        check('답안 저장(②=2) · 타이머 동작', page.evaluate('() => exam.ans[0]') == 2
              and page.evaluate('() => exam.left < exam.minutes * 60')
              and page.locator('#clock').inner_text() != '60:00')
        page.evaluate('() => window.scrollTo(0, Math.max(0, document.getElementById("opts").offsetTop - 180))')
        page.wait_for_timeout(250)
        shot(page, '05-exam-wrong-feedback.png')

        # 다음 문제 78-02 정답 ① → 맞게 선택
        page.locator('[data-act="next"]').click()
        page.wait_for_timeout(300)
        check('다음 문제는 다시 접힘 · 강조 없음', page.evaluate('() => exam.i') == 1
              and not page.locator('#solBody').is_visible()
              and page.locator('#opts .ans, #opts .wrongpick').count() == 0
              and page.locator('.autotog').get_attribute('aria-pressed') == 'true')
        a2 = page.evaluate('() => exam.qs[exam.i].ans')
        page.locator('[data-act="pick"]').nth(a2 - 1).click()
        page.wait_for_timeout(300)
        oc = page.locator('[data-act="pick"]').nth(a2 - 1)
        check('정답 선택 즉시 해설 펼침', page.locator('#solBody').is_visible())
        check('"정답이에요" 초록 배지', oc.locator('.ansmark').count() == 1
              and oc.locator('.ansmark').inner_text() == '정답이에요' and oc.locator('.ansmark').is_visible()
              and 'ans' in (oc.get_attribute('class') or '') and page.locator('#opts .wrongpick').count() == 0)
        check('정답 안내 배너', '정답이에요' in page.locator('.solres').inner_text())

        # 토글 OFF → 저장
        page.locator('.autotog').click()
        page.wait_for_timeout(200)
        check('토글 OFF · localStorage 저장(false)', page.locator('.autotog').get_attribute('aria-pressed') == 'false'
              and page.evaluate('() => localStorage.getItem("cbt_exam_auto")') == 'false')
        page.locator('[data-act="next"]').click()
        page.wait_for_timeout(250)
        a3 = page.evaluate('() => exam.qs[exam.i].ans')
        wrong_idx = 0 if a3 != 1 else 1
        page.locator('[data-act="pick"]').nth(wrong_idx).click()
        page.wait_for_timeout(200)
        check('OFF일 땐 선택해도 해설·정답 강조 없음', not page.locator('#solBody').is_visible()
              and page.locator('#opts .ans, #opts .wrongpick, #opts .ansmark, #opts .ngmark').count() == 0
              and page.locator('#opts .opt.sel').count() == 1)
        page.locator('.solbtn').click()
        page.wait_for_timeout(200)
        check('수동 [정답·해설 보기] → 오답 강조·배지 그대로', page.locator('#solBody').is_visible()
              and page.locator('#opts .wrongpick .ngmark').count() == 1
              and page.locator('#opts .opt.ans .ansmark').count() == 1
              and '오답이에요' in page.locator('.solres').inner_text())
        page.locator('.solbtn').click()
        page.wait_for_timeout(150)
        check('다시 탭하면 접힘 · 강조 사라짐', not page.locator('#solBody').is_visible()
              and page.locator('#opts .ans, #opts .wrongpick').count() == 0)

        # 새로고침 후: 홈의 [이어서 풀기] 배너(자동 저장) → 이어서 풀기 → 토글 OFF 유지
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(450)
        check('새로고침 후 홈 이어서 풀기 배너 · 자동 진입 안 함',
              page.evaluate('() => view') == 'home' and page.locator('#resumeExam').count() == 1
              and page.locator('[data-act="resume-exam"]').count() == 1)
        page.locator('[data-act="resume-exam"]').click()
        page.wait_for_timeout(450)
        check('이어서 풀기 후 시험 복원 · 토글 OFF 유지', page.evaluate('() => view') == 'exam'
              and page.locator('.autotog').get_attribute('aria-pressed') == 'false')
        page.locator('.autotog').click()
        page.wait_for_timeout(150)
        check('토글 다시 ON · 저장(true)', page.locator('.autotog').get_attribute('aria-pressed') == 'true'
              and page.evaluate('() => localStorage.getItem("cbt_exam_auto")') == 'true')

        # OMR · 제출 · 채점 회귀
        page.locator('[data-act="omr"]').click()
        page.wait_for_timeout(200)
        check('OMR 답안지 60칸', page.locator('[data-act="omr-jump"]').count() == 60)
        page.locator('[data-act="omr-close"]').first.click()
        page.wait_for_timeout(200)
        expected = page.evaluate('''() => {
            let c = 0; exam.qs.forEach((q, i) => { if (exam.ans[i] === q.ans) c++; });
            return { c, n: exam.qs.length, ans: exam.ans.slice(0, 3) };
        }''')
        check('답안 그대로 저장', expected['n'] == 60 and expected['ans'][0] == 2, str(expected['ans']))
        page.locator('.bottombar [data-act="submit"]').click()
        page.wait_for_timeout(200)
        check('제출 확인 모달', page.locator('.modal').count() == 1)
        page.locator('[data-act="do-submit"]').click()
        page.wait_for_timeout(350)
        res = page.evaluate('() => ({ view, correct: result.correct, score: result.score, total: result.total })')
        check('제출 후 결과 화면', res['view'] == 'result' and page.locator('.scorecard').count() == 1)
        check('채점 정확', res['total'] == 60 and res['correct'] == expected['c']
              and abs(res['score'] - expected['c'] / 60 * 100) < 0.05, str(res))
        page.evaluate('() => cbtBack()')
        page.wait_for_timeout(200)
        check('결과에서 뒤로 → 홈', page.evaluate('() => view') == 'home')

        # ── G. 오답 노트 — 기본 ON · 오답 즉시 피드백 ───────────
        page.evaluate('''() => {
            localStorage.removeItem('cbt_exam_auto');
            localStorage.setItem('cbt_wrong_ids', JSON.stringify({'78-01': 1, '78-54': 1}));
        }''')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)
        wb = page.locator('[data-act="wrong"]')
        check('홈 오답 노트 활성(2문항)', wb.count() == 1 and not wb.is_disabled() and '2' in wb.inner_text())
        wb.click()
        page.wait_for_timeout(400)
        check('오답 노트 진입', page.evaluate('() => view') == 'exam'
              and page.locator('.exam-title b').inner_text() == '오답 노트'
              and page.evaluate('() => exam.qs.length') == 2)
        check('오답 노트도 토글 기본 ON', page.locator('.autotog').get_attribute('aria-pressed') == 'true')
        qid0 = page.evaluate('() => exam.qs[0].id')
        ans0 = page.evaluate('() => exam.qs[0].ans')
        pick_wrong = 0 if ans0 != 1 else 1
        page.locator('[data-act="pick"]').nth(pick_wrong).click()
        page.wait_for_timeout(300)
        check('오답 노트 — 선택 즉시 해설·오답 안내', page.locator('#solBody').is_visible()
              and '오답이에요' in page.locator('.solres').inner_text(), f'{qid0} · {page.locator(".solres").inner_text()}')
        check('오답 노트 — 빨간 테두리·오답이에요·정답 초록',
              page.locator('#opts .wrongpick .ngmark').count() == 1
              and page.locator('#opts .wrongpick .ngmark').inner_text() == '오답이에요'
              and page.locator('#opts .opt.ans .ansmark').count() == 1
              and page.locator('#opts .opt.ans .ansmark').inner_text() == '정답')
        page.evaluate('() => document.getElementById("solBody").scrollIntoView({block: "center"})')
        page.wait_for_timeout(250)
        shot(page, '03-wrongnote-feedback.png')
        page.evaluate('() => cbtBack()')
        page.wait_for_timeout(180)
        page.locator('[data-act="leave-yes"]').click()
        page.wait_for_timeout(200)
        check('오답 노트 나가기 → 홈', page.evaluate('() => view') == 'home')

        # ── H. 콘솔 · 가로 넘침 ────────────────────────────────
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.wait_for_timeout(120)
            ov = overflow(page)
            check(f'{w}px 홈 가로 넘침 0', ov <= 0, f'{ov}px')
        page.set_viewport_size({'width': 390, 'height': 844})
        check('콘솔 오류 0', not errs, str(errs[:2]))

        # ── I. download.html ────────────────────────────────────
        page.goto(BASE + 'download.html', wait_until='networkidle')
        href = page.locator('#apkBtn').get_attribute('href')
        check('APK 링크 v1.0.8', 'welding-cbt-v1.0.8.apk' in href, href)
        resp = page.request.get(BASE + 'downloads/welding-cbt-v1.0.8.apk')
        check('APK 200 · 8MB 이상', resp.ok and len(resp.body()) > 8 * 1024 * 1024,
              f'{resp.status} · {len(resp.body()) / 1048576:.2f}MB')
        check('다운로드 페이지 v1.0.8 표기', 'v1.0.8' in page.content() and 'v1.0.5' not in page.content())

        browser.close()
    if httpd:
        httpd.shutdown()

    print(f'\n통과 {len(oks)} · 실패 {len(fails)}')
    if fails:
        print('실패 목록:')
        for f in fails:
            print('  -', f)
        sys.exit(1)


if __name__ == '__main__':
    main()
