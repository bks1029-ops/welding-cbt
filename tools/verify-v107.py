#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.0.7 검증 — 75-48 표준 기호·오타·ins-ndt 문구·하단 버전 · 틀린 문제 복습(학습실·그림 즉시) · 자동 저장 이어서 풀기.

검사 항목
 A. 데이터 — 75-48 보기① '볼록 필릿용접' · '블록 필릿' 0건 · 새 r75_48_q.png(1000px) · 학습실 매핑 규칙·커버리지
    · materials.js '용접 두께 6.4mm (69회 해설)' · APP_VERSION 1.0.7
 B. 홈 — 하단 v1.0.7 표기 · 진행 저장 없을 때 이어서 배너 없음 · 기존 홈 카드 유지
 C. 75회 48번 — 교체된 기호 그림(1000px) 표시 · 보기① '볼록 필릿용접'
 D. 자동 저장·이어서 풀기 — 48번까지 답하고 새로고침 → 홈 배너('75회 진행 중 · 48 / 60번') → 이어서 풀기로
    문항·답안·남은 시간 복원 / 회차 목록 재진입 모달(이어서/처음부터) / 제출 후 저장본 삭제
 E. 결과 화면 — '틀린 문제만 복습하기 (5문항)' 주 버튼(오답 3 · 미응답 2) · 기존 탭·복사 버튼 유지
 F. 복습 모드 — 1/N · 복습 배지 · 즉시 정오답 + 학습실 핵심 정리 + 그림 도해 바로 표시 · 그림 확대 ·
    학습실/그림 전체 보기 바로가기 · 원본 해설 접힘(펼치기·AI 질문) · 복습 완료 결과(맞춘/남은) · 남은 오답만 다시 복습 ·
    원래 회차 기록·오답 노트 보존 · 75-48 복습 화면은 용접기호(sym) 주제·des-sym.png
 G. 복습 이어서 풀기 — 복습 중 나가기 → 홈 배너 → 새로고침 후에도 유지 → 이어서 복습 / 처음부터 복습/버리기
 H. 틀린 것만 복습 진입(기록 재진입) — 회차 기록 모달의 '이 회차 틀린 것만 복습하기' · 틀린 문항 목록 화면 버튼
 I. 매핑 없는 문항(74-01) — 원본 해설 자동 펼침(빈 화면 금지) · 만점 결과는 '만점! 복습할 오답이 없어요'
 J. ins-ndt 도해 — '용접 두께 6.4mm (69회 해설)' 표시(스크린샷)
 K. 회귀 — 즉시 정오답 피드백 기본 ON · 학습실 30 · 그림 29장·OX 96 · 390/360 가로 넘침 0 · 콘솔 오류 0
 L. download.html — v1.0.7 APK 링크 200 · 8MB 이상
 M. 약점 집중 복습 — 3회차+ 누적 토픽 랭킹(오답·오답률)·구버전 lastAnswers 호환·집중 복습 버튼·토픽별 복습 진입·3회차 미만 진행 표시

실행: python3 tools/verify-v107.py [--live]
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8817
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.normpath(os.path.join(ROOT, "..", "..", "downloads", "welding-cbt-v107"))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'
fails, oks = [], []


def check(name, cond, detail=''):
    if cond:
        oks.append(name)
        print(f'  ok   {name}' + (f' — {detail}' if detail else ''))
    else:
        fails.append(name + (f' — {detail}' if detail else ''))
        print(f'  FAIL {name}' + (f' — {detail}' if detail else ''))


