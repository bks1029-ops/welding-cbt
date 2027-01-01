#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.0.5 검증 — 그림으로 이해하기(용접재료 5주제·OX 24) · 문제 풀이 중 정답·해설 · 오타 수정.

검사 항목
 A. 데이터 — CBT_MATERIALS 5주제·24문제·정답키, 그림 5장 로드(2778px)
 B. 오타 — 968℃ 잔존 0 · 69-34/59-36 라벨 · study.js 열처리 공식
 C. 홈 — 그림으로 이해하기 카드
 D. 그림 정리 — 카드 5장 · 표 4행 · 칩 이동 · 확대(줌) · 뒤로가기
 E. 함정 OX — 24문제 · 즉시 정오답/해설 · 점수 · 오답만 다시 풀기 · 전체 초기화
 F. 학습실 연결 — 목록 배너 · 용접재료 6개 주제 '그림으로 보기' · 뒤로가기 경로
 G. 문제 풀이 중 정답·해설 — 보기 아래 버튼 · 정답 강조 · 해설 · AI 복사 ·
    다시 탭하면 접힘 · 다음/이전에서 접힘 · 선택 즉시 토글 · 답안·채점 무영향
 H. 기존 흐름 — OMR · 제출 · 채점 결과
 I. 콘솔 오류 0 · 390/360px 가로 넘침 0
 J. download.html — v1.0.5 APK 링크 200

실행: python3 tools/verify-v105.py [--live]
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8799
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'
OUT = os.path.join(ROOT, 'tools', 'out')
fails, oks = [], []
ANSWER_KEY = 'XOXXXOXXXXOXXXOXOXXXXOXO'


def check(name, cond, detail=''):
    if cond:
        oks.append(name)
        print(f'  ok   {name}' + (f' — {detail}' if detail else ''))
    else:
        fails.append(name + (f' — {detail}' if detail else ''))
        print(f'  FAIL {name}' + (f' — {detail}' if detail else ''))


def shot(page, name, full=False):
    try:
        page.screenshot(path=os.path.join(OUT, name), full_page=full)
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


