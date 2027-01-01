#!/usr/bin/env python3
"""v1.0.3 기능 검증 — 오답만 보기 · 해설 보기 · AI 질문 복사 (로컬/배포본).

검사 항목
 A. 데이터 — 31회차 · 1,853문항 · 해설 1,853건(빈 해설 0)
 B. 회차 목록 — 푼 회차 표시(오답 N)·안내 문구
 C. 시험→채점 — cbt_history에 wrongIds·lastAnswers 저장
 D. 결과 화면 — 문항마다 해설 보기 버튼, 펼침/접힘, 해설 본문 일치
 E. AI 질문 복사 — 클립보드 형식·토스트
 F. 회차 카드 모달 — [틀린 문항만 보기] / [전체 60문항 풀기] / [닫기], 맞힌·틀린 수
 G. 오답만 보기 화면 — 문항 수·번호 순서·해설 펼침·다시 풀기 버튼
 H. 이전 버전 기록(wrongIds 없음) — 안내 문구 + 전체 풀기
 I. 뒤로가기(cbtBack) — review→rounds→home
 J. 콘솔 오류 0 · 가로 넘침 0
 K. download.html — APK v1.0.8 링크 200·크기

로컬: python3 tools/verify-v103.py      배포본: python3 tools/verify-v103.py --live
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8795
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
        page.goto(BASE + 'index.html', wait_until='load')
        page.wait_for_timeout(500)

        print('\nA. 데이터')
        meta = page.evaluate('''() => {
            const qs = CBT_DATA.questions;
            return { rounds: CBT_DATA.rounds.length, qs: qs.length,
                     exp: qs.filter(q => q.exp && q.exp.length > 10).length,
                     empty: qs.filter(q => !q.exp).length,
                     star: qs.filter(q => /\\*\\*/.test(q.exp || '')).length,
                     byRound: [...new Set(qs.map(q => q.round))].length };
        }''')
        check('31회차', meta['rounds'] == 31, str(meta['rounds']))
        check('1,853문항', meta['qs'] == 1853, str(meta['qs']))
        check('해설 1,853건', meta['exp'] == 1853, f"{meta['exp']}건 · 빈 해설 {meta['empty']}")
        check('해설에 마크다운 기호 없음', meta['star'] == 0, f"{meta['star']}건")

        print('\nB. 회차 목록')
        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(300)
        rows = page.locator('[data-act="start-round"]')
        check('회차 행 31개', rows.count() == 31, str(rows.count()))
        check('안내 문구', '틀린 문항만 보기' in page.locator('.hint').inner_text())
        shot(page, 'v3-01-rounds.png')

        print('\nC. 시험 → 채점')
        page.locator('[data-act="start-round"]').filter(has_text='57회').first.click()
        page.wait_for_timeout(300)
        check('57회 60문항', page.evaluate('() => exam.qs.length') == 60)
        page.evaluate('''() => {
            exam.ans = exam.qs.map((q, i) => i < 35 ? q.ans : (q.ans === 1 ? 2 : 1));
            saveSession(); render();
        }''')
        page.wait_for_timeout(200)
        page.click('[data-act="submit"]')
        page.wait_for_timeout(200)
        page.click('[data-act="do-submit"]')
        page.wait_for_timeout(500)
        wrong_n = page.evaluate('() => result.items.filter(x => !x.ok).length')
        check('채점 결과', wrong_n == 25, f'틀린 {wrong_n}문항')
        hist = page.evaluate('() => JSON.parse(localStorage.getItem("cbt_history")).slice(-1)[0]')
        check('기록에 wrongIds', len(hist.get('wrongIds') or []) == wrong_n, str(len(hist.get('wrongIds') or [])))
        check('기록에 lastAnswers', len(hist.get('lastAnswers') or {}) == 60, str(len(hist.get('lastAnswers') or {})))

        print('\nD. 결과 화면 해설 보기')
        check('문항 카드 수 = 틀린 문항', page.locator('.qcard').count() == wrong_n, str(page.locator('.qcard').count()))
        check('해설 버튼 수 = 문항 수', page.locator('[data-act="exp-toggle"]').count() == wrong_n)
        check('처음엔 접힘', page.evaluate('() => [...document.querySelectorAll(".expbody")].every(b => b.hidden)'))
        page.locator('[data-act="exp-toggle"]').first.click()
        page.wait_for_timeout(200)
        check('누르면 펼쳐짐', page.evaluate('() => !document.querySelector(".expbody").hidden'))
        check('버튼 글자 바뀜', '해설 접기' in page.locator('[data-act="exp-toggle"]').first.inner_text())
        # v1.0.8: 심화 해설이 먼저 열리고 기출 원본 해설(.exp)은 접힌 details 안에 있다 → 펼쳐서 확인
        page.evaluate('() => { document.querySelectorAll(".expbody details").forEach(d => { if (d.querySelector(".exp")) d.open = true; }); }')
        page.wait_for_timeout(120)
        shown = page.locator('.expbody .exp').first.inner_text()
        exp_db = page.evaluate('''() => {
            const id = document.querySelector(".expbody").id.replace("exp-", "");
            return CBT_DATA.questions.find(q => q.id === id).exp;
        }''')
        check('해설 본문이 데이터와 일치', exp_db[:30] in shown, shown[:50].replace('\n', ' '))
        page.locator('[data-act="exp-toggle"]').first.click()
        page.wait_for_timeout(150)
        check('다시 누르면 접힘', page.evaluate('() => document.querySelector(".expbody").hidden'))

        print('\nE. AI 질문 복사')
        page.locator('[data-act="exp-toggle"]').first.click()
        page.wait_for_timeout(150)
        page.locator('[data-act="ask-ai"]').first.click()
        page.wait_for_timeout(500)
        clip = page.evaluate('() => navigator.clipboard.readText()')
        check('머리글', clip.startswith('[용접기능장 CBT 질문]'), clip.splitlines()[0])
        check('회차·번호·과목', '57회' in clip and '번 (용접' in clip, clip.splitlines()[1])
        check('문제 항목', '\n문제: ' in clip)
        check('보기 4개', clip.count('①') >= 1 and '보기: ①' in clip, '')
        check('내 답 / 정답', '내 답:' in clip and '/ 정답:' in clip)
        check('해설 항목', '\n해설: ' in clip)
        check('요청 문장', clip.rstrip().endswith('→ 이 문제 원리가 아직 헷갈리는데 더 쉽게 설명해 주세요!'))
        check('토스트 문구', '복사됐어요! 피클 채팅창에 붙여넣기 하세요' in page.locator('#toast').inner_text(),
              page.locator('#toast').inner_text())
        shot(page, 'v3-02-result-exp.png')
        print('  ── 복사된 질문 ──')
        for line in clip.splitlines()[:6]:
            print('  | ' + line[:110])

        print('\nF. 회차 카드 모달')
        page.evaluate('() => { view = "home"; exam = null; render(); }')
        page.wait_for_timeout(200)
        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(300)
        row57 = page.locator('[data-act="start-round"]').filter(has_text='57회').first
        check('푼 회차에 오답 수 표시', f'오답 {wrong_n}' in row57.inner_text(), row57.inner_text().replace('\n', ' '))
        row57.click()
        page.wait_for_timeout(300)
        check('모달 열림', page.locator('.modal').count() == 1)
        btns = page.locator('.modal-btns .btn').all_inner_texts()
        check('선택 버튼 4개(복습 모드 포함)', btns == ['틀린 문항만 보기', '이 회차 틀린 것만 복습하기', f'전체 60문항 풀기', '닫기'], str(btns))
        mtxt = page.locator('.modal').inner_text()
        check('맞힌/틀린 수 표시', f'{60 - wrong_n} / 60' in mtxt and str(wrong_n) in mtxt)
        shot(page, 'v3-03-modal.png')
        page.click('[data-act="close"]')
        page.wait_for_timeout(200)

        print('\nF2. 안 푼 회차는 바로 시작')
        page.locator('[data-act="start-round"]').filter(has_text='78회').first.click()
        page.wait_for_timeout(300)
        check('모달 없이 시험 시작', page.locator('.modal').count() == 0 and page.evaluate('() => view') == 'exam')
        check('78회 60문항', page.evaluate('() => exam.qs.length') == 60)
        page.evaluate('() => { exam = null; clearSession(); view = "rounds"; render(); }')
        page.wait_for_timeout(200)

        print('\nG. 오답만 보기 화면')
        page.locator('[data-act="start-round"]').filter(has_text='57회').first.click()
        page.wait_for_timeout(300)
        page.click('[data-act="round-wrong"]')
        page.wait_for_timeout(400)
        check('view = review', page.evaluate('() => view') == 'review', page.evaluate('() => view'))
        check('문항 수 일치', page.locator('.qcard').count() == wrong_n, str(page.locator('.qcard').count()))
        nos = page.evaluate('() => review.items.map(it => it.q.no)')
        check('번호 오름차순', nos == sorted(nos), str(nos[:8]))
        check('내 답 표시', page.locator('.qc-opt.is-mine, .qc-opt.is-ans').count() > 0)
        check('해설 버튼 있음', page.locator('[data-act="exp-toggle"]').count() == wrong_n)
        page.locator('[data-act="exp-toggle"]').nth(2).click()
        page.wait_for_timeout(200)
        check('해설 펼침', page.evaluate('() => !document.querySelectorAll(".expbody")[2].hidden'))
        check('AI 버튼 있음', page.locator('[data-act="ask-ai"]').count() == wrong_n)
        check('다시 풀기 버튼', page.locator('[data-act="round-retry"]').count() == 1)
        check('전체 풀기 버튼', page.locator('[data-act="round-full"]').count() == 1)
        page.locator('[data-act="ask-ai"]').nth(2).click()
        page.wait_for_timeout(400)
        clip2 = page.evaluate('() => navigator.clipboard.readText()')
        check('오답 화면에서도 질문 복사', clip2.startswith('[용접기능장 CBT 질문]') and '57회' in clip2)
        overflow = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
        check('오답 화면 가로 넘침 없음', overflow <= 1, f'{overflow}px')
        shot(page, 'v3-04-review.png')

        print('\nI. 뒤로가기')
        check('review→rounds', page.evaluate('() => cbtBack()') is True and page.evaluate('() => view') == 'rounds')
        check('rounds→home', page.evaluate('() => cbtBack()') is True and page.evaluate('() => view') == 'home')

        print('\nH. 이전 버전 기록 안내')
        page.evaluate('''() => {
            const h = JSON.parse(localStorage.getItem("cbt_history") || "[]");
            h.push({ ts: Date.now() - 86400000, mode: "round", round: 55, title: "55회",
                     total: 60, correct: 40, score: 66.7 });
            localStorage.setItem("cbt_history", JSON.stringify(h));
        }''')
        page.reload(wait_until='load')
        page.wait_for_timeout(500)
        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(300)
        page.locator('[data-act="start-round"]').filter(has_text='55회').first.click()
        page.wait_for_timeout(300)
        body = page.locator('.modal').inner_text()
        check('이전 기록 안내 문구', '이전 버전에서 푼 기록' in body and '오답 목록이 저장되지 않았어요' in body, body[:60].replace('\n', ' '))
        check('전체 풀기 버튼만', page.locator('[data-act="round-wrong"]').count() == 0 and page.locator('[data-act="round-full"]').count() == 1)
        page.click('[data-act="round-full"]')
        page.wait_for_timeout(300)
        check('전체 풀기로 연결', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.round') == 55)
        page.evaluate('() => { exam = null; clearSession(); view = "home"; render(); }')

        print('\nJ. 레이아웃·콘솔')
        overflow = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
        check('홈 가로 넘침 없음', overflow <= 1, f'{overflow}px')
        check('콘솔 오류 없음', len(errs) == 0, ' / '.join(errs[:3]))

        print('\nK. download.html')
        page.goto(BASE + 'download.html', wait_until='load')
        page.wait_for_timeout(300)
        href = page.get_attribute('#apkBtn', 'href')
        check('APK 링크 v1.0.8', href.endswith('downloads/welding-cbt-v1.0.8.apk'), href)
        apk_url = href if href.startswith('http') else BASE + href.lstrip('./')
        resp = page.request.get(apk_url)
        size = len(resp.body()) if resp.status == 200 else 0
        check('APK 200 OK', resp.status == 200, str(resp.status))
        check('APK 6MB 이상', size > 6 * 1024 * 1024, f'{size / 1048576:.2f}MB')
        check('웹 버튼 → ./', page.get_attribute('#webBtn', 'href') == './')
        check('버전 표기 v1.0.8', 'v1.0.8' in page.content())
        shot(page, 'v3-05-download.png')

        browser.close()

    if httpd:
        httpd.shutdown()
    print(f'\n결과: {len(oks)} 통과 / {len(fails)} 실패')
    for f in fails:
        print('  ✗', f)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
