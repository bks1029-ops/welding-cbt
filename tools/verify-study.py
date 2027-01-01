#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""학습실(v1.0.4 기능) 검증 — 로컬 저장소 또는 배포본(GitHub Pages).

검사 항목
 A. 데이터 — 30주제 · 기출 ID 존재·최근 회차 · 빈도 1회 이상 · 과목군 5개
 B. 홈 — 학습실 카드(진도 완료 N / 30) · 모의고사 시작보다 위
 C. 목록 — 30행 · 필터 6개 · 과목별 개수 · 배지 '최근 N회 출제'
 D. 상세 — ①원리 ②함정·기준 ③기출, 모든 주제에서 열리고 가로 넘침 0
 E. 기출 — 보기 선택 시 정답/오답 표시 · 해설 펼침 · '정답·해설 보기' 동작
 F. 이해 완료 — localStorage 저장 · 홈 진도 반영 · 새로고침 유지 · 해제
 G. AI 복사 — 클립보드에 주제·원리·공식이 들어간다
 H. 뒤로가기 — 상세→목록→홈, cbtBack/cbtIsHome
 I. 콘솔 오류 0 · 390/360px 가로 넘침 0
 J. download.html — v1.0.5 APK 링크 200·6MB 이상

실행: python3 tools/verify-study.py [--live]
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8797
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'
OUT = os.path.join(ROOT, 'tools', 'out')
fails, oks = [], []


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
        page.wait_for_timeout(300)

        # ── A. 데이터 ───────────────────────────────────────────
        data = page.evaluate('() => window.CBT_STUDY')
        ids = set(page.evaluate('() => CBT_DATA.questions.map(q => q.id)'))
        rounds = {q['round'] for q in page.evaluate('() => CBT_DATA.questions')}
        topics = data['topics']
        check('학습실 데이터 로드', isinstance(data, dict) and len(topics) == 30, f'{len(topics)}주제')
        check('과목군 5개 + 전체', [g[0] for g in data['groups']] == ['all', '공학', '재료', '설계', '검사', '경영'])
        bad_q = [q for t in topics for q in t['q'] if q not in ids]
        check('기출 문항 ID 전부 존재', not bad_q, str(bad_q[:3]))
        old_q = [q for t in topics for q in t['q'] if int(q.split('-')[0]) < 57]
        check('기출 문항 최근 회차(57~78)', not old_q, str(old_q[:3]))
        cnt_bad = [t['id'] for t in topics if not (2 <= len(t['q']) <= 3)]
        check('주제마다 기출 2~3문항', not cnt_bad, str(cnt_bad))
        freq_bad = [t['id'] for t in topics if not (1 <= t['freq'] <= len(data['recentRounds']))]
        check('빈도 배지 1~11회', not freq_bad, str(freq_bad))
        check('원리·함정·공식 문단 존재',
              all(t['why'] and t['traps'] and t['pts'] and t['f'] for t in topics))

        # ── B. 홈 카드 ──────────────────────────────────────────
        card = page.locator('.study-card')
        check('홈 학습실 카드', card.count() == 1)
        ctext = card.inner_text()
        check('카드 제목·진도', '학습실' in ctext and '완료 0 / 30' in ctext, ctext.replace('\n', ' / ')[:80])
        top_card = page.evaluate("""() => {
            const s = document.querySelector('.study-card');
            const m = [...document.querySelectorAll('.section-title h2')].find(h => h.textContent.includes('모의고사 시작'));
            return s && m ? (s.compareDocumentPosition(m) & Node.DOCUMENT_POSITION_FOLLOWING) > 0 : false;
        }""")
        check('모드 선택(모의고사 시작)보다 위', top_card)
        shot(page, 'study-v104-home.png')

        # ── C. 목록 ─────────────────────────────────────────────
        card.click()
        page.wait_for_timeout(250)
        check('목록 30행', page.locator('.srow').count() == 30, str(page.locator('.srow').count()))
        filters = page.locator('.sfilter button')
        check('필터 6개', filters.count() == 6, str(filters.count()))
        expect = {'전체': 30, '용접공학': 11, '용접재료': 7, '용접설계시공': 5, '검사·자동화': 3, '공업경영': 4}
        for label, n in expect.items():
            filters.filter(has_text=label).first.click()
            page.wait_for_timeout(120)
            got = page.locator('.srow').count()
            check(f'필터 {label} = {n}', got == n, f'{got}행')
        filters.filter(has_text='전체').first.click()
        page.wait_for_timeout(120)
        check('배지 표기', page.locator('.fpill').count() == 30 and '최근' in page.locator('.fpill').first.inner_text())
        shot(page, 'study-v104-list.png', full=False)

        # ── D~E. 모든 주제 상세 · 기출 ─────────────────────────
        topics_json = json.dumps(topics, ensure_ascii=False)
        page.evaluate('() => {}')
        detail_bad, overflow_bad, sec_bad = [], [], []
        for idx in range(30):
            page.locator('.srow').nth(idx).click()
            page.wait_for_timeout(90)
            t = page.evaluate(f'() => ({topics_json})[{idx}]')
            if page.locator('.sd-head h2').count() != 1:
                detail_bad.append(t['id']); page.locator('.back').click(); page.wait_for_timeout(60); continue
            title = page.locator('.sd-head h2').inner_text()
            if t['t'][:12] not in title:
                detail_bad.append(t['id'] + ':제목')
            if page.locator('.sd-k').count() != 3 or page.locator('.sq').count() != len(t['q']):
                sec_bad.append(t['id'])
            ov = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            if ov > 0:
                overflow_bad.append(f"{t['id']}:{ov}px")
            if idx == 0:
                shot(page, 'study-v104-detail.png', full=True)
            page.locator('.back').click()
            page.wait_for_timeout(60)
        check('30주제 상세 전부 열림', not detail_bad, str(detail_bad[:3]))
        check('상세 3구역 + 기출 수 일치', not sec_bad, str(sec_bad[:3]))
        check('상세 가로 넘침 0px', not overflow_bad, str(overflow_bad[:3]))

        # 기출 보기 — 정답/오답 표시와 해설
        page.locator('.srow', has_text='수하특성').click()
        page.wait_for_timeout(150)
        sq = page.locator('.sq').first
        qid = sq.get_attribute('data-sq')
        ans = page.evaluate('qid => CBT_DATA.questions.find(q => q.id === qid).ans', qid)
        wrong = 0 if ans != 1 else 1
        sq.locator('.sq-opt').nth(wrong).click()
        page.wait_for_timeout(120)
        check('오답 보기 표시', page.locator(f'[data-sq="{qid}"] .sq-opt.wrong').count() == 1)
        check('정답 보기 표시', page.locator(f'[data-sq="{qid}"] .sq-opt.right').count() == 1)
        check('해설 펼침', page.locator(f'[data-exp="{qid}"]').is_visible())
        sq2 = page.locator('.sq').nth(1)
        qid2 = sq2.get_attribute('data-sq')
        sq2.locator('.sq-reveal').click()
        page.wait_for_timeout(120)
        check('정답·해설 보기 버튼', page.locator(f'[data-exp="{qid2}"]').is_visible())
        shot(page, 'study-v104-quiz.png', full=True)

        # ── F. 이해 완료 ────────────────────────────────────────
        page.locator('.donebtn').click()
        page.wait_for_timeout(150)
        saved = page.evaluate("() => JSON.parse(localStorage.getItem('cbt_study_done') || '{}')")
        check('이해 완료 저장', 'arc' in saved, str(list(saved)[:3]))
        check('버튼 상태 on', 'on' in (page.locator('.donebtn').get_attribute('class') or ''))
        page.locator('.back').click(); page.wait_for_timeout(100)
        check('목록에 완료 배지', page.locator('.srow.done').count() == 1)
        page.locator('.back').click(); page.wait_for_timeout(100)
        check('홈 진도 반영', '완료 1 / 30' in page.locator('.study-card').inner_text())
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(250)
        check('새로고침 후 진도 유지', '완료 1 / 30' in page.locator('.study-card').inner_text())

        # ── G. AI 복사 ──────────────────────────────────────────
        page.locator('.study-card').click(); page.wait_for_timeout(120)
        page.locator('.srow', has_text='수하특성').click(); page.wait_for_timeout(120)
        page.locator('[data-act="study-ai"]').click()
        page.wait_for_timeout(250)
        clip = page.evaluate('() => navigator.clipboard.readText()')
        check('AI 질문 복사', '용접기능장 CBT 학습실' in clip and '수하특성' in clip and '공식' in clip,
              clip[:70].replace('\n', ' '))

        # ── H. 뒤로가기 ─────────────────────────────────────────
        back1 = page.evaluate('() => cbtBack()')
        page.wait_for_timeout(80)
        back2 = page.evaluate('() => cbtBack()')
        page.wait_for_timeout(80)
        at_home = page.evaluate('() => cbtIsHome()')
        back3 = page.evaluate('() => cbtBack()')
        check('뒤로가기 상세→목록→홈', back1 and back2 and '학습실' in page.locator('.study-card').inner_text())
        check('홈에서 cbtIsHome true', at_home)
        check('홈에서 cbtBack false', back3 is False)

        # ── I. 콘솔·가로 넘침 ───────────────────────────────────
        check('콘솔 오류 0', not errs, str(errs[:2]))
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.wait_for_timeout(120)
            ov = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
            check(f'{w}px 가로 넘침 0', ov <= 0, f'{ov}px')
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
