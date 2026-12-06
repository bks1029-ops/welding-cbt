#!/usr/bin/env python3
"""웹 버전 검증 — 용접기능장 CBT (GitHub Pages 배포 전 로컬 확인).

검사 항목
 A. 데이터 — 21회차 · 1,253문항 · 그림 137장(문제 34 + 보기 103)이 data: URI로 들어 있나
 B. 홈/회차 목록 — 회차 21개가 모두 보이고, 57회(복원) 표시가 있다
 C. 시험 — 57회 시작 시 60문항·60:00 타이머·OMR 답안지, 보기 선택·문항 이동
 D. 제출·채점 — 확인 모달 → 결과 화면(점수·과목별 정답률·틀린 문제 탭)
 E. 오답 복사 — 「틀린 문제 복사하기」 클릭 시 클립보드에 회차·점수·틀린 문항이 들어가고 토스트가 뜬다
 F. 저장 — localStorage 세 키(cbt_history·cbt_wrong_ids·cbt_last_wrong)가 남는다
 G. 앱 뒤로가기 — cbtBack()이 결과→홈, 홈에서 false
 H. 콘솔 오류 0 · 390×844 모바일 화면에서 가로 넘침 없음
 I. download.html — APK 링크 200 + 4MB 이상, 웹 버튼이 ./ 를 가리킨다

로컬: python3 tools/verify-web.py
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8791
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'
OUT = os.path.join(ROOT, 'tools', 'out')

fails = []
oks = []


def check(name, cond, detail=''):
    if cond:
        oks.append(name)
        print(f'  ok   {name}' + (f' — {detail}' if detail else ''))
    else:
        fails.append(name + (f' — {detail}' if detail else ''))
        print(f'  FAIL {name}' + (f' — {detail}' if detail else ''))



def shot(page, name, full=True):
    """스크린샷은 참고용 — 길이가 긴 화면에서 chromium 이 실패해도 검증은 이어 간다."""
    try:
        page.screenshot(path=os.path.join(OUT, name), full_page=full)
    except Exception as e:  # noqa: BLE001
        print(f'  note 스크린샷 생략({name}) — {str(e).splitlines()[0][:70]}')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def main():
    os.makedirs(OUT, exist_ok=True)
    print(f'대상: {BASE}')
    httpd = None if IS_LIVE else serve()
    console_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(
            viewport={'width': 390, 'height': 844},
            device_scale_factor=3,
            is_mobile=True,
            has_touch=True,
            locale='ko-KR',
            permissions=['clipboard-read', 'clipboard-write'],
        )
        page = ctx.new_page()
        page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: console_errors.append(str(e)))

        page.goto(BASE + 'index.html', wait_until='load')
        page.wait_for_timeout(400)

        print('\nA. 데이터')
        meta = page.evaluate('''() => ({
            rounds: CBT_DATA.rounds.length,
            qs: CBT_DATA.questions.length,
            figQ: CBT_DATA.questions.filter(q => q.fig).length,
            figInlined: CBT_DATA.questions.filter(q => q.fig && q.fig.startsWith("data:image")).length,
            choiceImgs: CBT_DATA.questions.reduce((n, q) => n + q.choices.filter(c => c.img).length, 0),
            choiceImgInlined: CBT_DATA.questions.reduce((n, q) => n + q.choices.filter(c => c.img && c.img.startsWith("data:image")).length, 0),
            imageQs: CBT_DATA.questions.filter(q => q.fig || q.choices.some(c => c.img)).length,
            missingAns: CBT_DATA.questions.filter(q => !(q.ans >= 1 && q.ans <= 4)).length,
            exp: CBT_DATA.questions.filter(q => q.exp).length,
            ids: new Set(CBT_DATA.questions.map(q => q.id)).size,
        })''')
        check('21회차', meta['rounds'] == 21, str(meta['rounds']))
        check('1,253문항', meta['qs'] == 1253, str(meta['qs']))
        check('문항 ID 중복 없음', meta['ids'] == meta['qs'], f"{meta['ids']}/{meta['qs']}")
        check('정답 번호 1~4', meta['missingAns'] == 0, f"이상 {meta['missingAns']}건")
        check('문제 그림 문항 34개', meta['figQ'] == 34, str(meta['figQ']))
        check('보기 그림 103개', meta['choiceImgs'] == 103, str(meta['choiceImgs']))
        check('그림 137장 모두 data: URI로 내장',
              meta['figInlined'] + meta['choiceImgInlined'] == 137,
              f"{meta['figInlined'] + meta['choiceImgInlined']}/137")
        check('그림 있는 문항 58개', meta['imageQs'] == 58, str(meta['imageQs']))
        check('57회 해설 수록', meta['exp'] == 60, str(meta['exp']))

        print('\nB. 홈 / 회차 목록')
        check('제목', page.title() == '용접기능장 CBT 모의고사', page.title())
        check('홈 모드 버튼 3개', page.locator('[data-act="open-rounds"], [data-act="random"], [data-act="wrong"]').count() == 3)
        check('오답 노트 비어 있으면 비활성', page.locator('[data-act="wrong"]').is_disabled())
        shot(page, 'v1-01-home.png')
        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(250)
        rows = page.locator('[data-act="start-round"]')
        check('회차 행 21개', rows.count() == 21, str(rows.count()))
        check('57회 복원 표시', '복원문제' in page.locator('[data-act="start-round"]').first.inner_text(),
              page.locator('[data-act="start-round"]').first.inner_text().replace('\n', ' '))
        shot(page, 'v1-02-rounds.png')

        print('\nC. 시험 화면 (57회)')
        rows.first.click()
        page.wait_for_timeout(300)
        check('문제 수 60', page.evaluate('() => exam.qs.length') == 60)
        clock = page.locator('.clock, .timer').first.inner_text().strip()
        check('남은 시간 표시', clock in ('60:00', '59:59', '59:58'), clock)
        check('보기 4개', page.locator('[data-act="pick"]').count() == 4, str(page.locator('[data-act="pick"]').count()))
        page.locator('[data-act="pick"]').first.click()
        page.wait_for_timeout(150)
        check('선택 표시', page.locator('[data-act="pick"].sel').count() == 1)
        page.click('[data-act="omr"]')
        page.wait_for_timeout(200)
        check('OMR 답안지 60칸', page.locator('[data-act="omr-jump"]').count() == 60, str(page.locator('[data-act="omr-jump"]').count()))
        shot(page, 'v1-03-omr.png', full=False)
        page.click('[data-act="omr-close"]')
        page.wait_for_timeout(200)

        # 남은 문항: 정답 1번으로 채워 일부러 틀리게 만든다 (앞 1문항은 사용자가 고른 답 유지)
        page.evaluate('''() => {
            for (let i = 0; i < exam.qs.length; i++) if (exam.ans[i] == null) exam.ans[i] = 1;
            saveSession(); render();
        }''')
        page.wait_for_timeout(150)
        shot(page, 'v1-04-exam.png')

        print('\nD. 제출 · 채점')
        page.click('[data-act="submit"]')
        page.wait_for_timeout(200)
        check('제출 확인 모달', page.locator('.modal').count() == 1)
        page.click('[data-act="do-submit"]')
        page.wait_for_timeout(400)
        check('결과 화면', page.locator('.scorecard').count() == 1)
        score = page.evaluate('() => result.score')
        correct = page.evaluate('() => result.correct')
        check('점수 계산', abs(score - correct / 60 * 100) < 0.05, f'{score}점 · {correct}/60')
        check('과목별 막대 6개', page.locator('.subj').count() == 6, str(page.locator('.subj').count()))
        shot(page, 'v1-05-result.png')

        print('\nE. 틀린 문제 복사')
        wrong_n = page.evaluate('() => result.items.filter(x => !x.ok).length')
        btn = page.locator('[data-act="copy-wrong"]')
        check('복사 버튼 있음', btn.count() == 1, f'틀린 {wrong_n}문항')
        check('복사 버튼 문구', '틀린 문제 복사하기' in btn.inner_text())
        btn.click()
        page.wait_for_timeout(500)
        clip = page.evaluate('() => navigator.clipboard.readText()')
        check('클립보드에 내용', len(clip) > 100, f'{len(clip)}자')
        check('회차/모의고사 머리글', '용접기능장 CBT' in clip and '57회' in clip, clip.split('\n')[0])
        check('점수 줄', '점 (' in clip and '문항 정답' in clip, clip.split('\n')[1])
        check('틀린 문항 수 일치', f"틀린 문항 {wrong_n}개" in clip, clip.split('\n')[1])
        check('문항 번호·문제 요약', f'1. [' in clip and '— ' in clip, '')
        check('내 답·정답', '내 답' in clip and '정답' in clip)
        check('요청 문장', '설명해 주세요' in clip)
        check('토스트 표시', page.locator('#toast.on').count() == 1 and '복사했습니다' in page.locator('#toast').inner_text(),
              page.locator('#toast').inner_text() if page.locator('#toast').count() else '없음')
        shot(page, 'v1-06-copied.png')
        print('  ── 복사된 내용 미리보기 ──')
        print('\n'.join('  | ' + l for l in clip.split('\n')[:6]))

        print('\nF. 저장')
        keys = page.evaluate('() => Object.keys(localStorage).sort()')
        check('localStorage 세 키', keys == ['cbt_history', 'cbt_last_wrong', 'cbt_wrong_ids'], str(keys))
        hist = page.evaluate('() => JSON.parse(localStorage.getItem("cbt_history"))')
        check('응시 기록 1건', len(hist) == 1 and hist[0]['total'] == 60, json.dumps(hist, ensure_ascii=False)[:120])
        wrong_ids = page.evaluate('() => Object.keys(JSON.parse(localStorage.getItem("cbt_wrong_ids"))).length')
        check('오답 노트에 쌓임', wrong_ids == wrong_n, f'{wrong_ids}/{wrong_n}')

        print('\nG. 앱 뒤로가기 (cbtBack)')
        check('결과에서 한 단계 뒤로', page.evaluate('() => cbtBack()') is True)
        page.wait_for_timeout(250)
        check('홈으로 돌아감', page.locator('[data-act="random"]').count() == 1)
        check('홈에서는 false (앱 종료)', page.evaluate('() => cbtBack()') is False)
        check('홈 판별 cbtIsHome', page.evaluate('() => window.cbtIsHome()') is True)
        # 회차 목록 → 뒤로 → 홈
        page.click('[data-act="open-rounds"]')
        page.wait_for_timeout(250)
        check('회차 목록 열림', page.locator('[data-act="start-round"]').count() == 21,
              str(page.locator('[data-act="start-round"]').count()))
        check('회차 목록은 홈 아님', page.evaluate('() => window.cbtIsHome()') is False)
        check('회차 목록에서 한 단계 뒤로 → true', page.evaluate('() => cbtBack()') is True)
        page.wait_for_timeout(250)
        check('회차 목록 → 홈', page.locator('[data-act="open-rounds"]').count() == 1)
        # 시험 중 → 뒤로 → 나가기 확인 모달 → 뒤로 → 모달 닫힘
        page.click('[data-act="random"]')
        page.wait_for_timeout(300)
        check('시험 중 뒤로 → true', page.evaluate('() => cbtBack()') is True)
        page.wait_for_timeout(200)
        check('나가기 확인 모달', page.locator('.modal').count() == 1)
        check('모달에서 뒤로 → true · 닫힘',
              page.evaluate('() => cbtBack()') is True and page.locator('.modal').count() == 0)
        check('모달 닫힌 뒤에도 시험 중', page.evaluate('() => view') == 'exam')
        page.click('[data-act="leave"]')
        page.wait_for_timeout(200)
        page.click('[data-act="leave-yes"]')
        page.wait_for_timeout(250)
        check('오답 노트 활성화', not page.locator('[data-act="wrong"]').is_disabled())
        page.locator('[data-act="wrong"]').click()
        page.wait_for_timeout(250)
        check('오답 노트 다시 풀기', page.evaluate('() => exam && exam.mode') == 'wrong', str(page.evaluate('() => exam && exam.mode')))
        check('오답 문항 수 일치', page.evaluate('() => exam.qs.length') == wrong_n, '')
        page.click('[data-act="leave"]')
        page.wait_for_timeout(200)
        page.click('[data-act="leave-yes"]')
        page.wait_for_timeout(250)

        print('\nH. 레이아웃 · 콘솔')
        page.click('[data-act="random"]')
        page.wait_for_timeout(300)
        check('랜덤 60문항', page.evaluate('() => exam.qs.length') == 60)
        rounds = page.evaluate('() => new Set(exam.qs.map(q => q.round)).size')
        check('랜덤은 여러 회차에서', rounds > 5, f'{rounds}개 회차')
        overflow = page.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
        check('가로 넘침 없음', overflow <= 1, f'{overflow}px')
        shot(page, 'v1-07-random-exam.png', full=False)
        check('콘솔 오류 없음', len(console_errors) == 0, ' / '.join(console_errors[:3]))

        print('\nI. download.html')
        page.goto(BASE + 'download.html', wait_until='load')
        page.wait_for_timeout(300)
        href = page.get_attribute('#apkBtn', 'href')
        check('APK 링크 경로', href.endswith('downloads/welding-cbt-v1.0.1.apk'), href)
        apk_url = href if href.startswith('http') else BASE + href.lstrip('./')
        resp = page.request.get(apk_url)
        check('APK 200 OK', resp.status == 200, str(resp.status))
        body = resp.body()
        check('APK 크기 4MB 이상', len(body) > 4 * 1024 * 1024, f'{len(body)/1048576:.1f}MB')
        check('APK zip 서명 블록', body[:2] == b'PK', body[:2].hex())
        check('웹 버튼 → ./', page.get_attribute('#webBtn', 'href') == './', page.get_attribute('#webBtn', 'href'))
        shot(page, 'v1-08-download.png')
        page.goto(BASE + 'privacy.html', wait_until='load')
        check('개인정보처리방침 열림', '개인정보처리방침' in page.content())

        browser.close()

    if httpd:
        httpd.shutdown()

    print(f'\n결과: {len(oks)} 통과 / {len(fails)} 실패')
    if fails:
        for f in fails:
            print('  ✗', f)
        sys.exit(1)


if __name__ == '__main__':
    main()
