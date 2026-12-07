#!/usr/bin/env python3
"""v1.0.3 새 기능 빠른 점검 — 오답만 보기 · 해설 보기 · AI 질문 복사."""
import functools, http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

PORT = 8793
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True,
                            locale='ko-KR', permissions=['clipboard-read', 'clipboard-write'])
        page = ctx.new_page()
        page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
        page.wait_for_timeout(400)

        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='57회').first.click()
        page.wait_for_timeout(300)
        print('exam qs:', page.evaluate('() => exam.qs.length'))

        # 10문항만 정답, 나머지는 1번으로 → 오답 다수
        page.evaluate('''() => {
            exam.ans = exam.qs.map((q, i) => i < 10 ? q.ans : (q.ans === 1 ? 2 : 1));
            saveSession(); render();
        }''')
        page.wait_for_timeout(150)
        page.click('[data-act="submit"]')
        page.wait_for_timeout(200)
        page.click('[data-act="do-submit"]')
        page.wait_for_timeout(400)

        print('score:', page.evaluate('() => result.score'))
        print('exp buttons:', page.locator('[data-act="exp-toggle"]').count())
        print('expbody hidden before:', page.evaluate('() => document.querySelectorAll(".expbody").length && document.querySelector(".expbody").hidden'))
        page.locator('[data-act="exp-toggle"]').first.click()
        page.wait_for_timeout(200)
        print('expbody hidden after:', page.evaluate('() => document.querySelector(".expbody").hidden'))
        print('label:', page.locator('[data-act="exp-toggle"]').first.inner_text().strip())
        print('exp text:', page.locator('.expbody .exp').first.inner_text()[:80])
        page.locator('[data-act="ask-ai"]').first.click()
        page.wait_for_timeout(400)
        clip = page.evaluate('() => navigator.clipboard.readText()')
        print('--- clip ---')
        print(clip)
        print('toast:', page.locator('#toast').inner_text())
        print('localStorage keys:', page.evaluate('() => Object.keys(localStorage).sort()'))
        hist = page.evaluate('() => JSON.parse(localStorage.cbt_history)[0]')
        print('hist has wrongIds:', len(hist.get('wrongIds', [])), 'answers:', len(hist.get('lastAnswers', {})))

        # 홈 → 회차 → 57회 카드 → 모달
        page.evaluate('() => { view = "home"; exam = null; render(); }')
        page.wait_for_timeout(200)
        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(250)
        print('round row text:', page.locator('[data-act="start-round"]').filter(has_text='57회').first.inner_text().replace('\n', ' | '))
        page.locator('[data-act="start-round"]').filter(has_text='57회').first.click()
        page.wait_for_timeout(250)
        print('modal:', page.locator('.modal').inner_text().replace('\n', ' | '))
        print('modal buttons:', page.locator('.modal-btns .btn').all_inner_texts())
        page.locator('[data-act="round-wrong"]').click()
        page.wait_for_timeout(400)
        print('view:', page.evaluate('() => view'), 'review items:', page.evaluate('() => review.items.length'))
        print('review cards:', page.locator('.qcard').count())
        page.locator('[data-act="exp-toggle"]').nth(1).click()
        page.wait_for_timeout(150)
        print('second card open:', page.evaluate('() => document.querySelectorAll(".expbody")[1].hidden'))
        page.screenshot(path='tools/out/smoke-review.png', full_page=True)
        ov = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
        print('overflow:', ov)
        print('errors:', errs)
        b.close()
    httpd.shutdown()


if __name__ == '__main__':
    main()
