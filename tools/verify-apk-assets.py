#!/usr/bin/env python3
"""APK 안에 든 웹 파일 검증 — 앱이 실제로 들고 있는 index.html·data.js 를 그대로 띄워 본다.

앱(WebView)은 https://appassets.androidplatform.net/assets/www/index.html 로 이 파일들을 연다.
여기서는 같은 파일을 로컬 http 로 열어 ① 문항이 다 뜨는지 ② 안드로이드 클립보드 브리지
(AndroidCBT.copyText)가 있을 때 복사가 네이티브로 넘어가는지 ③ 콘솔 오류가 없는지 본다.

실행: python3 tools/verify-apk-assets.py [APK 경로]
"""
import functools
import hashlib
import http.server
import os
import socketserver
import sys
import tempfile
import threading
import zipfile

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'downloads', 'welding-cbt-v1.0.8.apk')
PORT = 8793


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    fails = []

    def check(name, cond, detail=''):
        print(('  ok   ' if cond else '  FAIL ') + name + (f' — {detail}' if detail else ''))
        if not cond:
            fails.append(name)

    print(f'APK: {APK} ({os.path.getsize(APK)/1048576:.2f}MB)')
    tmp = tempfile.mkdtemp(prefix='cbt-apk-')
    with zipfile.ZipFile(APK) as z:
        names = z.namelist()
        mats = [n for n in names if n.startswith('assets/www/assets/materials/') and n.endswith('.png')]
        for need in ('assets/www/index.html', 'assets/www/data.js', 'assets/www/study.js', 'assets/www/materials.js'):
            check(f'{need} 포함', need in names)
        check('그림 도해 29장 포함', len(mats) == 29, str(len(mats)))
        expl = [n for n in names if n.startswith('assets/www/assets/explain/') and n.endswith('.svg')]
        check('문항별 심화 도해 781장 포함', len(expl) == 781, str(len(expl)))
        check('explanations.js 포함', 'assets/www/explanations.js' in names)
        # 앱이 들고 있는 www 전체를 그대로 꺼내 브라우저로 띄워 본다
        www = [n for n in names if n.startswith('assets/www/') and not n.endswith('/')]
        for need in www:
            z.extract(need, tmp)
        check('앱에 든 index.html == 저장소 index.html',
              sha(os.path.join(tmp, 'assets/www/index.html')) == sha(os.path.join(ROOT, 'index.html')))
        check('앱에 든 data.js == 저장소 data.js',
              sha(os.path.join(tmp, 'assets/www/data.js')) == sha(os.path.join(ROOT, 'data.js')))
        check('앱에 든 study.js == 저장소 study.js',
              sha(os.path.join(tmp, 'assets/www/study.js')) == sha(os.path.join(ROOT, 'study.js')))
        check('앱에 든 materials.js == 저장소 materials.js',
              sha(os.path.join(tmp, 'assets/www/materials.js')) == sha(os.path.join(ROOT, 'materials.js')))
        check('앱에 든 explanations.js == 저장소 explanations.js',
              sha(os.path.join(tmp, 'assets/www/explanations.js')) == sha(os.path.join(ROOT, 'explanations.js')))
        same_png = all(sha(os.path.join(tmp, n)) == sha(os.path.join(ROOT, 'assets', 'materials', os.path.basename(n)))
                       for n in mats)
        check('앱에 든 도해 PNG == 저장소 assets/materials', same_png)
        same_svg = all(sha(os.path.join(tmp, n)) == sha(os.path.join(ROOT, 'assets', 'explain', os.path.basename(n)))
                       for n in expl)
        check('앱에 든 심화 도해 SVG 781장 == 저장소 assets/explain', same_svg)
    # v2/v3 서명은 zip 안이 아니라 파일 끝의 APK Signing Block 에 들어간다
    with open(APK, 'rb') as f:
        blob = f.read()
    check('APK 서명 블록(v2/v3)', b'APK Sig Block 42' in blob,
          f'offset {blob.find(b"APK Sig Block 42")}')

    web = os.path.join(tmp, 'assets', 'www')
    handler = functools.partial(Quiet, directory=web)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        # 앱이 넣는 네이티브 브리지와 같은 모양 (v1.0.1: setAtHome 추가)
        pg.add_init_script('window.__nativeCopied = null; window.__atHome = null; window.AndroidCBT = { copyText: function(t){ window.__nativeCopied = t; }, setAtHome: function(h){ window.__atHome = h; } };')
        pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='load')
        pg.wait_for_timeout(400)
        check('문항 1,853', pg.evaluate('() => CBT_DATA.questions.length') == 1853)
        check('심화 해설 1,853문항 로드(explanations.js)', pg.evaluate('() => Object.keys(CBT_EXPLAIN || {}).length') == 1853
              and pg.evaluate('() => CBT_DATA.questions.every(q => CBT_EXPLAIN[q.id] && CBT_EXPLAIN[q.id].correct_why && CBT_EXPLAIN[q.id].tip)'))
        check('회차 31', pg.evaluate('() => CBT_DATA.rounds.length') == 31)
        check('학습실 30주제', pg.evaluate('() => CBT_STUDY.topics.length') == 30)
        check('홈 여부를 네이티브에 알림', pg.evaluate('() => window.__atHome') is True, str(pg.evaluate('() => window.__atHome')))
        check('그림으로 이해하기 데이터 — 29장·30토픽·OX 96', pg.evaluate('() => CBT_MATERIALS.topics.length') == 29
              and pg.evaluate('() => CBT_MATERIALS.quiz.length') == 96
              and pg.evaluate('() => new Set(CBT_MATERIALS.topics.flatMap(t => t.topicIds)).size') == 30)
        pg.click('.mat-entry')
        pg.wait_for_timeout(400)
        imgs = pg.evaluate("() => [...document.querySelectorAll('.mat-fig img')].map(i => i.naturalWidth)")
        check('앱 안에서 도해 29장 로드', len(imgs) == 29 and all(w >= 1990 for w in imgs), str(len(imgs)) + '장 ' + str(sorted(set(imgs))))
        check('그림 화면 뒤로 → 홈', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(200)
        pg.click('[data-act="study-open"]')
        pg.wait_for_timeout(200)
        check('학습실 목록 30행', pg.locator('.srow').count() == 30)
        check('학습실에서는 홈 아님을 알림', pg.evaluate('() => window.__atHome') is False, str(pg.evaluate('() => window.__atHome')))
        pg.locator('.srow').first.click()
        pg.wait_for_timeout(150)
        check('학습실 상세 열림', pg.locator('.sd-k').count() == 3)
        check('학습실 상세 뒤로 → 목록', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(150)
        check('학습실 목록 뒤로 → 홈', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(150)
        check('학습실에서 홈 복귀 후 알림', pg.evaluate('() => window.__atHome') is True, str(pg.evaluate('() => window.__atHome')))
        pg.click('[data-act="open-rounds"]')
        pg.wait_for_timeout(200)
        check('회차 목록에서는 홈 아님을 알림', pg.evaluate('() => window.__atHome') is False, str(pg.evaluate('() => window.__atHome')))
        check('회차 목록 뒤로 → true', pg.evaluate('() => window.cbtBack()') is True)
        pg.wait_for_timeout(200)
        check('홈 복귀 후 다시 알림', pg.evaluate('() => window.__atHome') is True, str(pg.evaluate('() => window.__atHome')))
        pg.click('[data-act="open-rounds"]')
        pg.wait_for_timeout(200)
        pg.locator('[data-act="start-round"]').first.click()
        pg.wait_for_timeout(250)
        check('시험 시작', pg.evaluate('() => exam.qs.length') == 60)
        # 심화 해설 카드 + 도해가 앱 assets 안에서 로드되는지 (첫 문항 보기 선택 → 즉시 해설)
        pg.locator('[data-act="pick"]').nth(0).click()
        pg.wait_for_timeout(400)
        dxinfo = pg.evaluate('''() => { const d = document.querySelector("#solBody .dx"); const im = d && d.querySelector(".dx-fig img");
            return d ? { id: d.dataset.dx, why: d.querySelector(".dx-why").innerText.length, wrong: d.querySelectorAll(".dx-w").length,
                         tip: !!d.querySelector(".dx-tip"), img: im ? [im.getAttribute("src"), im.naturalWidth] : null } : null; }''')
        check('앱 안에서 심화 해설 카드·도해 로드', bool(dxinfo) and dxinfo['why'] > 20 and dxinfo['wrong'] == 3 and dxinfo['tip']
              and (dxinfo['img'] is None or dxinfo['img'][1] > 0), str(dxinfo))
        pg.evaluate('''() => { for (let i = 0; i < exam.qs.length; i++) exam.ans[i] = 1; saveSession(); }''')
        pg.click('[data-act="submit"]')
        pg.wait_for_timeout(150)
        pg.click('[data-act="do-submit"]')
        pg.wait_for_timeout(300)
        wrong = pg.evaluate('() => result.items.filter(x => !x.ok).length')
        pg.click('[data-act="copy-wrong"]')
        pg.wait_for_timeout(400)
        native = pg.evaluate('() => window.__nativeCopied')
        check('복사가 네이티브 브리지로 전달', bool(native) and len(native) > 100, f'{len(native) if native else 0}자')
        check('복사 내용에 회차·점수·틀린 문항', bool(native) and '용접기능장 CBT' in native and f'틀린 문항 {wrong}개' in native)
        check('토스트 표시', pg.locator('#toast.on').count() == 1)
        check('콘솔 오류 없음', not errors, ' / '.join(errors[:3]))
        b.close()

    httpd.shutdown()
    print(f'\n결과: {"통과" if not fails else f"{len(fails)} 실패"}')
    if fails:
        sys.exit(1)


if __name__ == '__main__':
    main()