def main():
    os.makedirs(OUT, exist_ok=True)
    print(f'대상: {BASE}')
    httpd = None if IS_LIVE else serve()
    errs = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR',
                                  permissions=['clipboard-read', 'clipboard-write'])
        page = ctx.new_page()
        page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='networkidle')
        page.wait_for_timeout(350)

        # ── A. 데이터 ───────────────────────────────────────────
        mt = page.evaluate('() => window.CBT_MATERIALS')
        check('그림 자료 로드 — 5주제', isinstance(mt, dict) and len(mt.get('topics', [])) == 5,
              str(len(mt.get('topics', [])) if mt else None))
        quiz = mt.get('quiz', [])
        check('OX 퀴즈 24문제', len(quiz) == 24, str(len(quiz)))
        check('OX 정답키 원문과 일치', ''.join(q['a'] for q in quiz) == ANSWER_KEY,
              ''.join(q['a'] for q in quiz))
        check('OX 문제·해설 빠짐없음',
              all(q.get('q') and q.get('w') and q.get('a') in ('O', 'X') for q in quiz))
        check('주제마다 그림 경로·제목·핵심정리',
              all(t.get('img', '').startswith('assets/materials/') and t.get('title') and t.get('lines')
                  for t in mt['topics']))
        check('1번 그림은 보정본(01-temperature-map.png)',
              '01-temperature-map.png' in mt['topics'][0]['img'], mt['topics'][0]['img'])
        check('열처리 4형제 표 4행', bool(mt['topics'][1].get('table')) and len(mt['topics'][1]['table']['rows']) == 4)

        # ── B. 오타 수정 ────────────────────────────────────────
        bad968 = page.evaluate('() => CBT_DATA.questions.filter(q => (q.exp || "").includes("968")).map(q => q.id)')
        check('해설에 968℃ 잔존 0', not bad968, str(bad968[:5]))
        study = page.evaluate('() => window.CBT_STUDY')
        heat = next(t for t in study['topics'] if t['id'] == 'heat')
        check('study.js 열처리 공식 910℃', 'A₃(910℃)' in heat['f'] and '968' not in json.dumps(study, ensure_ascii=False),
              heat['f'])
        e6934 = page.evaluate('() => CBT_DATA.questions.find(q => q.id === "69-34").exp')
        check('69-34 라벨·온도', 'A₃점(910℃)' in e6934 and 'A₁점' not in e6934 and '968' not in e6934
              and e6934.startswith('노멀라이징(불림)'), e6934[:42])
        e5936 = page.evaluate('() => CBT_DATA.questions.find(q => q.id === "59-36").exp')
        check('59-36 라벨 밀림', 'A₂(768℃)' in e5936 and 'A₃(910℃)' in e5936 and 'A₄(1,410℃)' in e5936
              and 'A₃(768℃)' not in e5936 and 'A₄(910℃)' not in e5936, e5936[:60])
        import re as _re
        _want = {'₀': '210', '₁': '723', '₂': '768', '₃': '910', '₄': '1,410'}
        _pat = _re.compile(r'A([₀₁₂₃₄])[ \t]*(?:는|은|변태점|점|선)?[ \t]*[\(（]?[ \t]*(?:약[ \t]*)?(\d[\d,]*)[ \t]*(?:℃|°C)')
        _exps = page.evaluate('() => CBT_DATA.questions.map(q => [q.id, q.exp || ""])')
        tp_bad = []
        for _qid, _e in _exps:
            for _m in _pat.finditer(_e):
                _lab, _t = _m.group(1), _m.group(2)
                if _t != _want[_lab] and not (_lab == '₃' and _t == '912'):
                    tp_bad.append(_qid + ':' + _m.group(0))
        check('변태점 라벨-온도 다른 오기 0', not tp_bad, str(tp_bad[:5]) + f' (검사 {sum(1 for _, e in _exps for _ in _pat.finditer(e))}곳)')
        for qid in ('78-40', '75-40', '74-40', '69-40', '66-50', '61-32'):
            e = page.evaluate('qid => CBT_DATA.questions.find(q => q.id === qid).exp', qid)
            check(f'{qid} 해설 A₃ 910℃', '910℃' in e and '968' not in e, '')

        # ── C. 홈 ───────────────────────────────────────────────
        card = page.locator('.mat-entry')
        check('홈 그림으로 이해하기 카드', card.count() == 1 and '그림으로 이해하기' in card.inner_text())
        check('홈 카드에 퀴즈 수 표기', '함정 OX 퀴즈 24문제' in card.inner_text(), card.inner_text().replace('\n', ' ')[:70])
        check('홈 학습실 카드는 그대로 1개', page.locator('.study-card').count() == 1)
        shot(page, 'v105-home.png')

        # ── D. 그림 정리 ────────────────────────────────────────
        card.click()
        page.wait_for_timeout(450)
        check('그림 화면 진입', page.evaluate('() => view') == 'materials')
        check('그림 카드 5장', page.locator('.mat-card').count() == 5)
        imgs = page.evaluate("""() => [...document.querySelectorAll('.mat-fig img')].map(i =>
            ({src: i.getAttribute('src'), w: i.naturalWidth, h: i.naturalHeight, ok: i.complete}))""")
        check('그림 5장 모두 로드(2778px)', len(imgs) == 5 and all(i['ok'] and i['w'] >= 2000 for i in imgs),
              str([(i['src'].split('/')[-1], i['w']) for i in imgs]))
        titles = page.locator('.mat-title').all_inner_texts()
        check('그림 제목 5개', titles == ['철의 변태점 — 모든 열처리의 지도', '열처리 4형제', '스테인리스 예민화',
                                          '알루미늄과 주철', '비철 이름표'], str(titles))
        body = page.locator('.mat-card').all_inner_texts()
        joined = '\n'.join(body)
        must = ['A₃ 910℃', '마르텐사이트 > 트루스타이트', '세Zn', '500~800℃', '304L', '321 Ti / 347 Nb',
                'Al-Cu-Mg-Mn', 'Y합금', '로킹', '버터링', '퍼멀로이', '18Ni']
        missing = [m for m in must if m not in joined]
        check('핵심 정리·비유·이름표 포함', not missing, str(missing))
        check('열처리 표 4행·5열', page.locator('.mat-table tbody tr').count() == 4
              and page.locator('.mat-table thead th').count() == 5)
        check('그림 이동 칩 5개', page.locator('.mat-chips button').count() == 5)
        shot(page, 'v105-materials.png')

        # 칩 → 해당 카드로 스크롤
        page.locator('.mat-chips button').nth(2).click()
        page.wait_for_timeout(500)
        top3 = page.evaluate('() => document.getElementById("mat-2").getBoundingClientRect().top')
        check('칩 누르면 해당 카드로 이동', -5 <= top3 <= 120, f'top={top3:.0f}')
        shot(page, 'v105-materials-card3.png')

        # 확대(줌)
        page.locator('.mat-card').nth(2).locator('.mat-fig').click()
        page.wait_for_timeout(250)
        check('그림 확대 열림', page.locator('.zoomveil').count() == 1)
        zw = page.evaluate('() => { const i = document.querySelector(".zoom-stage img"); return i ? i.naturalWidth : 0; }')
        check('확대 그림 로드', zw >= 2000, str(zw))
        shot(page, 'v105-zoom.png')
        check('확대에서 뒤로가기 → 닫힘', page.evaluate('() => cbtBack()') is True
              and page.locator('.zoomveil').count() == 0 and page.evaluate('() => view') == 'materials')
        page.locator('.mat-card').nth(0).locator('.mat-fig').click()
        page.wait_for_timeout(200)
        page.locator('.zoom-close').click()
        page.wait_for_timeout(150)
        check('확대 ✕ 닫기', page.locator('.zoomveil').count() == 0)

        # ── E. 함정 OX 24 ───────────────────────────────────────
        page.locator('[data-act="mat-tab"][data-tab="quiz"]').click()
        page.wait_for_timeout(300)
        check('OX 문제 24개 표시', page.locator('.oxq').count() == 24)
        check('점수 초기 표시', '맞힘 0 / 24' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '),
              page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '))
        check('처음엔 다시풀기·초기화 비활성',
              page.locator('[data-act="ox-retry"]').is_disabled() and page.locator('[data-act="ox-reset"]').is_disabled())

        # 1번은 일부러 오답(X 정답인데 O 선택)
        page.locator('.oxq[data-ox="1"] [data-v="O"]').click()
        page.wait_for_timeout(200)
        fb1 = page.locator('.oxq[data-ox="1"] .ox-fb').inner_text()
        check('오답 즉시 표시 + 정답·해설', '아쉬워요' in fb1 and '정답 X' in fb1 and '노랭' in fb1, fb1[:70])
        check('1번 카드 오답 스타일', 'wrong' in (page.locator('.oxq[data-ox="1"]').get_attribute('class') or ''))
        check('오답 버튼 · 정답 버튼 강조',
              'wrongpick' in (page.locator('.oxq[data-ox="1"] [data-v="O"]').get_attribute('class') or '')
              and 'trueans' in (page.locator('.oxq[data-ox="1"] [data-v="X"]').get_attribute('class') or ''))
        check('1번 답 고정(버튼 비활성)', page.locator('.oxq[data-ox="1"] [data-v="X"]').is_disabled())
        check('점수 0/24 · 풀이 1', '맞힘 0 / 24' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and '풀이 1 / 24' in page.locator('#oxHead .oxsub').inner_text())
        shot(page, 'v105-quiz-1wrong.png')

        # 나머지 23문제는 정답으로
        for i in range(2, 25):
            a = ANSWER_KEY[i - 1]
            page.locator(f'.oxq[data-ox="{i}"] [data-v="{a}"]').click()
        page.wait_for_timeout(250)
        htxt = page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
        check('23문제 정답 후 점수', '맞힘 23 / 24' in htxt, htxt)
        check('오답 1개 남음 안내', '틀린 1문제만' in page.locator('#oxHead .oxsub').inner_text(),
              page.locator('#oxHead .oxsub').inner_text()[:60])
        check('오답만 다시 풀기 활성', not page.locator('[data-act="ox-retry"]').is_disabled()
              and '오답만 다시 풀기 (1)' in page.locator('[data-act="ox-retry"]').inner_text())
        shot(page, 'v105-quiz-23of24.png')

        page.locator('[data-act="ox-retry"]').click()
        page.wait_for_timeout(250)
        check('오답만 다시 풀기 — 1번만 초기화',
              page.locator('.oxq[data-ox="1"] .ox-fb').count() == 0
              and page.locator('.oxq[data-ox="1"] [data-v="O"]').is_enabled()
              and page.locator('.oxq[data-ox="2"] .ox-fb').count() == 1)
        check('오답만 다시 풀기 후 점수', '맞힘 23 / 24' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' '))
        page.locator('.oxq[data-ox="1"] [data-v="X"]').click()
        page.wait_for_timeout(200)
        check('1번 다시 맞힘 → 24/24', '맞힘 24 / 24' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and '모두 맞혔습니다' in page.locator('#oxHead .oxsub').inner_text(),
              page.locator('#oxHead .oxsub').inner_text())

        page.locator('[data-act="ox-reset"]').click()
        page.wait_for_timeout(250)
        check('전체 초기화', '맞힘 0 / 24' in page.locator('#oxHead .oxscore').inner_text().replace('\n', ' ')
              and page.locator('.ox-fb').count() == 0 and page.locator('.oxq').count() == 24)

        # ── F. 학습실 연결 ──────────────────────────────────────
        page.evaluate('() => { view = "home"; render(); }')
        page.wait_for_timeout(150)
        page.locator('.study-card').click()
        page.wait_for_timeout(250)
        check('학습실 목록 배너', page.locator('.mat-banner').count() == 1
              and '그림으로 이해하기' in page.locator('.mat-banner').inner_text())
        page.locator('.sfilter button', has_text='용접재료').first.click()
        page.wait_for_timeout(200)
        linked = ['철의 변태점', '열처리 4형제', '스테인리스', '알루미늄', '주철', '비철']
        counts = {}
        for key in linked:
            page.locator('.srow', has_text=key).first.click()
            page.wait_for_timeout(150)
            counts[key] = page.locator('.sd-matbtn').count()
            if key == '열처리 4형제':
                check('주제 상세 3구역 유지', page.locator('.sd-k').count() == 3)
                shot(page, 'v105-study-topic-matbtn.png')
                page.locator('.sd-matbtn').click()
                page.wait_for_timeout(450)
                check('주제에서 그림으로 이동', page.evaluate('() => view') == 'materials')
                top1 = page.evaluate('() => document.getElementById("mat-1").getBoundingClientRect().top')
                check('해당 그림 카드로 스크롤', -5 <= top1 <= 200, f'top={top1:.0f}')
                check('그림에서 뒤로 → 주제 상세', page.evaluate('() => cbtBack()') is True
                      and page.evaluate('() => view') == 'studyDetail')
            page.locator('.back').click()
            page.wait_for_timeout(120)
        check('용접재료 6개 주제에 그림으로 보기 연결', all(v == 1 for v in counts.values()), str(counts))
        check('학습실 목록으로 복귀', page.evaluate('() => view') == 'study')
        page.locator('.back').click()
        page.wait_for_timeout(120)

        # ── G. 문제 풀이 중 정답·해설 ───────────────────────────
        page.goto(BASE, wait_until='networkidle')
        page.wait_for_timeout(300)
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').first.click()
        page.wait_for_timeout(350)
        check('78회 시험 진입', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.qs.length') == 60)
        check('처음엔 정답·해설 접힘', not page.locator('#solBody').is_visible()
              and '정답·해설 보기' in page.locator('.solbtn .lbl').inner_text())
        check('버튼은 보기 아래에', page.evaluate('''() => {
            const o = document.getElementById("opts"), s = document.getElementById("solArea");
            return !!(o && s && (o.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING));
        }'''))
        check('처음엔 정답 강조 없음', page.locator('#opts .opt.ans').count() == 0)

        # 보기 2번 선택(78-01 정답은 3번)
        page.locator('[data-act="pick"]').nth(1).click()
        page.wait_for_timeout(120)
        ans_before = page.evaluate('() => exam.ans.slice(0, 2)')
        page.locator('.solbtn').click()
        page.wait_for_timeout(200)
        check('탭하면 해설 펼침', page.locator('#solBody').is_visible()
              and '정답·해설 숨기기' in page.locator('.solbtn .lbl').inner_text())
        ans_line = page.locator('.sol-ans .v').inner_text()
        check('정답 번호·보기 강조', page.locator('.sol-ans .k').inner_text() == '정답'
              and ans_line.startswith('③') and 'X형' in ans_line, ans_line)
        check('정답 보기 초록 강조', page.locator('#opts .opt.ans').count() == 1
              and 'ans' in (page.locator('[data-act="pick"]').nth(2).get_attribute('class') or '')
              and page.locator('#opts .opt.ans .ansmark').count() == 1
              and page.locator('#opts .opt.ans .ansmark').is_visible())
        # v1.0.8: 기출 원본 해설은 심화 해설 카드 아래 접힌 details 안에 있다 → 펼쳐서 확인
        page.evaluate('() => { const d = [...document.querySelectorAll("#solBody details")].find(x => x.querySelector(".sol-exp")); if (d) d.open = true; }')
        page.wait_for_timeout(120)
        exp_txt = page.locator('.sol-exp').inner_text()
        exp_real = page.evaluate('() => CBT_DATA.questions.find(q => q.id === "78-01").exp')
        check('해설 전문 표시', len(exp_txt) > 80 and exp_txt == exp_real, f'{len(exp_txt)}자')
        check('내 선택 표시(오답)', '내 선택 ② · 오답' in page.locator('.sol-ans .my').inner_text(),
              page.locator('.sol-ans .my').inner_text())
        check('해설 카드 안에 AI 질문 버튼', page.locator('#solBody .aibtn').count() == 1)
        page.locator('#solBody .aibtn').click()
        page.wait_for_timeout(300)
        clip = page.evaluate('() => navigator.clipboard.readText()')
        check('AI 질문 복사 — 내 답·정답·해설', '용접기능장 CBT 질문' in clip and '내 답: ②' in clip
              and '정답: ③' in clip and '해설:' in clip, clip[:90].replace('\n', ' / '))
        check('해설 열어도 답안 불변', page.evaluate('() => exam.ans.slice(0, 2)') == ans_before == [2, None],
              str(ans_before))
        check('타이머 계속 동작', page.locator('#clock').inner_text() not in ('', '60:00'))
        shot(page, 'v105-exam-sol-open.png')
        page.evaluate('() => document.getElementById("solBody").scrollIntoView({block: "center"})')
        page.wait_for_timeout(250)
        shot(page, 'v105-exam-sol-open2.png')

        page.locator('.solbtn').click()
        page.wait_for_timeout(150)
        check('다시 탭하면 접힘', not page.locator('#solBody').is_visible()
              and '정답·해설 보기' in page.locator('.solbtn .lbl').inner_text())
        check('접으면 정답 강조도 사라짐', page.locator('#opts .opt.ans').count() == 0)

        page.locator('.solbtn').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="next"]').click()
        page.wait_for_timeout(250)
        check('다음 문제에서 다시 접힘', page.evaluate('() => exam.i') == 1
              and not page.locator('#solBody').is_visible()
              and '정답·해설 보기' in page.locator('.solbtn .lbl').inner_text()
              and page.locator('#opts .opt.ans').count() == 0)
        page.locator('.solbtn').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="prev"]').click()
        page.wait_for_timeout(250)
        check('이전 문제도 접힌 채로', page.evaluate('() => exam.i') == 0 and not page.locator('#solBody').is_visible())

        # 선택 즉시 토글
        page.locator('.autotog').click()
        page.wait_for_timeout(150)
        check('선택 즉시 토글 켜짐', page.locator('.autotog').get_attribute('aria-pressed') == 'true')
        page.locator('[data-act="pick"]').nth(2).click()
        page.wait_for_timeout(200)
        check('토글 켜면 선택 즉시 해설', page.locator('#solBody').is_visible()
              and '내 선택 ③ · 정답' in page.locator('.sol-ans .my').inner_text(),
              page.locator('.sol-ans .my').inner_text())
        check('정답 고른 경우 초록 강조', page.locator('#opts .opt.ans').count() == 1)
        shot(page, 'v105-exam-sol-auto.png')
        page.locator('[data-act="next"]').click()
        page.wait_for_timeout(250)
        check('토글 켠 채 다음 문제는 접힘', not page.locator('#solBody').is_visible()
              and page.locator('.autotog').get_attribute('aria-pressed') == 'true')
        page.locator('[data-act="pick"]').nth(0).click()
        page.wait_for_timeout(200)
        check('다음 문제도 선택 즉시 해설', page.locator('#solBody').is_visible())
        page.locator('.autotog').click()
        page.wait_for_timeout(150)
        check('토글 꺼짐', page.locator('.autotog').get_attribute('aria-pressed') == 'false')

        # OMR·제출·채점 기존 로직
        page.locator('[data-act="omr"]').click()
        page.wait_for_timeout(200)
        check('OMR 답안지 60칸 그대로', page.locator('[data-act="omr-jump"]').count() == 60)
        page.locator('[data-act="omr-close"]').first.click()
        page.wait_for_timeout(200)
        expected = page.evaluate('''() => {
            let c = 0; exam.qs.forEach((q, i) => { if (exam.ans[i] === q.ans) c++; });
            return { c, n: exam.qs.length, ans: exam.ans.slice(0, 3) };
        }''')
        check('답안 그대로 저장', expected['n'] == 60 and expected['ans'] == [3, 1, None], str(expected['ans']))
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

        # ── I. 콘솔·가로 넘침 ───────────────────────────────────
        check('콘솔 오류 0', not errs, str(errs[:2]))
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.wait_for_timeout(120)
            ov = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            check(f'{w}px 홈 가로 넘침 0', ov <= 0, f'{ov}px')
            page.locator('.mat-entry').click()
            page.wait_for_timeout(350)
            ov = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            check(f'{w}px 그림 정리 가로 넘침 0', ov <= 0, f'{ov}px')
            page.locator('[data-act="mat-tab"][data-tab="quiz"]').click()
            page.wait_for_timeout(250)
            ov = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            check(f'{w}px OX 퀴즈 가로 넘침 0', ov <= 0, f'{ov}px')
            page.locator('[data-act="mat-back"]').click()
            page.wait_for_timeout(200)
        page.set_viewport_size({'width': 390, 'height': 844})

        # ── J. download.html ────────────────────────────────────
        page.goto(BASE + 'download.html', wait_until='networkidle')
        href = page.locator('#apkBtn').get_attribute('href')
        check('APK 링크 v1.0.5', 'welding-cbt-v1.0.5.apk' in href, href)
        resp = page.request.get(BASE + 'downloads/welding-cbt-v1.0.5.apk')
        check('APK 200 · 6MB 이상', resp.ok and len(resp.body()) > 6 * 1024 * 1024,
              f'{resp.status} · {len(resp.body()) / 1048576:.2f}MB')
        check('다운로드 페이지 v1.0.5 표기', 'v1.0.5' in page.content())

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