def shot(page, name, full=False):
    os.makedirs(SHOTS, exist_ok=True)
    try:
        page.screenshot(path=os.path.join(SHOTS, name), full_page=full)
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
        page.evaluate('() => { localStorage.clear(); sessionStorage.clear(); }')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)

        # ── A. 데이터 ───────────────────────────────────────────
        print('\nA. 데이터')
        q48 = page.evaluate('() => CBT_DATA.questions.find(q => q.id === "75-48")')
        check('75-48 보기① "볼록 필릿용접"', q48['choices'][0]['t'] == '볼록 필릿용접', q48['choices'][0]['t'])
        check('75-48 정답 ② 오목 필릿용접 유지', q48['ans'] == 2 and q48['choices'][1]['t'] == '오목 필릿용접')
        block = page.evaluate('() => CBT_DATA.questions.filter(q => JSON.stringify(q).includes("블록 필릿") || JSON.stringify(q).includes("블록필릿")).length')
        check('"블록 필릿" 오타 전 문항 0건', block == 0, f'{block}건')
        fig_ok = page.evaluate('''async () => {
            const q = CBT_DATA.questions.find(q => q.id === "75-48");
            return new Promise(res => { const im = new Image(); im.onload = () => res([im.naturalWidth, im.naturalHeight, q.fig.slice(0, 22)]); im.onerror = () => res([0, 0, "err"]); im.src = q.fig; });
        }''')
        check('75-48 그림 내장 · 새 벡터 도해(1000×757)', fig_ok[0] == 1000 and fig_ok[1] == 757 and fig_ok[2].startswith('data:image/png'), str(fig_ok))
        try:
            from PIL import Image
            im = Image.open(os.path.join(ROOT, 'fig', 'r75_48_q.png'))
            check('fig/r75_48_q.png 파일 1000×757', im.size == (1000, 757), str(im.size))
            inim = Image.open(os.path.join(ROOT, 'assets', 'materials', 'ins-ndt.png'))
            check('assets/materials/ins-ndt.png 2000px', inim.size[0] == 2000, str(inim.size))
        except Exception as e:  # noqa: BLE001
            check('그림 파일 확인', False, str(e)[:80])
        check('앱 버전 상수 1.0.7', page.evaluate('() => APP_VERSION') == '1.0.7', str(page.evaluate('() => APP_VERSION')))
        mr = page.evaluate('() => [SD.mapRules.length, SD.mapGlobal.length]')
        check('학습실 주제 매핑 규칙 로드(31+31)', mr == [31, 31], str(mr))
        cov = page.evaluate('''() => { let m = 0; CBT_DATA.questions.forEach(q => { if (studyForQuestion(q)) m++; }); return m; }''')
        check('문항→학습실 주제 매핑 1,847/1,853', cov == 1847, f'{cov}/1853')
        m1 = page.evaluate('''() => ["75-48","69-42","74-01","78-01","57-01"].map(id => { const t = studyForQuestion(BY_ID.get(id)); return t ? t.id : null; })''')
        check('대표 매핑 — 75-48=sym · 69-42=ndt · 74-01=null', m1[0] == 'sym' and m1[1] == 'ndt' and m1[2] is None, str(m1))
        mtxt = page.evaluate('() => (MT.topics.find(t => t.id === "ndt").lines || []).join(" ")')
        check('materials.js ndt — "용접 두께 6.4mm 이상 … (69회 해설)"', '용접 두께 6.4mm 이상' in mtxt and '69회 해설' in mtxt and '두께 6.4mm 이상에서 잘 됩니다(원문 기준)' not in mtxt)

        # ── B. 홈 ───────────────────────────────────────────────
        print('\nB. 홈')
        check('홈 진입 · 진행 저장 없음(배너 없음)', page.evaluate('() => view') == 'home'
              and page.locator('.resume-card').count() == 0)
        ver = page.locator('#appVer')
        check('하단 버전 표기 v1.0.7', ver.count() == 1 and 'v1.0.7' in ver.inner_text())
        page.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
        page.wait_for_timeout(200)
        shot(page, '01-home-version.png')
        page.evaluate('() => window.scrollTo(0, 0)')
        page.wait_for_timeout(150)
        check('기존 홈 모드 버튼 3개 유지', page.locator('[data-act="open-rounds"], [data-act="random"], [data-act="wrong"]').count() == 3)
        w0 = page.locator('#weakCard')
        check('홈 약점 카드 — 기록 없으면 0/3회 잠금 안내', w0.count() == 1 and w0.get_attribute('data-weak') == 'locked'
              and '0 / 3회' in w0.inner_text() and '3회차 이상' in w0.inner_text(), w0.inner_text().replace('\n', ' ')[:80])

        # ── C. 75회 48번 ────────────────────────────────────────
        print('\nC. 75회 48번 — 표준 기호·볼록 필릿용접')
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='75회').first.click()
        page.wait_for_timeout(350)
        check('75회 시험 진입', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.round') == 75
              and page.evaluate('() => exam.qs.length') == 60)
        page.locator('[data-act="omr"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="omr-jump"]').nth(47).click()
        page.wait_for_timeout(300)
        check('48번(75-48)으로 이동', page.evaluate('() => exam.qs[exam.i].id') == '75-48')
        fw = page.evaluate('() => { const im = document.querySelector(".qfig img"); return im ? im.naturalWidth : 0; }')
        check('75-48 새 그림 표시(1000px)', fw == 1000, str(fw))
        ch = page.locator('.opt .opt-t').all_inner_texts()
        check('보기 ① 볼록 필릿용접 표시', ch[0] == '볼록 필릿용접' and '블록' not in ''.join(ch), str(ch[:2]))
        shot(page, '02-q75-48-figure.png')
        # ①(오답) 선택 — 자동 저장
        page.locator('[data-act="pick"]').nth(0).click()
        page.wait_for_timeout(1250)

        # ── D. 자동 저장 · 이어서 풀기 ───────────────────────────
        print('\nD. 자동 저장 · 이어서 풀기')
        sv = page.evaluate('() => JSON.parse(localStorage.getItem("cbt_session") || "null")')
        check('localStorage cbt_session 자동 저장', bool(sv) and sv.get('mode') == 'round' and sv.get('round') == 75
              and len(sv.get('ids', [])) == 60 and sv.get('i') == 47 and sv.get('ans', [None] * 60)[47] == 1
              and sv.get('left', 0) > 0 and sv.get('savedAt', 0) > 0, str({k: sv.get(k) for k in ('round', 'i', 'left', 'savedAt')}) if sv else 'none')
        saved_left = sv['left']
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(450)
        rb = page.locator('#resumeExam')
        rbt = rb.inner_text().replace('\n', ' ') if rb.count() else ''
        check('새로고침 → 홈 · 자동 진입 안 함', page.evaluate('() => view') == 'home')
        check('홈 상단 이어서 풀기 배너 — 75회 진행 중 · 48 / 60번', rb.count() == 1 and '75회 진행 중' in rbt
              and '48 / 60번' in rbt and '답변 1개' in rbt and '이어서 풀기' in rbt and '버리기(처음부터)' in rbt, rbt[:120])
        shot(page, '04-resume-banner.png')
        # 회차 목록에서 같은 회차 → 이어서/처음부터 모달
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        row75 = page.locator('[data-act="start-round"]').filter(has_text='75회').first
        check('회차 목록 75회 줄에 진행 중 표시', '진행 중' in row75.inner_text())
        row75.click()
        page.wait_for_timeout(250)
        md = page.locator('.modal')
        mdt = md.inner_text().replace('\n', ' ') if md.count() else ''
        check('회차 재진입 모달 — 이어서 풀기 / 처음부터 풀기', md.count() == 1 and '75회 진행 중' in mdt
              and page.locator('.modal [data-act="resume-exam"]').count() == 1
              and page.locator('.modal [data-act="round-full"]').count() == 1, mdt[:110])
        shot(page, '05-round-resume-modal.png')
        page.locator('.modal [data-act="resume-exam"]').click()
        page.wait_for_timeout(450)
        check('이어서 풀기 — 48번·선택 답안·남은 시간 복원', page.evaluate('() => view') == 'exam'
              and page.evaluate('() => exam.i') == 47 and page.evaluate('() => exam.qs[exam.i].id') == '75-48'
              and page.evaluate('() => exam.ans[47]') == 1 and 0 < page.evaluate('() => exam.left') <= saved_left,
              f"i={page.evaluate('() => exam.i')} left={page.evaluate('() => exam.left')} saved={saved_left}")
        check('복원된 48번 — 내 선택 ① 표시 유지', 'sel' in (page.locator('[data-act="pick"]').nth(0).get_attribute('class') or '')
              and 'wrongpick' in (page.locator('[data-act="pick"]').nth(0).get_attribute('class') or ''))

        # 제출용으로 답안 구성: 정답 다 채우고 75-01·75-02·75-48 오답, 75-10·75-11 미응답
        page.evaluate('''() => {
            exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; });
            const w = (i) => { const q = exam.qs[i]; exam.ans[i] = (q.ans % 4) + 1; };
            w(0); w(1); exam.ans[47] = 1; exam.ans[9] = null; exam.ans[10] = null;
            saveSession(); render();
        }''')
        page.wait_for_timeout(200)
        page.locator('.bottombar [data-act="submit"]').click()
        page.wait_for_timeout(200)
        check('제출 확인 모달 — 미응답 2문항 안내', page.locator('.modal').count() == 1 and '미응답 2문항' in page.locator('.modal').inner_text(),
              page.locator('.modal h3').inner_text() if page.locator('.modal').count() else '')
        page.locator('[data-act="do-submit"]').click()
        page.wait_for_timeout(400)
        res = page.evaluate('() => ({ view, total: result.total, correct: result.correct, score: result.score, wrong: result.items.filter(x => !x.ok).length, un: result.items.filter(x => !x.ok && x.my == null).length })')
        check('제출 후 결과 화면 · 채점(오답 3 + 미응답 2 = 5)', res['view'] == 'result' and res['correct'] == 55 and res['wrong'] == 5 and res['un'] == 2, str(res))
        check('최종 제출 후 진행 저장본 자동 삭제', page.evaluate('() => localStorage.getItem("cbt_session")') is None)
        hist0 = page.evaluate('() => { const h = history(); return [h.length, h[h.length - 1].mode, h[h.length - 1].round, h[h.length - 1].score, (h[h.length - 1].wrongIds || []).length]; }')
        check('회차 기록 저장(1건 · 91.7점 · 오답 5)', hist0 == [1, 'round', 75, 91.7, 5], str(hist0))
        wrong0 = page.evaluate('() => Object.keys(JSON.parse(localStorage.getItem("cbt_wrong_ids") || "{}")).length')
        check('오답 노트 5문항 누적', wrong0 == 5, str(wrong0))

        # ── E. 결과 화면 복습 버튼 ───────────────────────────────
        print('\nE. 결과 화면 — 틀린 문제만 복습하기')
        cta = page.locator('.rvgo')
        ctat = cta.inner_text().replace('\n', ' ') if cta.count() else ''
        check('주 버튼 "틀린 문제만 복습하기 (5문항)"', cta.count() == 1 and page.locator('.rvgo [data-act], [data-act="review-start"]').count() == 1
              and '틀린 문제만 복습하기 (5문항)' in ctat, ctat[:100])
        check('오답 3 · 미응답 2 짧게 표시', '오답 3 · 미응답 2' in ctat, ctat)
        check('기존 틀린 문제만 보기/전체 보기 탭 유지', page.locator('[data-act="tab"]').count() == 2)
        check('기존 틀린 문제 복사하기 유지', page.locator('[data-act="copy-wrong"]').count() == 1)
        page.evaluate('() => window.scrollTo(0, 0)')
        page.wait_for_timeout(150)
        shot(page, '06-result-review-cta.png')

        # ── F. 복습 모드 ────────────────────────────────────────
        print('\nF. 복습 모드 — 학습실·그림 즉시 표시')
        page.locator('[data-act="review-start"]').click()
        page.wait_for_timeout(350)
        rv0 = page.evaluate('() => ({ view, n: rve && rve.ids.length, ids: rve && rve.ids, i: rve && rve.i })')
        check('복습 모드 진입 — 틀린 5문항(오답+미응답)만', rv0['view'] == 'rv' and rv0['n'] == 5
              and rv0['ids'] == ['75-01', '75-02', '75-10', '75-11', '75-48'], str(rv0))
        check('1 / 5 표시 · 복습 배지', '1 / 5' in page.locator('.pageno').inner_text().replace('\n', ' ')
              and page.locator('.rvflag').inner_text() == '복습' and page.locator('.rvbadge').count() >= 2)
        check('선택 전에는 학습실·해설 접힘 안내', page.locator('.rvwait').count() == 1 and page.locator('.rvstudy').count() == 0
              and page.locator('#rvExp').count() == 0)
        qfirst = page.evaluate('() => BY_ID.get(rve.ids[0])')
        wrong_idx = 0 if qfirst['ans'] != 1 else 1
        page.locator('[data-act="rv-pick"]').nth(wrong_idx).click()
        page.wait_for_timeout(350)
        check('즉시 오답 — 빨간 테두리·오답이에요·정답 초록', page.locator('#rvOpts .wrongpick .ngmark').count() == 1
              and page.locator('#rvOpts .wrongpick .ngmark').inner_text() == '오답이에요'
              and page.locator('#rvOpts .opt.ans .ansmark').count() == 1
              and '오답이에요' in page.locator('.rvfb .solres').inner_text()
              and '정답은' in page.locator('.rvfb .solres').inner_text(), page.locator('.rvfb .solres').inner_text())
        st = page.evaluate('''() => { const s = document.querySelector(".rvstudy"); return s ? { topic: s.dataset.rvtopic, mat: s.dataset.mat, t: s.querySelector(".rvstudy-t").innerText, pts: s.querySelectorAll(".pt").length, traps: s.querySelectorAll(".traps li").length } : null; }''')
        check('학습실 핵심 정리 바로 표시(주제·포인트·함정)', bool(st) and st['topic'] == page.evaluate('(id) => studyForQuestion(BY_ID.get(id)).id', qfirst['id'])
              and st['pts'] >= 2 and st['traps'] >= 1, str(st))
        figr = page.evaluate('() => { const im = document.querySelector(".rvstudy .rvfig img"); return im ? [im.getAttribute("src"), im.naturalWidth] : null; }')
        check('그림으로 이해하기 도해 바로 표시', bool(figr) and figr[0].startswith('assets/materials/') and figr[1] >= 1900, str(figr))
        check('원본 해설은 기본 접힘(원본 해설 보기)', page.evaluate('() => document.getElementById("rvExp").open') is False
              and page.locator('#rvExp summary').inner_text() == '원본 해설 보기' and not page.locator('#rvExp .sol-exp').is_visible())
        check('원본 해설 안 AI 질문 복사 버튼 유지', page.locator('#rvExp .aibtn').count() == 1)
        check('학습실·그림 전체 보기 바로가기 버튼', page.locator('[data-act="rv-study"]').count() == 1 and page.locator('[data-act="rv-mat"]').count() == 1)
        page.evaluate('() => document.getElementById("rvFb").scrollIntoView({block: "start"})')
        page.wait_for_timeout(250)
        shot(page, '07-review-feedback-study.png')
        # 원본 해설 펼치기
        page.locator('#rvExp summary').click()
        page.wait_for_timeout(200)
        check('원본 해설 펼치면 exp 전문 표시', page.evaluate('() => document.getElementById("rvExp").open') is True
              and page.locator('#rvExp .sol-exp').inner_text() == qfirst['exp'])
        shot(page, '08-review-original-exp-open.png')
        page.locator('#rvExp summary').click()
        page.wait_for_timeout(150)
        # 그림 확대(라이트박스)
        page.locator('.rvfig').scroll_into_view_if_needed()
        page.locator('.rvfig').click()
        page.wait_for_timeout(250)
        check('도해 탭 → 확대 보기(라이트박스)', page.locator('.zoomveil').count() == 1 and page.locator('.zoom-stage img').count() == 1)
        shot(page, '09-review-lightbox.png')
        page.locator('.zoom-close').click()
        page.wait_for_timeout(200)
        # 학습실 전체 보기 → 뒤로
        page.locator('[data-act="rv-study"]').click()
        page.wait_for_timeout(300)
        check('학습실 전체 보기 이동', page.evaluate('() => view') == 'studyDetail'
              and page.evaluate('() => studyId') == st['topic'] and page.locator('.topbar .back').get_attribute('data-act') == 'rv-study-back')
        page.locator('.topbar .back').click()
        page.wait_for_timeout(250)
        check('학습실에서 뒤로 → 복습 화면 유지', page.evaluate('() => view') == 'rv' and page.evaluate('() => rve.i') == 0
              and page.locator('#rvFb').count() == 1)
        # 그림 전체 보기 → 뒤로
        page.locator('[data-act="rv-mat"]').click()
        page.wait_for_timeout(300)
        check('그림 전체 보기 이동', page.evaluate('() => view') == 'materials'
              and page.locator('.mat-card[data-mat="' + str(st['mat']) + '"]').count() == 1)
        page.locator('[data-act="mat-back"]').click()
        page.wait_for_timeout(250)
        check('그림에서 뒤로 → 복습 화면', page.evaluate('() => view') == 'rv')
        # 다음 → 정답 선택
        page.locator('[data-act="rv-next"]').click()
        page.wait_for_timeout(300)
        check('다음 문항 2 / 5', '2 / 5' in page.locator('.pageno').inner_text().replace('\n', ' '))
        q2 = page.evaluate('() => BY_ID.get(rve.ids[1])')
        page.locator('[data-act="rv-pick"]').nth(q2['ans'] - 1).click()
        page.wait_for_timeout(300)
        check('정답 선택 — 정답이에요 배지·초록 강조', page.locator('#rvOpts .opt.ans .ansmark').inner_text() == '정답이에요'
              and '정답이에요' in page.locator('.rvfb .solres').inner_text() and page.locator('#rvOpts .wrongpick').count() == 0)
        check('정답이어도 학습실·그림 그대로 표시', page.locator('.rvstudy').count() == 1 and page.locator('.rvstudy .rvfig img').count() == 1
              and page.evaluate('() => document.getElementById("rvExp").open') is False)
        page.locator('[data-act="rv-prev"]').click()
        page.wait_for_timeout(250)
        check('이전 문항 1 / 5 복귀(이전 선택 유지)', '1 / 5' in page.locator('.pageno').inner_text().replace('\n', ' ')
              and page.locator('#rvOpts .wrongpick').count() == 1)
        # 3번(미응답 75-10)에서 일부러 오답, 4번(75-11)은 정답, 5번(75-48)은 정답
        page.locator('[data-act="rv-next"]').click(); page.wait_for_timeout(200)
        page.locator('[data-act="rv-next"]').click(); page.wait_for_timeout(250)
        q3 = page.evaluate('() => BY_ID.get(rve.ids[2])')
        page.locator('[data-act="rv-pick"]').nth((q3['ans'] % 4)).click() if (q3['ans'] % 4) + 1 != q3['ans'] else page.locator('[data-act="rv-pick"]').nth(0).click()
        page.wait_for_timeout(250)
        check('미응답 문항도 복습에 포함(3 / 5)', '3 / 5' in page.locator('.pageno').inner_text().replace('\n', ' '))
        page.locator('[data-act="rv-next"]').click(); page.wait_for_timeout(250)
        q4 = page.evaluate('() => BY_ID.get(rve.ids[3])')
        page.locator('[data-act="rv-pick"]').nth(q4['ans'] - 1).click(); page.wait_for_timeout(250)
        page.locator('[data-act="rv-next"]').click(); page.wait_for_timeout(300)
        check('마지막 5 / 5 — 다음 대신 복습 완료 버튼', '5 / 5' in page.locator('.pageno').inner_text().replace('\n', ' ')
              and page.locator('[data-act="rv-finish"]').count() == 1 and page.locator('[data-act="rv-next"]').count() == 0)
        check('75-48 복습 화면 — 새 기호 그림 1000px', page.evaluate('() => rve.ids[rve.i]') == '75-48'
              and page.evaluate('() => { const im = document.querySelector("#rvArea .qfig img"); return im ? im.naturalWidth : 0; }') == 1000)
        q5 = page.evaluate('() => BY_ID.get(rve.ids[4])')
        page.locator('[data-act="rv-pick"]').nth(q5['ans'] - 1).click()
        page.wait_for_timeout(350)
        st5 = page.evaluate('''() => { const s = document.querySelector(".rvstudy"); const im = s && s.querySelector(".rvfig img");
            return s ? { topic: s.dataset.rvtopic, t: s.querySelector(".rvstudy-t").innerText, img: im ? im.getAttribute("src") : null, nw: im ? im.naturalWidth : 0 } : null; }''')
        check('75-48 → 학습실 용접기호(sym) + des-sym.png 표시', bool(st5) and st5['topic'] == 'sym'
              and st5['img'] == 'assets/materials/des-sym.png' and st5['nw'] >= 1900 and '기호' in st5['t'], str(st5))
        check('75-48 원본 해설 기본 접힘', page.evaluate('() => document.getElementById("rvExp").open') is False)
        page.evaluate('() => document.getElementById("rvFb").scrollIntoView({block: "start"})')
        page.wait_for_timeout(250)
        shot(page, '10-review-75-48-study-sym.png')
        # 복습 완료
        hist_before = page.evaluate('() => JSON.stringify(history())')
        wrong_before = page.evaluate('() => localStorage.getItem("cbt_wrong_ids")')
        page.locator('[data-act="rv-finish"]').click()
        page.wait_for_timeout(350)
        rr = page.evaluate('() => ({ view, ok: rvRes.ok, total: rvRes.total, wrong: rvRes.wrongIds })')
        check('복습 결과 — 5문항 중 3문항 맞춤 · 남은 2문항', rr['view'] == 'rvResult' and rr['ok'] == 3 and rr['total'] == 5
              and rr['wrong'] == ['75-01', '75-10'], str(rr))
        rrt = page.locator('.rvresult').inner_text().replace('\n', ' ')
        check('복습 결과 문구 — 처음 틀렸던 5문항 중 3문항 · 아직 2문항', '처음 틀렸던 5문항' in rrt and '3문항' in rrt and '아직 틀린 문항은 2문항' in rrt, rrt[:130])
        check('"남은 오답만 다시 복습 (2)" 버튼', page.locator('[data-act="rv-again"]').count() == 1
              and '남은 오답만 다시 복습 (2)' in page.locator('[data-act="rv-again"]').inner_text())
        shot(page, '11-review-result.png')
        check('복습 완료 후 진행 저장 삭제', page.evaluate('() => localStorage.getItem("cbt_review")') is None)
        check('원래 회차 시험 기록 보존(덮어쓰지 않음)',
              page.evaluate('() => JSON.stringify(history())') == hist_before
              and page.evaluate('() => localStorage.getItem("cbt_wrong_ids")') == wrong_before
              and page.evaluate('() => history().length') == 1 and page.evaluate('() => history()[0].score') == 91.7)
        # 남은 오답만 다시 복습
        page.locator('[data-act="rv-again"]').click()
        page.wait_for_timeout(350)
        check('남은 오답만 다시 복습 — 2문항', page.evaluate('() => view') == 'rv' and page.evaluate('() => rve.ids') == ['75-01', '75-10']
              and '1 / 2' in page.locator('.pageno').inner_text().replace('\n', ' '))
        for k in range(2):
            qk = page.evaluate('() => BY_ID.get(rve.ids[rve.i])')
            page.locator('[data-act="rv-pick"]').nth(qk['ans'] - 1).click()
            page.wait_for_timeout(200)
            if k == 0:
                page.locator('[data-act="rv-next"]').click()
                page.wait_for_timeout(200)
        page.locator('[data-act="rv-finish"]').click()
        page.wait_for_timeout(350)
        check('두 번째 복습 완료 — 2 / 2 모두 맞힘 · 만점 안내', page.evaluate('() => view') == 'rvResult'
              and page.evaluate('() => rvRes.ok === rvRes.total && rvRes.total === 2') and page.locator('.perfect').count() == 1)
        shot(page, '12-review-complete.png')
        page.locator('[data-act="back-rounds"]').click()
        page.wait_for_timeout(250)
        check('복습 완료 후 회차 목록으로', page.evaluate('() => view') == 'rounds')
        page.locator('[data-act="home"]').first.click()
        page.wait_for_timeout(250)
        check('복습 완료 후 홈에 이어서 배너 없음', page.evaluate('() => view') == 'home' and page.locator('.resume-card').count() == 0)

        # ── H. 기록 재진입 → 복습 / 복습 이어서 풀기 ─────────────
        print('\nH. 회차 기록 재진입 · 복습 이어서 풀기')
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='75회').first.click()
        page.wait_for_timeout(250)
        mdbtns = page.locator('.modal button').all_inner_texts()
        check('회차 기록 모달 — 틀린 문항만 보기 · 이 회차 틀린 것만 복습하기', mdbtns == ['틀린 문항만 보기', '이 회차 틀린 것만 복습하기', '전체 60문항 풀기', '닫기'], str(mdbtns))
        shot(page, '13-round-record-modal.png')
        page.locator('.modal [data-act="round-wrong"]').click()
        page.wait_for_timeout(300)
        check('틀린 문항만 보기(기존) 유지 · 복습 진입 버튼', page.evaluate('() => view') == 'review'
              and page.locator('[data-act="round-retry"]').count() == 1
              and page.locator('.rvgo[data-act="round-review"]').count() == 1
              and '이 회차 틀린 것만 복습하기 (5문항)' in page.locator('.rvgo[data-act="round-review"]').inner_text())
        page.evaluate('() => cbtBack()')
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='75회').first.click()
        page.wait_for_timeout(250)
        page.locator('.modal [data-act="round-review"]').click()
        page.wait_for_timeout(350)
        check('기록에서 이 회차 틀린 것만 복습하기 → 복습 모드', page.evaluate('() => view') == 'rv'
              and page.evaluate('() => rve.ids.length') == 5 and page.evaluate('() => rve.round') == 75)
        qa = page.evaluate('() => BY_ID.get(rve.ids[0])')
        page.locator('[data-act="rv-pick"]').nth(qa['ans'] - 1).click()
        page.wait_for_timeout(250)
        page.locator('[data-act="rv-next"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(300)
        rvb = page.locator('#resumeReview')
        rvbt = rvb.inner_text().replace('\n', ' ') if rvb.count() else ''
        check('복습 중 나가기 → 홈 복습 이어서 배너', page.evaluate('() => view') == 'home' and rvb.count() == 1
              and '복습 진행 중' in rvbt and '2 / 5번' in rvbt and '이어서 복습하기' in rvbt, rvbt[:110])
        shot(page, '14-review-resume-banner.png')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)
        check('새로고침 후 복습 배너 유지 · 시험 배너 없음', page.evaluate('() => view') == 'home'
              and page.locator('#resumeReview').count() == 1 and page.locator('#resumeExam').count() == 0)
        page.locator('[data-act="resume-review"]').click()
        page.wait_for_timeout(350)
        check('이어서 복습하기 — 2번 문항·답안 복원', page.evaluate('() => view') == 'rv' and page.evaluate('() => rve.i') == 1
              and page.evaluate('() => rve.ans[0]') == qa['ans'])
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='75회').first.click()
        page.wait_for_timeout(250)
        page.locator('.modal [data-act="round-review"]').click()
        page.wait_for_timeout(250)
        rm = page.locator('.modal')
        check('복습 진행 중 재진입 — 이어서 / 처음부터 복습 모달', rm.count() == 1 and '복습하던 기록이 있어요' in rm.inner_text()
              and page.locator('.modal [data-act="resume-review"]').count() == 1 and page.locator('.modal [data-act="review-fresh"]').count() == 1)
        page.locator('.modal [data-act="review-fresh"]').click()
        page.wait_for_timeout(300)
        check('처음부터 복습하기 — 1 / 5 · 답안 초기화', page.evaluate('() => view') == 'rv'
              and page.evaluate('() => rve.i') == 0 and page.evaluate('() => rve.ans.every(a => a === null)'))
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="discard-review"]').click()
        page.wait_for_timeout(200)
        check('복습 배너 버리기 확인 모달', page.locator('.modal').count() == 1 and page.locator('.modal [data-act="discard-review-yes"]').count() == 1)
        page.locator('.modal [data-act="discard-review-yes"]').click()
        page.wait_for_timeout(250)
        check('버리기 후 복습 배너·저장 삭제', page.evaluate('() => view') == 'home' and page.locator('.resume-card').count() == 0
              and page.evaluate('() => localStorage.getItem("cbt_review")') is None)

        # ── I. 매핑 없는 문항(74-01) · 만점 결과 ────────────────
        print('\nI. 매핑 없는 문항 — 원본 해설 자동 · 만점 결과')
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='78회').first.click()
        page.wait_for_timeout(300)
        page.evaluate('''() => {
            exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; });
            exam.ans[0] = (exam.qs[0].ans % 4) + 1; saveSession(); render();
        }''')
        page.wait_for_timeout(150)
        page.locator('.bottombar [data-act="submit"]').click(); page.wait_for_timeout(150)
        page.locator('[data-act="do-submit"]').click(); page.wait_for_timeout(350)
        page.evaluate('() => cbtBack()'); page.wait_for_timeout(200)
        page.locator('[data-act="open-rounds"]').click(); page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='74회').first.click(); page.wait_for_timeout(300)
        page.evaluate('''() => {
            exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; });
            exam.ans[0] = (exam.qs[0].ans % 4) + 1; saveSession(); render();
        }''')
        page.wait_for_timeout(150)
        page.locator('.bottombar [data-act="submit"]').click(); page.wait_for_timeout(150)
        page.locator('[data-act="do-submit"]').click(); page.wait_for_timeout(350)
        check('74회 결과 — 틀린 문제만 복습하기 (1문항)', page.evaluate('() => view') == 'result' and page.locator('.rvgo [data-act], [data-act="review-start"]').count() == 1
              and '틀린 문제만 복습하기 (1문항)' in page.locator('.rvgo').inner_text())
        page.locator('[data-act="review-start"]').click(); page.wait_for_timeout(300)
        check('74-01은 학습실 매핑이 없어 원본 해설 자동 펼침', page.evaluate('() => rve.ids') == ['74-01']
              and page.evaluate('() => studyForQuestion(BY_ID.get("74-01"))') is None)
        q74 = page.evaluate('() => BY_ID.get(rve.ids[0])')
        page.locator('[data-act="rv-pick"]').nth(0 if q74['ans'] != 1 else 1).click()
        page.wait_for_timeout(300)
        check('매핑 없음 — 학습실 없이 원본 해설 open 표시(빈 화면 아님)', page.locator('.rvstudy').count() == 0
              and page.evaluate('() => document.getElementById("rvExp").open') is True
              and page.locator('#rvExp .sol-exp').inner_text() == q74['exp'] and page.locator('.rvnomatch').count() == 1
              and page.locator('#rvExp .aibtn').count() == 1)
        shot(page, '15-review-nomatch-autoexp.png')
        page.locator('[data-act="rv-finish"]').click(); page.wait_for_timeout(250)
        page.locator('[data-act="home"]').first.click(); page.wait_for_timeout(250)

        # 만점 결과 — 복습할 오답 없음 안내 (78회 전부 정답으로)
        page.locator('[data-act="start-round"]').count()
        page.evaluate('() => { startRound(D.rounds.find(r => r.round === 78)); }')
        page.wait_for_timeout(300)
        page.evaluate('''() => { exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; }); clearSession(); }''')
        page.evaluate('''() => { exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; }); saveSession(); }''')
        page.locator('.bottombar [data-act="submit"]').click(); page.wait_for_timeout(150)
        page.locator('[data-act="do-submit"]').click(); page.wait_for_timeout(350)
        check('만점 결과 — "만점! 복습할 오답이 없어요" 표시 · 복습 버튼 없음', page.locator('#rvNone').count() == 1
              and '만점! 복습할 오답이 없어요' in page.locator('#rvNone').inner_text()
              and page.locator('[data-act="review-start"]').count() == 0)
        page.evaluate('() => cbtBack()'); page.wait_for_timeout(250)
        check('만점 제출 후 홈에 이어서 배너 없음', page.evaluate('() => view') == 'home' and page.locator('.resume-card').count() == 0)

        # ── J. ins-ndt 도해 ────────────────────────────────────
        print('\nJ. ins-ndt 도해 — 용접 두께 6.4mm')
        page.locator('.mat-entry').click()
        page.wait_for_timeout(400)
        page.locator('[data-act="mat-filter"][data-g="검사"]').click()
        page.wait_for_timeout(300)
        card = page.locator('.mat-card').filter(has_text='비파괴검사').first
        card.scroll_into_view_if_needed()
        page.wait_for_timeout(250)
        ndt_img = card.locator('.mat-fig img')
        check('ins-ndt 도해 이미지 2000px 로드', ndt_img.count() == 1 and page.evaluate('() => document.querySelectorAll(".mat-card img")[0] && true'))
        nw = card.locator('.mat-fig img').evaluate('(im) => [im.getAttribute("src"), im.naturalWidth]')
        check('ins-ndt.png · 2000px', nw[0] == 'assets/materials/ins-ndt.png' and nw[1] == 2000, str(nw))
        shot(page, '03-ins-ndt-diagram.png')
        page.locator('[data-act="mat-back"]').click()
        page.wait_for_timeout(250)

        # ── K. 회귀 ─────────────────────────────────────────────
        print('\nK. 회귀 — 기존 기능')
        check('학습실 30주제 · 그림 29장 · OX 96 유지', page.evaluate('() => [SD.topics.length, MT.topics.length, MT.quiz.length]') == [30, 29, 96],
              str(page.evaluate('() => [SD.topics.length, MT.topics.length, MT.quiz.length]')))
        # 즉시 정오답 피드백 기본 ON 회귀
        page.evaluate('() => { localStorage.removeItem("cbt_exam_auto"); }')
        page.locator('[data-act="open-rounds"]').click(); page.wait_for_timeout(200)
        page.locator('[data-act="start-round"]').filter(has_text='57회').first.click(); page.wait_for_timeout(300)
        check('시험 즉시 정오답 토글 기본 ON', page.locator('.autotog').get_attribute('aria-pressed') == 'true'
              and page.locator('#solBody').is_hidden())
        a0 = page.evaluate('() => exam.qs[0].ans')
        page.locator('[data-act="pick"]').nth(0 if a0 != 1 else 1).click(); page.wait_for_timeout(250)
        check('오답 선택 즉시 해설·오답이에요·정답 초록(기존 회귀)', page.locator('#solBody').is_visible()
              and page.locator('#opts .wrongpick .ngmark').count() == 1
              and page.locator('#opts .opt.ans .ansmark').count() == 1
              and '오답이에요' in page.locator('.solres').inner_text())
        # 나가기는 저장본 삭제
        page.locator('[data-act="leave"]').click(); page.wait_for_timeout(150)
        page.locator('[data-act="leave-yes"]').click(); page.wait_for_timeout(250)
        check('시험 나가기 → 진행 저장 삭제 · 홈', page.evaluate('() => view') == 'home'
              and page.evaluate('() => localStorage.getItem("cbt_session")') is None and page.locator('.resume-card').count() == 0)

        # 가로 넘침(360/390) — 홈·결과·복습
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.wait_for_timeout(120)
            ov = overflow(page)
            check(f'{w}px 홈 가로 넘침 0', ov <= 0, f'{ov}px')
        page.set_viewport_size({'width': 390, 'height': 844})
        page.wait_for_timeout(120)
        check('콘솔 오류 0', not errs, str(errs[:2]))

        # ── M. 약점 집중 복습 (3회차+ 누적 분석) ────────────────
        print('\nM. 약점 집중 복습 — 3회차+ 누적 분석')
        page.goto(BASE, wait_until='networkidle')
        page.wait_for_timeout(300)
        # 1회차 기록만: 진행 표시 + 지금까지 틀린 문제 복습하기
        page.evaluate("""() => {
            localStorage.removeItem('cbt_session'); localStorage.removeItem('cbt_review');
            const r75 = CBT_DATA.questions.filter(q => q.round === 75);
            const la = {}; r75.forEach(q => { la[q.id] = q.ans; });
            ['75-34', '75-40', '75-48'].forEach(id => { la[id] = 1; });
            localStorage.setItem('cbt_history', JSON.stringify([{ ts: Date.now() - 1000, mode: 'round', round: 75, title: '75회', total: 60, correct: 57, score: 95, wrongIds: ['75-34', '75-40', '75-48'], lastAnswers: la }]));
        }""")
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)
        wc = page.locator('#weakCard')
        wct = wc.inner_text().replace('\n', ' ')
        check('3회차 미만 — 현재 1/3회 완료 · 진행 표시(잠금)', wc.count() == 1 and wc.get_attribute('data-weak') == 'locked'
              and '현재 1/3회 완료' in wct and '3회차 이상 풀면 자주 틀리는 약점 분석이 열려요' in wct, wct[:120])
        check('3회차 미만에도 "지금까지 틀린 문제 복습하기 (3문항)" 바로 사용', page.locator('[data-act="weak-all"]').count() == 1
              and '지금까지 틀린 문제 복습하기 (3문항)' in page.locator('[data-act="weak-all"]').inner_text())
        page.locator('[data-act="weak-all"]').click()
        page.wait_for_timeout(300)
        check('지금까지 틀린 문제 복습하기 → 복습 모드(3문항)', page.evaluate('() => view') == 'rv'
              and page.evaluate('() => rve.ids') == ['75-34', '75-40', '75-48'] and page.evaluate('() => rve.key') == 'weak:all')
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="discard-review"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="discard-review-yes"]').click()
        page.wait_for_timeout(200)
        # 4회 응시 시드 — 3개 회차(75회 2회 반복), 72회는 구버전 wrongIds 없이 lastAnswers만
        page.evaluate("""() => {
            const t0 = Date.now();
            const r75 = CBT_DATA.questions.filter(q => q.round === 75);
            const la75 = {}; r75.forEach(q => { la75[q.id] = q.ans; }); ['75-33', '75-34', '75-40', '75-48'].forEach(id => { la75[id] = 1; });
            const r74 = CBT_DATA.questions.filter(q => q.round === 74);
            const la74 = {}; r74.forEach(q => { la74[q.id] = q.ans; });
            const r72 = CBT_DATA.questions.filter(q => q.round === 72);
            const la72 = {}; r72.forEach(q => { la72[q.id] = q.ans; }); la72['72-40'] = 99;
            localStorage.setItem('cbt_history', JSON.stringify([
              { ts: t0 - 4000, mode: 'round', round: 75, title: '75회', total: 60, correct: 56, score: 93.3, wrongIds: ['75-33', '75-34', '75-40', '75-48'], lastAnswers: la75 },
              { ts: t0 - 3000, mode: 'round', round: 74, title: '74회', total: 60, correct: 58, score: 96.7, wrongIds: ['74-40', '74-47'], lastAnswers: la74 },
              { ts: t0 - 2000, mode: 'round', round: 72, title: '72회', total: 60, correct: 59, score: 98.3, lastAnswers: la72 },
              { ts: t0 - 1000, mode: 'round', round: 75, title: '75회', total: 60, correct: 56, score: 93.3, wrongIds: ['75-33', '75-34', '75-40', '75-48'], lastAnswers: la75 }
            ]));
            localStorage.removeItem('cbt_wrong_ids'); localStorage.removeItem('cbt_session'); localStorage.removeItem('cbt_review');
        }""")
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(450)
        ws = page.evaluate("""() => { const s = weaknessStats(); return { rounds: s.rounds, attempts: s.attempts, qualified: s.qualified, pick: s.pick,
            top: s.topics.slice(0, 5).map(t => [t.id, t.st.gl, weakLabel(t.st), t.wrong, t.rate]) }; }""")
        check('3개 회차·4회 응시 집계(구버전 lastAnswers 기록 포함)', ws['rounds'] == 3 and ws['attempts'] == 4 and ws['qualified'] is True,
              str({k: ws[k] for k in ('rounds', 'attempts', 'qualified')}))
        check('상위 토픽 1위 — 용접재료 · 열처리 (오답 7건 · 54%)', ws['top'][0][0] == 'heat' and ws['top'][0][1] == '용접재료'
              and str(ws['top'][0][2]).startswith('열처리') and ws['top'][0][3] == 7 and ws['top'][0][4] == 54, str(ws['top'][0]))
        check('추천 — 2회 이상 틀린 4문항 우선 + 토픽 문항 합쳐 7문항(≤30)', len(ws['pick']) == 7
              and set(ws['pick'][:4]) == {'75-33', '75-34', '75-40', '75-48'} and len(ws['pick']) <= 30, str(ws['pick']))
        wc = page.locator('#weakCard')
        wct = wc.inner_text().replace('\n', ' ')
        check('홈 약점 카드 열림 — 3개 회차 분석 · 4회 응시', wc.count() == 1 and wc.get_attribute('data-weak') == 'ready'
              and '3개 회차 분석' in wct and '4회 응시' in wct, wct[:80])
        rows = page.locator('.weakrow')
        r0 = rows.first.inner_text().replace('\n', ' ') if rows.count() else ''
        check('상위 토픽 3~5개 랭킹 — 1위 열처리 · 오답 7건 · 오답률 54%', 3 <= rows.count() <= 5 and '1위' in r0
              and '열처리' in r0 and '오답 7건' in r0 and '오답률 54%' in r0, r0[:100])
        check('원클릭 주 버튼 "자주 틀리는 문제 집중 복습 (7문항)"', page.locator('[data-act="weak-main"]').count() == 1
              and '자주 틀리는 문제 집중 복습 (7문항)' in page.locator('[data-act="weak-main"]').inner_text())
        page.evaluate('() => document.getElementById("weakCard").scrollIntoView({block: "start"})')
        page.wait_for_timeout(250)
        shot(page, '16-weakness-home.png')
        # 회차 기록 화면에도 약점 카드
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(300)
        check('회차별 풀기(기록) 화면에도 약점 카드', page.evaluate('() => view') == 'rounds' and page.locator('#weakCard').count() == 1
              and page.locator('.weakrow').count() >= 3 and page.locator('.roundlist .rrow').count() == 31)
        page.evaluate('() => document.getElementById("weakCard").scrollIntoView({block: "start"})')
        page.wait_for_timeout(200)
        shot(page, '17-weakness-rounds.png')
        # 집중 복습 진입 → 학습실·그림 즉시 표시
        page.locator('[data-act="weak-main"]').click()
        page.wait_for_timeout(350)
        check('자주 틀리는 문제 집중 복습 진입 — 7문항 · 복습 모드', page.evaluate('() => view') == 'rv'
              and page.evaluate('() => rve.ids.length') == 7 and page.evaluate('() => rve.key') == 'weak:main'
              and '집중 복습' in page.evaluate('() => rve.title'))
        qw = page.evaluate('() => BY_ID.get(rve.ids[rve.i])')
        widx = (qw['ans'] % 4) if (qw['ans'] % 4) + 1 != qw['ans'] else 0
        page.locator('[data-act="rv-pick"]').nth(widx).click()
        page.wait_for_timeout(300)
        check('집중 복습도 정오답 + 학습실·그림 즉시 표시 · 원본 해설 접힘', page.locator('.rvstudy').count() == 1
              and page.locator('.rvstudy .rvfig img').count() == 1 and page.locator('#rvExp').evaluate('(d) => d.open') is False
              and '오답이에요' in page.locator('.rvfb .solres').inner_text(), page.locator('.rvfb .solres').inner_text())
        page.evaluate('() => document.getElementById("rvFb").scrollIntoView({block: "start"})')
        page.wait_for_timeout(250)
        shot(page, '18-weakness-review.png')
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="discard-review"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="discard-review-yes"]').click()
        page.wait_for_timeout(250)
        # 토픽 행 → 그 토픽에서 틀린 문항만 복습
        page.locator('.weakrow').first.click()
        page.wait_for_timeout(350)
        wt = page.evaluate('() => ({ view, key: rve.key, title: rve.title, ids: rve.ids })')
        heat_ids = page.evaluate("""() => CBT_DATA.questions.filter(q => { const t = studyForQuestion(q); return t && t.id === 'heat' && ['75-34', '75-40', '74-40', '74-47', '72-40'].includes(q.id); }).map(q => q.id)""")
        check('토픽 행 클릭 → 그 토픽에서 틀린 문항만 복습(열처리 5문항)', wt['view'] == 'rv' and wt['key'] == 'weak:heat'
              and '열처리' in wt['title'] and sorted(wt['ids']) == sorted(heat_ids), str(wt)[:140])
        qt = page.evaluate('() => BY_ID.get(rve.ids[rve.i])')
        page.locator('[data-act="rv-pick"]').nth(qt['ans'] - 1).click()
        page.wait_for_timeout(300)
        check('토픽 복습 — 정답이어도 학습실 heat·02-heat-treatment.png 표시', page.evaluate('() => document.querySelector(".rvstudy").dataset.rvtopic') == 'heat'
              and page.locator('.rvstudy .rvfig img').get_attribute('src') == 'assets/materials/02-heat-treatment.png'
              and '정답이에요' in page.locator('.rvfb .solres').inner_text())
        shot(page, '19-weakness-topic-review.png')
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="discard-review"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="discard-review-yes"]').click()
        page.wait_for_timeout(250)
        check('약점 복습이 원 회차 기록을 건드리지 않음(4건 유지)', page.evaluate('() => history().length') == 4
              and page.evaluate('() => history().every(h => h.mode === "round")')
              and page.evaluate('() => localStorage.getItem("cbt_review")') is None)

        # ── L. download.html ────────────────────────────────────
        print('\nL. download.html')
        page.goto(BASE + 'download.html', wait_until='networkidle')
        href = page.locator('#apkBtn').get_attribute('href')
        check('APK 링크 v1.0.7', href.endswith('downloads/welding-cbt-v1.0.7.apk'), href)
        resp = page.request.get(BASE + 'downloads/welding-cbt-v1.0.7.apk')
        check('APK 200 · 8MB 이상', resp.ok and len(resp.body()) > 8 * 1024 * 1024, f'{resp.status} · {len(resp.body()) / 1048576:.2f}MB')
        content = page.content()
        check('다운로드 페이지 v1.0.7 표기 · v1.0.6 없음', 'v1.0.7' in content and 'v1.0.6' not in content)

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
