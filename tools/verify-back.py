#!/usr/bin/env python3
"""뒤로가기(cbtBack) 집중 검증 — v1.0.1 수정 확인용(회차 수 31 기준).

안드로이드 뒤로가기가 의존하는 계약만 빠르게 확인한다(스크린샷·대용량 렌더 없음):

  홈          → cbtBack() false   (앱이 "한 번 더 누르면 종료됩니다" 후 종료)
  회차 목록   → cbtBack() true    → 홈
  시험 중     → cbtBack() true    → 나가기 확인 모달 → cbtBack() true → 모달 닫힘
  일시정지    → cbtBack() true    → 재개
  OMR 답안지  → cbtBack() true    → 닫힘
  결과        → cbtBack() true    → 홈

실행:
    python3 tools/verify-back.py            # 저장소 파일
    python3 tools/verify-back.py --live     # https://bks1029-ops.github.io/welding-cbt/
"""
import functools
import http.server
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
PORT = 8795
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'

fails = []


def check(name, cond, detail=''):
    print(('  ok   ' if cond else '  FAIL ') + name + (f' — {detail}' if detail else ''))
    if not cond:
        fails.append(name)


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
    httpd = None if IS_LIVE else serve()
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        # 앱이 넣는 브리지와 같은 모양 (v1.0.1 — setAtHome)
        pg.add_init_script('window.__atHome = null; window.AndroidCBT = { copyText: function(){}, setAtHome: function(h){ window.__atHome = h; } };')
        pg.goto(BASE + 'index.html', wait_until='load')
        pg.wait_for_timeout(500)

        print('\nA. 홈')
        check('cbtIsHome() true', pg.evaluate('() => window.cbtIsHome()') is True)
        check('네이티브에 홈 알림', pg.evaluate('() => window.__atHome') is True, str(pg.evaluate('() => window.__atHome')))
        check('cbtBack() false (앱이 종료 안내)', pg.evaluate('() => window.cbtBack()') is False)

        print('\nB. 회차별 풀기 → 뒤로')
        pg.click('[data-act="open-rounds"]')
        pg.wait_for_timeout(250)
        check('회차 목록', pg.locator('[data-act="start-round"]').count() == 31,
              str(pg.locator('[data-act="start-round"]').count()))
        check('홈 아님을 알림', pg.evaluate('() => window.__atHome') is False)
        check('cbtBack() true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(250)
        check('홈으로 돌아감', pg.locator('[data-act="open-rounds"]').count() == 1)
        check('다시 홈 알림', pg.evaluate('() => window.__atHome') is True)

        print('\nC. 시험 중 → 뒤로 → 나가기 확인')
        pg.click('[data-act="open-rounds"]')
        pg.wait_for_timeout(200)
        pg.locator('[data-act="start-round"]').first.click()
        pg.wait_for_timeout(300)
        check('시험 시작', pg.evaluate('() => exam.qs.length') == 60)
        check('cbtBack() true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(200)
        check('나가기 확인 모달', pg.locator('.modal').count() == 1)
        check('모달에서 cbtBack() true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(200)
        check('모달 닫힘', pg.locator('.modal').count() == 0)
        check('시험은 그대로', pg.evaluate('() => view') == 'exam')
        check('시험 중에는 홈 아님', pg.evaluate('() => window.__atHome') is False)

        print('\nD. 일시정지 · OMR')
        pg.click('[data-act="pause"]')
        pg.wait_for_timeout(200)
        check('일시정지 화면', pg.locator('.pause-card').count() == 1)
        check('일시정지에서 cbtBack() true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(200)
        check('재개됨', pg.evaluate('() => exam.paused') is False)
        pg.click('[data-act="omr"]')
        pg.wait_for_timeout(250)
        check('OMR 열림', pg.evaluate('() => sheetOpen') is True)
        check('OMR에서 cbtBack() true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(200)
        check('OMR 닫힘', pg.evaluate('() => sheetOpen') is False)

        print('\nE. 결과 화면 → 뒤로')
        pg.evaluate('() => { for (let i = 0; i < exam.qs.length; i++) exam.ans[i] = exam.qs[i].ans; saveSession(); }')
        pg.click('[data-act="submit"]')
        pg.wait_for_timeout(200)
        pg.click('[data-act="do-submit"]')
        pg.wait_for_timeout(400)
        check('결과 화면', pg.evaluate('() => view') == 'result')
        check('cbtBack() true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(300)
        check('결과 → 홈', pg.evaluate('() => view') == 'home')
        check('홈 알림', pg.evaluate('() => window.__atHome') is True)
        check('홈에서 cbtBack() false', pg.evaluate('() => window.cbtBack()') is False)
        check('콘솔 오류 없음', not errors, ' / '.join(errors[:3]))
        b.close()

    if httpd:
        httpd.shutdown()
    print(f'\n결과: {"통과" if not fails else f"{len(fails)} 실패"}')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
