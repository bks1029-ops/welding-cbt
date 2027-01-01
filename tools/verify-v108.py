#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.0.8 검증 — 전체 1,853문항 심화 해설 + 문항별 도해(781장) 통합.

검사 항목
 A. 데이터 — CBT_EXPLAIN 1,853/1,853 · 모든 문항 correct_why/tip/보기별 오답 이유 3개 · 도해 781장(참조 1,602문항)
    · 781장 전부 로드(깨진 도해 0) · 브랜드 문구 0 · APP_VERSION 1.0.8 · 학습실 30·그림 29장·OX 96 유지
 B. 홈 — 하단 v1.0.8 표기 · 기존 모드 3개 · 약점 카드 0/3회 잠금
 C. 일반 시험 31-01(용접금속 이행 형식) — 즉시 피드백으로 심화 해설 자동 펼침 · 정답 원리 · 문항별 도해(q-metal-transfer.svg)
    + alt 캡션 · 보기별 오답 이유 ①~③ · 암기 팁 · 학습실 요약/기출 원본 해설 접힘 → 펼침 · 확대 모달(닫기·뒤로가기)
 D. 일반 시험 31-05(위보기 운봉법) — 문항별 도해(q-weaving-overhead.svg) + 심화 해설
 E. 대표 문항 스포트체크 — 75-48 · 66-36 · 59-41 · 53-30 · 67-51 · none 유형 78-02(도해 없음) + note 문항
 F. 결과 화면 해설 보기 — 오답 카드 [해설 보기] → 심화 해설·도해·오답 이유·팁 · 기출 원본 해설 접힘 → 펼치면 일치 · 확대 모달
 G. 틀린 문제만 복습하기 — 보기를 고르면 심화 해설·도해가 최우선(학습실·원본 해설은 접힘) · 도해 확대 · 학습실 펼침(그림·바로가기)
    · 원본 해설 펼침 · AI 질문 복사 · 31-05 도해 · 복습 결과 · 원회차 기록 보존 · 남은 오답만 다시 복습
 H. 오답 노트 다시 풀기 — 심화 해설 카드 표시
 I. 회귀(v1.0.7) — 자동 저장·이어서 풀기 · 75-48 표준 기호·볼록 오타 · 75회 복습(des-sym.svg + 학습실 sym) · 약점 집중 복습
 J. download.html — v1.0.8 APK 링크 200 · 14MB 이상 · v1.0.8 표기
 K. 가로 넘침 0(390/360) · 콘솔 오류 0

실행: python3 tools/verify-v108.py [--live]
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

PORT = 8818
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.normpath(os.path.join(ROOT, "..", "..", "downloads", "welding-cbt-v108"))
LIVE = 'https://bks1029-ops.github.io/welding-cbt/'
IS_LIVE = '--live' in sys.argv
BASE = LIVE if IS_LIVE else f'http://127.0.0.1:{PORT}/'
fails, oks = [], []

SAMPLES = ['31-01', '31-05', '75-48', '66-36', '59-41', '53-30', '67-51', '78-02']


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


def hide_toast(page):
    page.evaluate('() => { const t = document.getElementById("toast"); if (t) t.classList.remove("on"); }')
    page.wait_for_timeout(120)


def reset_home(page):
    """시험·복습 상태를 지우고 홈으로."""
    page.evaluate('() => { exam = null; rve = null; rvRes = null; modal = null; dxZoom = null; matZoom = -1; clearSession(); clearReview(); view = "home"; render(); }')
    page.wait_for_timeout(200)


def dx_info(page, root='#solBody'):
    return page.evaluate('''(root) => {
        const box = document.querySelector(root);
        if (!box) return null;
        const dx = box.querySelector('.dx');
        if (!dx) return { dx: null };
        const im = dx.querySelector('.dx-fig img');
        const cap = dx.querySelector('.dx-cap');
        return {
            dx: dx.dataset.dx,
            head: (dx.querySelector('.dx-k') || {}).innerText || '',
            ans: (dx.querySelector('.dx-ans') || {}).innerText || '',
            why: (dx.querySelector('.dx-why') || {}).innerText || '',
            fig: im ? { src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, alt: im.getAttribute('alt') || '' } : null,
            cap: cap ? cap.innerText : null,
            wrongCount: dx.querySelectorAll('.dx-w').length,
            bubs: [...dx.querySelectorAll('.dx-w .dx-bub')].map(b => b.innerText.trim()),
            wrongTexts: [...dx.querySelectorAll('.dx-w .dx-wt')].map(b => b.innerText.trim()),
            tip: (dx.querySelector('.dx-tipt') || {}).innerText || '',
            note: (dx.querySelector('.dx-note') || {}).innerText || '',
            order: [...dx.children].map(e => e.className || e.tagName),
        };
    }''', root)


def assert_dx(page, qid, root='#solBody', label=''):
    """한 문항의 심화 해설 카드가 원본 데이터와 정확히 같은지."""
    ex = page.evaluate('(id) => CBT_EXPLAIN[id]', qid)
    q = page.evaluate('(id) => BY_ID.get(id)', qid)
    d = dx_info(page, root)
    tag = label or qid
    check(f'{tag} 심화 해설 카드 표시', bool(d and d.get('dx') == qid), str(d and d.get('dx')))
    if not (d and d.get('dx') == qid):
        return d
    check(f'{tag} correct_why 원문 일치', d['why'].strip() == ex['correct_why'].strip(), f"{len(d['why'])}자")
    check(f'{tag} 정답 배지 ' + ['①', '②', '③', '④'][q['ans'] - 1], ['①', '②', '③', '④'][q['ans'] - 1] in d['ans'], d['ans'])
    circles = ['①', '②', '③', '④']
    exp_bubs = [circles[int(k) - 1] for k in sorted(ex['wrong_why'].keys(), key=int)]
    check(f'{tag} 보기별 오답 이유 3개(정답 제외)', d['wrongCount'] == 3 and d['bubs'] == exp_bubs, f"{d['bubs']}")
    exp_wrong = [ex['wrong_why'][k].strip() for k in sorted(ex['wrong_why'].keys(), key=int)]
    check(f'{tag} 보기별 오답 이유 문구 일치', d['wrongTexts'] == exp_wrong, f"{sum(len(x) for x in d['wrongTexts'])}자")
    tipk = page.evaluate('(root) => { const k = document.querySelector(root + " .dx .dx-tipk"); return k ? k.innerText : ""; }', root)
    check(f'{tag} 암기 팁 일치', d['tip'].strip() == ex['tip'].strip() and '암기 팁' in tipk, (tipk + ' · ' + d['tip'])[:50])
    vis = ex.get('visual')
    if vis:
        check(f'{tag} 문항별 도해 {vis["file"].split("/")[-1]} 로드',
              bool(d['fig']) and d['fig']['src'] == vis['file'] and d['fig']['nw'] > 0,
              str(d['fig']))
        check(f'{tag} alt 캡션 일치', d['cap'] == vis['alt'] and d['fig']['alt'] == vis['alt'], (d['cap'] or '')[:40])
    else:
        check(f'{tag} none 유형 — 도해 없음', d['fig'] is None and d['cap'] is None)
    if ex.get('note'):
        check(f'{tag} 참고 메모 표시', ex['note'].strip() in d['note'], d['note'][:40])
    else:
        check(f'{tag} 참고 메모 없음(note 미포함)', d['note'] == '')
    return d


def zoom_roundtrip(page, label, opener_selector, close_act='dx-zoom-close'):
    """도해 탭 → 확대 모달 → 닫기."""
    page.locator(opener_selector).first.scroll_into_view_if_needed()
    page.locator(opener_selector).first.click()
    page.wait_for_timeout(350)
    z = page.evaluate('''() => { const v = document.querySelector('.zoomveil.dxzoom'); if (!v) return null;
        const im = v.querySelector('.zoom-stage img'); const cs = im ? getComputedStyle(im).width : '';
        return { src: im ? im.getAttribute('src') : '', nw: im ? im.naturalWidth : 0, shownW: cs, title: (v.querySelector('.zoom-bar b') || {}).innerText || '' }; }''')
    check(f'{label} 도해 탭 → 확대 모달', bool(z) and z['nw'] > 0 and z['shownW'] == '1200px', str(z))
    if close_act == 'cbtBack':
        ok = page.evaluate('() => window.cbtBack()')
        page.wait_for_timeout(200)
        check(f'{label} 뒤로가기로 확대 닫힘', ok is True and page.locator('.zoomveil.dxzoom').count() == 0)
    else:
        page.locator('.zoom-close').click()
        page.wait_for_timeout(200)
        check(f'{label} ✕로 확대 닫힘', page.locator('.zoomveil.dxzoom').count() == 0)
    return z


def main():
    print(f'대상: {BASE}')
    httpd = None if IS_LIVE else serve()
    errs = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale='ko-KR')
        ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
        page = ctx.new_page()
        page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errs.append(str(e)))
        page.goto(BASE, wait_until='networkidle')
        page.evaluate('() => { localStorage.clear(); sessionStorage.clear(); }')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)

        # ── A. 데이터 ───────────────────────────────────────────
        print('\nA. 데이터 — 1,853문항 심화 해설 · 도해 781장')
        check('앱 버전 상수 1.0.8', page.evaluate('() => APP_VERSION') == '1.0.8', str(page.evaluate('() => APP_VERSION')))
        check('explanations.js 로드 — CBT_EXPLAIN 1,853', page.evaluate('() => Object.keys(CBT_EXPLAIN || {}).length') == 1853,
              str(page.evaluate('() => Object.keys(CBT_EXPLAIN || {}).length')))
        shape = page.evaluate('''() => {
            const out = { missing: 0, badWhy: 0, badTip: 0, badWrong: 0, withVis: 0, noneVis: 0, files: new Set(), badAlt: 0, badFile: 0 };
            for (const q of CBT_DATA.questions) {
                const e = CBT_EXPLAIN[q.id];
                if (!e) { out.missing++; continue; }
                if (!e.correct_why || e.correct_why.length < 20) out.badWhy++;
                if (!e.tip || e.tip.length < 5) out.badTip++;
                const t = {}; [1,2,3,4].forEach(k => { if (k !== q.ans) t[String(k)] = 1; });
                const ks = Object.keys(e.wrong_why || {}).sort().join(',');
                if (ks !== Object.keys(t).sort().join(',') || Object.values(e.wrong_why || {}).some(v => !v || v.length < 5)) out.badWrong++;
                if (e.visual && e.visual.file) {
                    out.withVis++; out.files.add(e.visual.file);
                    if (!e.visual.alt) out.badAlt++;
                    if (!/^assets\\/explain\\/[a-z0-9._-]+\\.svg$/.test(e.visual.file)) out.badFile++;
                } else out.noneVis++;
            }
            out.files = out.files.size;
            return out;
        }''')
        check('1,853/1,853 문항 심화 해설 존재', shape['missing'] == 0, str(shape['missing']))
        check('correct_why 전부 존재(20자 이상)', shape['badWhy'] == 0, str(shape['badWhy']))
        check('tip 전부 존재', shape['badTip'] == 0, str(shape['badTip']))
        check('wrong_why = 정답 뺀 보기 3개와 정확히 대응', shape['badWrong'] == 0, str(shape['badWrong']))
        check('도해 있는 문항 1,602 · none 유형 251', shape['withVis'] == 1602 and shape['noneVis'] == 251,
              f"{shape['withVis']} / {shape['noneVis']}")
        check('고유 도해 781장 · 경로 assets/explain/*.svg', shape['files'] == 781 and shape['badFile'] == 0 and shape['badAlt'] == 0,
              f"{shape['files']}장")
        broken = page.evaluate('''async () => {
            const files = [...new Set(Object.values(CBT_EXPLAIN).map(e => e.visual && e.visual.file).filter(Boolean))];
            const bad = [];
            for (let i = 0; i < files.length; i += 48) {
                await Promise.all(files.slice(i, i + 48).map(f => new Promise(res => {
                    const im = new Image();
                    im.onload = () => { if (!(im.naturalWidth > 0)) bad.push(f); res(); };
                    im.onerror = () => { bad.push(f); res(); };
                    im.src = f;
                })));
            }
            return bad;
        }''')
        check('도해 781장 전부 로드 — 깨진 이미지 0건', broken == [], str(broken[:3]))
        brand = page.evaluate('''() => {
            const all = JSON.stringify(CBT_EXPLAIN) + document.documentElement.innerHTML;
            return ['스마일산업', '스마일', '오늘몇공', '이지배관'].filter(w => all.includes(w));
        }''')
        check('브랜드 문구 0건(스마일산업·스마일 등)', brand == [], str(brand))
        q48 = page.evaluate('() => CBT_DATA.questions.find(q => q.id === "75-48")')
        check('75-48 보기① "볼록 필릿용접" · "블록 필릿" 0건 유지',
              q48['choices'][0]['t'] == '볼록 필릿용접' and q48['ans'] == 2
              and page.evaluate('() => CBT_DATA.questions.filter(q => JSON.stringify(q).includes("블록 필릿")).length') == 0)
        check('75-48 문제 그림 교체본(1000px) 유지', page.evaluate('''async () => { const q = CBT_DATA.questions.find(q => q.id === "75-48");
            return await new Promise(res => { const im = new Image(); im.onload = () => res([im.naturalWidth, im.naturalHeight]); im.onerror = () => res([0, 0]); im.src = q.fig; }); }''') == [1000, 757])
        check('학습실 30주제 · 그림 29장 · OX 96 유지', page.evaluate('() => [SD.topics.length, MT.topics.length, MT.quiz.length]') == [30, 29, 96])
        check('문항→학습실 주제 매핑 1,847/1,853 유지',
              page.evaluate('() => CBT_DATA.questions.filter(q => studyForQuestion(q)).length') == 1847)
        check('materials.js ndt — 용접 두께 6.4mm 유지',
              '용접 두께 6.4mm 이상' in page.evaluate('() => (MT.topics.find(t => t.id === "ndt").lines || []).join(" ")'))

        # ── B. 홈 ───────────────────────────────────────────────
        print('\nB. 홈')
        check('홈 진입 · 진행 저장 없음', page.evaluate('() => view') == 'home' and page.locator('.resume-card').count() == 0)
        ver = page.locator('#appVer')
        check('하단 버전 표기 v1.0.8', ver.count() == 1 and 'v1.0.8' in ver.inner_text(), ver.inner_text() if ver.count() else '')
        page.evaluate('() => window.scrollTo(0, document.body.scrollHeight)')
        page.wait_for_timeout(300)
        shot(page, '01-home-v108.png')
        page.evaluate('() => window.scrollTo(0, 0)')
        page.wait_for_timeout(150)
        check('기존 홈 모드 버튼 3개 유지', page.locator('[data-act="open-rounds"], [data-act="random"], [data-act="wrong"]').count() == 3)
        wc = page.locator('#weakCard')
        check('홈 약점 카드 — 기록 없으면 0/3회 잠금 안내', wc.count() == 1 and wc.get_attribute('data-weak') == 'locked'
              and '0 / 3회' in wc.inner_text())

        # ── C. 일반 시험 31-01 ─────────────────────────────────
        print('\nC. 일반 시험 — 31회 1번(31-01 용접금속 이행 형식)')
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"][data-round="31"]').click()
        page.wait_for_timeout(350)
        check('31회 시험 진입(60문항)', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.round') == 31
              and page.evaluate('() => exam.qs[0].id') == '31-01' and page.evaluate('() => exam.qs.length') == 60)
        check('선택 전에는 해설 접힘', page.locator('#solBody').is_hidden() and not page.locator('#solBody .dx').is_visible()
              and page.locator('#solBody .dx[data-dx="31-01"]').count() == 1)
        pg0 = page.evaluate('() => ({ ans: exam.qs[0].ans, exp: exam.qs[0].exp, study: studyForQuestion(exam.qs[0]) })')
        page.locator('[data-act="pick"]').nth(0 if pg0['ans'] != 1 else 1).click()  # 일부러 오답
        page.wait_for_timeout(450)
        check('오답 선택 즉시 해설 자동 펼침', page.locator('#solBody').is_visible()
              and '정답·해설 숨기기' in page.locator('.solbtn .lbl').inner_text())
        check('오답 배지·정답 초록 강조 유지', page.locator('#opts .wrongpick .ngmark').count() == 1
              and page.locator('#opts .opt.ans .ansmark').count() == 1
              and '오답이에요' in page.locator('.solres').inner_text())
        d = assert_dx(page, '31-01')
        check('31-01 도해는 q-metal-transfer.svg(960px)', bool(d['fig']) and d['fig']['src'] == 'assets/explain/q-metal-transfer.svg'
              and (d['fig']['nw'], d['fig']['nh']) == (960, 740), str(d['fig']))
        det = page.evaluate('''() => [...document.querySelectorAll('#solBody details.dx-more')].map(x => ({ open: x.open, sum: x.querySelector('summary').innerText }))''')
        check('학습실 핵심 요약·기출 원본 해설은 접힘(details 2개)', len(det) == 2 and all(not x['open'] for x in det)
              and '학습실 핵심 요약' in det[0]['sum'] and '기출 원본 해설' in det[1]['sum'], str(det))
        check('접힌 상태 — 학습실 요약·기출 해설 비표시', not page.locator('#solBody .rvstudy').is_visible()
              and page.locator('#solBody .sol-exp').count() == 1 and not page.locator('#solBody .sol-exp').is_visible())
        # 확대 모달
        z = zoom_roundtrip(page, '31-01', '#solBody .dx-fig', 'dx-zoom-close')
        check('31-01 확대 모달 — 같은 도해·제목', bool(z) and z['src'] == 'assets/explain/q-metal-transfer.svg' and '31회 1번' in z['title'], str(z))
        page.locator('#solBody .dx-fig').click()
        page.wait_for_timeout(300)
        check('확대 모달 열림(뒤로가기 시험)', page.locator('.zoomveil.dxzoom').count() == 1)
        ok_back = page.evaluate('() => window.cbtBack()')
        page.wait_for_timeout(250)
        check('뒤로가기 → 확대만 닫힘 · 시험 화면 유지', ok_back is True and page.locator('.zoomveil.dxzoom').count() == 0
              and page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.i') == 0)
        # 접힌 원본 해설 펼치기
        page.evaluate('() => { const d = [...document.querySelectorAll("#solBody details.dx-more")].find(x => x.querySelector(".sol-exp")); d.open = true; }')
        page.wait_for_timeout(200)
        check('기출 원본 해설 펼치면 exp 전문 일치', page.locator('#solBody .sol-exp').inner_text() == pg0['exp'],
              f"{len(page.locator('#solBody .sol-exp').inner_text())}자")
        # 접힌 학습실 핵심 요약 펼치기
        page.evaluate('() => { const d = [...document.querySelectorAll("#solBody details.dx-more")].find(x => x.querySelector(".rvstudy")); d.open = true; }')
        page.wait_for_timeout(250)
        st = page.evaluate('''() => { const s = document.querySelector('#solBody .rvstudy'); const im = s && s.querySelector('.rvfig img');
            return s ? { topic: s.dataset.rvtopic, pts: s.querySelectorAll('.pt').length, traps: s.querySelectorAll('.traps li').length,
                         links: s.querySelectorAll('.rvdevlinks [data-act]').length, img: im ? [im.getAttribute('src'), im.naturalWidth] : null } : null; }''')
        check('학습실 핵심 요약 펼침 — 주제·포인트·함정·도해(2000px)', bool(st) and st['topic'] == pg0['study']['id']
              and st['pts'] >= 2 and st['traps'] >= 1 and bool(st['img']) and st['img'][0].startswith('assets/materials/') and st['img'][1] >= 1900,
              str(st))
        check('일반 시험의 학습실 요약에는 화면이동 버튼 없음(읽기 전용)', st['links'] == 0, str(st['links']))
        ai = page.locator('#solBody .aibtn')
        check('AI 질문 복사 버튼 1개 유지', ai.count() == 1 and ai.is_visible())
        ai.click()
        page.wait_for_timeout(400)
        clip = page.evaluate('() => navigator.clipboard.readText()')
        check('AI 질문 복사 — 회차·번호·내 답·정답·해설', clip.startswith('[용접기능장 CBT 질문]') and '31회 1번' in clip
              and '내 답:' in clip and '해설:' in clip, clip.splitlines()[1] if clip else '')
        hide_toast(page)
        page.evaluate('() => { [...document.querySelectorAll("#solBody details.dx-more")].forEach(d => { d.open = false; }); }')
        page.evaluate('() => document.querySelector("#solBody").scrollIntoView({ block: "start" })')
        page.wait_for_timeout(300)
        shot(page, '02-q31-01-explain.png')
        check('390px 심화 해설 화면 가로 넘침 0', overflow(page) <= 0, str(overflow(page)))

        # ── D. 일반 시험 31-05 ─────────────────────────────────
        print('\nD. 일반 시험 — 31회 5번(31-05 위보기 운봉법)')
        page.evaluate('() => go(4)')
        page.wait_for_timeout(350)
        check('31-05로 이동 · 해설 다시 접힘', page.evaluate('() => exam.qs[exam.i].id') == '31-05' and page.locator('#solBody').is_hidden()
              and page.locator('#solBody .dx[data-dx="31-05"]').count() == 1 and not page.locator('#solBody .dx').is_visible())
        q5 = page.evaluate('() => ({ ans: exam.qs[exam.i].ans })')
        page.locator('[data-act="pick"]').nth(0 if q5['ans'] != 1 else 1).click()
        page.wait_for_timeout(450)
        d5 = assert_dx(page, '31-05')
        check('31-05 도해는 q-weaving-overhead.svg', bool(d5['fig']) and d5['fig']['src'] == 'assets/explain/q-weaving-overhead.svg'
              and d5['fig']['nw'] == 960)
        zoom_roundtrip(page, '31-05', '#solBody .dx-fig', 'dx-zoom-close')
        hide_toast(page)
        page.evaluate('() => document.querySelector("#solBody").scrollIntoView({ block: "start" })')
        page.wait_for_timeout(300)
        shot(page, '03-q31-05-explain.png')

        # ── F. 결과 화면 · 틀린 문제 복습하기 (31회 제출) ────────
        print('\nF. 결과 화면 해설 보기 — 31회(31-01·31-05 오답으로 제출)')
        page.evaluate('''() => {
            exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; });
            const w = (i) => { const q = exam.qs[i]; exam.ans[i] = (q.ans % 4) + 1; };
            w(0); w(4); saveSession(); render();
        }''')
        page.wait_for_timeout(200)
        page.locator('.bottombar [data-act="submit"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="do-submit"]').click()
        page.wait_for_timeout(400)
        res = page.evaluate('() => ({ view, total: result.total, correct: result.correct, wrong: result.items.filter(x => !x.ok).length, ids: result.items.filter(x => !x.ok).map(x => x.q.id) })')
        check('제출 → 결과 화면 · 오답 2(31-01, 31-05)', res['view'] == 'result' and res['correct'] == 58 and res['wrong'] == 2
              and res['ids'] == ['31-01', '31-05'], str(res))
        check('결과 화면 주 버튼 "틀린 문제만 복습하기 (2문항)" 유지', page.locator('[data-act="review-start"]').count() == 1
              and '틀린 문제만 복습하기 (2문항)' in page.locator('.rvgo').inner_text())
        cards = page.locator('.qcard')
        check('오답 카드 2장 · 해설 접힘', cards.count() == 2 and page.evaluate('() => [...document.querySelectorAll(".expbody")].every(b => b.hidden)'))
        cards.first.locator('[data-act="exp-toggle"]').click()
        page.wait_for_timeout(350)
        check('결과 화면 [해설 보기] → expbody 펼침', page.evaluate('() => !document.querySelector(".expbody").hidden')
              and '해설 접기' in cards.first.locator('[data-act="exp-toggle"]').inner_text())
        dR = assert_dx(page, '31-01', root='.expbody', label='결과 화면 31-01')
        detR = page.evaluate('''() => [...document.querySelector('.expbody').querySelectorAll('details.dx-more')].map(x => ({ open: x.open, sum: x.querySelector('summary').innerText }))''')
        check('결과 화면 — 학습실 요약·기출 해설 접힘(details 2개)', len(detR) == 2 and all(not x['open'] for x in detR), str([x['sum'] for x in detR]))
        page.evaluate('''() => { const d = [...document.querySelectorAll(".expbody details.dx-more")].find(x => x.querySelector(".exp-q, .exp")); if (d) d.open = true; }''')
        page.wait_for_timeout(150)
        exp_txt = page.evaluate('''() => { const e = document.querySelector('.expbody .exp:not(.none)'); return e ? e.innerText : ''; }''')
        exp_real = page.evaluate('() => BY_ID.get("31-01").exp')
        check('결과 화면 기출 원본 해설(.exp) 펼침 → 전문 포함', exp_real[:40] in exp_txt and len(exp_txt) > len(exp_real) - 10,
              f'{len(exp_txt)}자')
        check('결과 화면 카드 안 AI 질문 버튼 1개', page.evaluate('() => document.querySelector(".expbody").querySelectorAll(".aibtn").length') == 1)
        zoom_roundtrip(page, '결과 화면 31-01', '.expbody .dx-fig', 'dx-zoom-close')
        page.locator('[data-act="exp-toggle"]').first.click()
        page.wait_for_timeout(150)

        # ── G. 틀린 문제만 복습하기 ─────────────────────────────
        print('\nG. 틀린 문제만 복습하기 — 심화 해설·도해 최우선')
        page.locator('[data-act="review-start"]').click()
        page.wait_for_timeout(400)
        rv0 = page.evaluate('() => ({ view, n: rve.ids.length, ids: rve.ids, i: rve.i })')
        check('복습 모드 진입 — 틀린 2문항(31-01·31-05)', rv0['view'] == 'rv' and rv0['n'] == 2 and rv0['ids'] == ['31-01', '31-05'], str(rv0))
        check('선택 전에는 안내 문구 · 심화 해설 없음', page.locator('.rvwait').count() == 1
              and '심화 해설' in page.locator('.rvwait').inner_text() and page.locator('#rvFb').count() == 0)
        qf = page.evaluate('() => ({ ans: BY_ID.get(rve.ids[0]).ans, exp: BY_ID.get(rve.ids[0]).exp })')
        page.locator('[data-act="rv-pick"]').nth(0 if qf['ans'] != 1 else 1).click()
        page.wait_for_timeout(450)
        check('보기 선택 → 즉시 오답·정답 강조', page.locator('#rvOpts .wrongpick .ngmark').count() == 1
              and page.locator('#rvOpts .opt.ans .ansmark').count() == 1
              and '오답이에요' in page.locator('.rvfb .solres').inner_text())
        order = page.evaluate('''() => [...document.getElementById('rvFb').children].map(e => e.className || e.tagName)''')
        check('복습 피드백 순서 — 결과 → 심화 해설 카드 → 접힌 details → AI 버튼',
              order[0].startswith('solres') and order[1] == 'dx' and order[2] == 'dx-more' and order[3] == 'dx-more' and order[4] == 'aibtn', str(order))
        dG = assert_dx(page, '31-01', root='#rvFb', label='복습 31-01')
        detG = page.evaluate('''() => [...document.querySelectorAll('#rvFb > details')].map(x => ({ id: x.id, open: x.open, sum: x.querySelector('summary').innerText }))''')
        check('복습 — 학습실 핵심 요약·기출 원본 해설은 아래 접힘',
              [x['id'] for x in detG] == ['rvStudyBox', 'rvExp'] and all(not x['open'] for x in detG)
              and '학습실 핵심 요약' in detG[0]['sum'] and '기출 원본 해설' in detG[1]['sum'], str(detG))
        check('접힌 학습실 요약·원본 해설 비표시(심화 해설이 최우선)', not page.locator('#rvFb .rvstudy').is_visible()
              and not page.locator('#rvExp .sol-exp').is_visible())
        check('복습 — AI 질문 복사 버튼 유지(1개)', page.locator('#rvFb > .aibtn').count() == 1 and page.locator('#rvFb > .aibtn').is_visible())
        zoom_roundtrip(page, '복습 31-01', '#rvFb .dx-fig', 'cbtBack')
        check('복습 — 확대 닫아도 복습 화면 유지', page.evaluate('() => view') == 'rv' and page.locator('#rvFb .dx').count() == 1)
        # 접힌 원본 해설 펼치기
        page.locator('#rvExp summary').click()
        page.wait_for_timeout(200)
        check('복습 — 기출 원본 해설 펼치면 exp 전문 일치', page.evaluate('() => document.getElementById("rvExp").open') is True
              and page.locator('#rvExp .sol-exp').inner_text() == qf['exp'])
        page.locator('#rvExp summary').click()
        page.wait_for_timeout(150)
        # 접힌 학습실 핵심 요약 펼치기
        page.locator('#rvStudyBox > summary').click()
        page.wait_for_timeout(350)
        stG = page.evaluate('''() => { const s = document.querySelector('#rvStudyBox .rvstudy'); const im = s && s.querySelector('.rvfig img');
            return s ? { topic: s.dataset.rvtopic, t: s.querySelector('.rvstudy-t').innerText, pts: s.querySelectorAll('.pt').length,
                         traps: s.querySelectorAll('.traps li').length, img: im ? [im.getAttribute('src'), im.naturalWidth] : null,
                         acts: [...s.querySelectorAll('.rvdevlinks [data-act]')].map(b => b.dataset.act) } : null; }''')
        check('복습 — 학습실 요약 펼침(주제·포인트·함정·그림 2000px)',
              bool(stG) and stG['topic'] == page.evaluate('(id) => studyForQuestion(BY_ID.get(id)).id', '31-01')
              and stG['pts'] >= 2 and stG['traps'] >= 1 and bool(stG['img']) and stG['img'][0].startswith('assets/materials/') and stG['img'][1] >= 1900,
              str(stG))
        check('복습 — 학습실 전체 보기·그림 전체 보기 바로가기 유지', stG['acts'] == ['rv-study', 'rv-mat'], str(stG['acts']))
        # 학습실 전체 보기 → 뒤로 → 복습 화면 유지
        page.locator('#rvStudyBox [data-act="rv-study"]').click()
        page.wait_for_timeout(300)
        check('학습실 전체 보기 이동', page.evaluate('() => view') == 'studyDetail'
              and page.locator('.topbar .back').get_attribute('data-act') == 'rv-study-back')
        page.locator('.topbar .back').click()
        page.wait_for_timeout(300)
        check('학습실에서 뒤로 → 복습 화면·심화 해설 유지', page.evaluate('() => view') == 'rv'
              and page.locator('#rvFb .dx').count() == 1 and page.locator('.rvfb .solres').count() == 1)
        # AI 질문 복사
        page.locator('#rvFb > .aibtn').click()
        page.wait_for_timeout(400)
        clip2 = page.evaluate('() => navigator.clipboard.readText()')
        check('복습 AI 질문 복사 — 31회 1번 질문', clip2.startswith('[용접기능장 CBT 질문]') and '31회 1번' in clip2 and '해설:' in clip2)
        # 스크린샷 04 — 심화 해설 전체(원리·도해·오답 이유·팁)가 한 장에 보이게 긴 뷰포트
        hide_toast(page)
        page.evaluate('() => { document.querySelectorAll("#rvFb .albl").forEach(l => { l.textContent = "AI한테 추가 설명 질문하기 (복사)"; }); }')
        page.evaluate('() => { document.querySelectorAll("#rvFb > details").forEach(d => { d.open = false; }); }')
        page.wait_for_timeout(150)
        page.set_viewport_size({'width': 390, 'height': 1760})
        page.wait_for_timeout(200)
        page.evaluate('() => document.getElementById("rvFb").scrollIntoView({ block: "start" })')
        page.wait_for_timeout(300)
        shot(page, '04-wrong-review-explain.png')
        check('복습 심화 해설(긴 화면) 가로 넘침 0', overflow(page) <= 0, str(overflow(page)))
        page.set_viewport_size({'width': 390, 'height': 844})
        page.wait_for_timeout(200)
        # 다음 문항 31-05
        page.locator('[data-act="rv-next"]').click()
        page.wait_for_timeout(300)
        check('다음 문항 2 / 2', '2 / 2' in page.locator('.pageno').inner_text().replace('\n', ' '))
        q5b = page.evaluate('() => ({ ans: BY_ID.get(rve.ids[1]).ans })')
        page.locator('[data-act="rv-pick"]').nth(0 if q5b['ans'] != 1 else 1).click()
        page.wait_for_timeout(450)
        dG5 = assert_dx(page, '31-05', root='#rvFb', label='복습 31-05')
        check('복습 31-05 도해 q-weaving-overhead.svg', bool(dG5['fig']) and dG5['fig']['src'] == 'assets/explain/q-weaving-overhead.svg')
        # 복습 완료
        hist_before = page.evaluate('() => JSON.stringify(history())')
        wrong_before = page.evaluate('() => localStorage.getItem("cbt_wrong_ids")')
        page.locator('[data-act="rv-finish"]').click()
        page.wait_for_timeout(350)
        rr = page.evaluate('() => ({ view, ok: rvRes.ok, total: rvRes.total, wrong: rvRes.wrongIds })')
        check('복습 결과 — 2문항 중 0맞춤 · 남은 2문항', rr['view'] == 'rvResult' and rr['ok'] == 0 and rr['total'] == 2
              and rr['wrong'] == ['31-01', '31-05'], str(rr))
        check('원래 회차 기록·오답 노트 보존', page.evaluate('() => JSON.stringify(history())') == hist_before
              and page.evaluate('() => localStorage.getItem("cbt_wrong_ids")') == wrong_before
              and page.evaluate('() => history().length') == 1 and page.evaluate('() => history()[0].score') == 96.7)
        check('"남은 오답만 다시 복습 (2)" 버튼', page.locator('[data-act="rv-again"]').count() == 1
              and '남은 오답만 다시 복습 (2)' in page.locator('[data-act="rv-again"]').inner_text())
        page.locator('[data-act="rv-again"]').click()
        page.wait_for_timeout(350)
        check('남은 오답만 다시 복습 → 2문항 복습 시작', page.evaluate('() => view') == 'rv' and page.evaluate('() => rve.ids') == ['31-01', '31-05']
              and '1 / 2' in page.locator('.pageno').inner_text().replace('\n', ' '))
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="discard-review"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="discard-review-yes"]').click()
        page.wait_for_timeout(250)
        reset_home(page)
        page.evaluate('() => { localStorage.removeItem("cbt_history"); localStorage.removeItem("cbt_wrong_ids"); }')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(300)

        # ── E. 대표 문항 스포트체크 ─────────────────────────────
        print('\nE. 대표 문항 스포트체크 — ' + ' · '.join(SAMPLES))
        for qid in SAMPLES:
            q = page.evaluate('(id) => BY_ID.get(id)', qid)
            ex = page.evaluate('(id) => CBT_EXPLAIN[id]', qid)
            page.evaluate('''(id) => { const q = BY_ID.get(id); openExam({ mode: "round", title: q.round + "회", sub: "스포트체크", round: q.round, qs: [q], minutes: 10 }); }''', qid)
            page.wait_for_timeout(250)
            idx = (q['ans'] % 4)  # 정답이 아닌 보기 index (0~3)
            if idx + 1 == q['ans']:
                idx = 0
            page.locator('[data-act="pick"]').nth(idx).click()
            page.wait_for_timeout(350)
            assert_dx(page, qid, label=f'{qid}')
            if ex.get('visual'):
                zoom_roundtrip(page, f'{qid} 확대', '#solBody .dx-fig', 'dx-zoom-close')
            page.evaluate('() => { exam = null; clearSession(); view = "home"; render(); }')
            page.wait_for_timeout(150)
        none_n = page.evaluate('() => CBT_DATA.questions.filter(q => !CBT_EXPLAIN[q.id].visual).length')
        check('none 유형 251문항 모두 도해 없이 심화 해설', none_n == 251, str(none_n))

        # ── H. 오답 노트 다시 풀기 ─────────────────────────────
        print('\nH. 오답 노트 다시 풀기 — 심화 해설 카드')
        page.evaluate('''() => { localStorage.setItem('cbt_wrong_ids', JSON.stringify({ '31-05': Date.now(), '75-48': Date.now() })); }''')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(350)
        page.locator('[data-act="wrong"]').click()
        page.wait_for_timeout(350)
        check('오답 노트 다시 풀기 진입(2문항)', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.mode') == 'wrong'
              and page.evaluate('() => exam.qs.length') == 2)
        qw = page.evaluate('() => ({ id: exam.qs[0].id, ans: exam.qs[0].ans })')
        page.locator('[data-act="pick"]').nth(0 if qw['ans'] != 1 else 1).click()
        page.wait_for_timeout(400)
        assert_dx(page, qw['id'], label=f'오답 노트 {qw["id"]}')
        page.evaluate('() => { exam = null; clearSession(); view = "home"; render(); }')
        page.evaluate('() => localStorage.removeItem("cbt_wrong_ids")')
        page.wait_for_timeout(150)

        # ── I. 회귀(v1.0.7) ────────────────────────────────────
        print('\nI. 회귀 — 자동 저장·이어서 풀기 · 75회 복습 · 약점 집중 복습')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(300)
        page.locator('[data-act="open-rounds"]').click()
        page.wait_for_timeout(200)
        page.locator('[data-act="start-round"][data-round="75"]').click()
        page.wait_for_timeout(350)
        page.evaluate('() => go(47)')
        page.wait_for_timeout(250)
        check('75회 48번 이동 · 교체 기호 그림 유지', page.evaluate('() => exam.qs[exam.i].id') == '75-48'
              and page.evaluate('() => { const im = document.querySelector(".qfig img"); return im ? im.naturalWidth : 0; }') == 1000)
        page.locator('[data-act="pick"]').nth(0).click()
        page.wait_for_timeout(1250)
        sv = page.evaluate('() => JSON.parse(localStorage.getItem("cbt_session") || "null")')
        check('자동 저장 — cbt_session(75회 · 48/60 · 답 ①)', bool(sv) and sv.get('round') == 75 and sv.get('i') == 47
              and sv.get('ans', [None] * 60)[47] == 1 and sv.get('left', 0) > 0)
        saved_left = sv['left'] if sv else 0
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)
        rb = page.locator('#resumeExam')
        rbt = rb.inner_text().replace('\n', ' ') if rb.count() else ''
        check('새로고침 → 홈 이어서 풀기 배너(75회 진행 중 · 48 / 60번)', page.evaluate('() => view') == 'home' and rb.count() == 1
              and '75회 진행 중' in rbt and '48 / 60번' in rbt and '이어서 풀기' in rbt, rbt[:100])
        page.locator('[data-act="resume-exam"]').click()
        page.wait_for_timeout(400)
        check('이어서 풀기 — 48번·답 ①·남은 시간 복원', page.evaluate('() => view') == 'exam' and page.evaluate('() => exam.i') == 47
              and page.evaluate('() => exam.qs[exam.i].id') == '75-48' and page.evaluate('() => exam.ans[47]') == 1
              and 0 < page.evaluate('() => exam.left') <= saved_left)
        check('복원된 75-48 — 심화 해설 카드·도해(des-sym.svg) 표시', page.evaluate('() => examExpShown') is True
              and page.evaluate('() => { const im = document.querySelector("#solBody .dx-fig img"); return im ? im.getAttribute("src") : null; }') == 'assets/explain/des-sym.svg')
        page.evaluate('''() => {
            exam.qs.forEach((q, i) => { exam.ans[i] = q.ans; });
            const w = (i) => { const q = exam.qs[i]; exam.ans[i] = (q.ans % 4) + 1; };
            w(0); w(1); exam.ans[47] = 1; exam.ans[9] = null; exam.ans[10] = null;
            saveSession(); render();
        }''')
        page.wait_for_timeout(200)
        page.locator('.bottombar [data-act="submit"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="do-submit"]').click()
        page.wait_for_timeout(400)
        res75 = page.evaluate('() => ({ view, correct: result.correct, wrong: result.items.filter(x => !x.ok).length, un: result.items.filter(x => !x.ok && x.my == null).length })')
        check('75회 제출 — 오답 3 + 미응답 2 = 5 · 진행 저장 삭제', res75 == {'view': 'result', 'correct': 55, 'wrong': 5, 'un': 2}
              and page.evaluate('() => localStorage.getItem("cbt_session")') is None, str(res75))
        page.locator('[data-act="review-start"]').click()
        page.wait_for_timeout(400)
        check('75회 복습 진입(5문항)', page.evaluate('() => view') == 'rv' and page.evaluate('() => rve.ids') == ['75-01', '75-02', '75-10', '75-11', '75-48'])
        page.evaluate('() => rvGo(4)')
        page.wait_for_timeout(300)
        q48b = page.evaluate('() => ({ ans: BY_ID.get(rve.ids[4]).ans })')
        page.locator('[data-act="rv-pick"]').nth(q48b['ans'] - 1).click()
        page.wait_for_timeout(450)
        d48 = assert_dx(page, '75-48', root='#rvFb', label='75회 복습 75-48')
        check('75-48 복습 도해 des-sym.svg', bool(d48['fig']) and d48['fig']['src'] == 'assets/explain/des-sym.svg')
        page.locator('#rvStudyBox > summary').click()
        page.wait_for_timeout(350)
        st48 = page.evaluate('''() => { const s = document.querySelector('#rvStudyBox .rvstudy'); const im = s && s.querySelector('.rvfig img');
            return s ? { topic: s.dataset.rvtopic, t: s.querySelector('.rvstudy-t').innerText, img: im ? [im.getAttribute('src'), im.naturalWidth] : null } : null; }''')
        check('75-48 학습실 요약 — 용접기호(sym) · des-sym.png(2000px)', bool(st48) and st48['topic'] == 'sym'
              and st48['img'] == ['assets/materials/des-sym.png', 2000] and '기호' in st48['t'], str(st48))
        page.locator('[data-act="rv-finish"]').click()
        page.wait_for_timeout(350)
        rr75 = page.evaluate('() => ({ ok: rvRes.ok, total: rvRes.total, wrong: rvRes.wrongIds })')
        check('75회 복습 결과 — 5문항 중 1맞춤 · 남은 4', rr75['ok'] == 1 and rr75['total'] == 5
              and rr75['wrong'] == ['75-01', '75-02', '75-10', '75-11'], str(rr75))
        page.locator('[data-act="home"]').first.click()
        page.wait_for_timeout(250)

        # 약점 집중 복습 — 3회차 기록 시드
        page.evaluate('''() => {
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
              { ts: t0 - 2000, mode: 'round', round: 72, title: '72회', total: 60, correct: 59, score: 98.3, lastAnswers: la72 }
            ]));
            localStorage.removeItem('cbt_wrong_ids'); localStorage.removeItem('cbt_session'); localStorage.removeItem('cbt_review');
        }''')
        page.reload(wait_until='networkidle')
        page.wait_for_timeout(400)
        wc2 = page.locator('#weakCard')
        check('약점 집중 복습 — 3회차+ 카드 열림(상위 토픽·집중 복습 버튼)', wc2.get_attribute('data-weak') == 'ready'
              and page.locator('[data-act="weak-main"]').count() == 1 and page.locator('.weakrow').count() >= 1)
        page.locator('[data-act="weak-main"]').click()
        page.wait_for_timeout(400)
        check('자주 틀리는 문제 집중 복습 진입', page.evaluate('() => view') == 'rv' and page.evaluate('() => rve.key') == 'weak:main')
        qwk = page.evaluate('() => ({ id: rve.ids[0], ans: BY_ID.get(rve.ids[0]).ans })')
        page.locator('[data-act="rv-pick"]').nth(0 if qwk['ans'] != 1 else 1).click()
        page.wait_for_timeout(450)
        assert_dx(page, qwk['id'], root='#rvFb', label='약점 집중 복습')
        check('약점 집중 복습 — 학습실·원본 해설 접힘 유지', page.evaluate('() => [...document.querySelectorAll("#rvFb > details")].every(d => !d.open)'))
        page.locator('[data-act="rv-exit"]').click()
        page.wait_for_timeout(250)
        page.locator('[data-act="discard-review"]').click()
        page.wait_for_timeout(150)
        page.locator('[data-act="discard-review-yes"]').click()
        page.wait_for_timeout(250)

        # ── J. download.html ──────────────────────────────────
        print('\nJ. download.html — v1.0.8')
        page.goto(BASE + 'download.html', wait_until='networkidle')
        href = page.locator('#apkBtn').get_attribute('href')
        check('APK 링크 v1.0.8', 'welding-cbt-v1.0.8.apk' in href, href)
        resp = page.request.get(BASE + 'downloads/welding-cbt-v1.0.8.apk')
        size = len(resp.body()) if resp.ok else 0
        check('APK 200 OK · 14MB 이상', resp.ok and size > 14 * 1024 * 1024, f'{resp.status} · {size / 1048576:.2f}MB')
        html = page.content()
        check('다운로드 페이지 v1.0.8 표기 · 심화 해설 안내', 'v1.0.8' in html and '심화 해설' in html and '781장' in html)
        check('다운로드 페이지에 v1.0.6 이하 낡은 표기 없음', 'v1.0.6' not in html and 'v1.0.5' not in html)

        # ── K. 넘침·콘솔 ──────────────────────────────────────
        print('\nK. 가로 넘침 · 콘솔 오류')
        for w in (390, 360):
            page.set_viewport_size({'width': w, 'height': 800})
            page.goto(BASE, wait_until='networkidle')
            page.wait_for_timeout(300)
            ov = overflow(page)
            check(f'{w}px 홈 가로 넘침 0', ov <= 0, f'{ov}px')
        page.set_viewport_size({'width': 390, 'height': 844})
        check('콘솔 오류 0', not errs, str(errs[:3]))

        browser.close()
    if httpd:
        httpd.shutdown()

    print(f'\n결과: {len(oks)} 통과 · {len(fails)} 실패')
    if fails:
        print('실패 항목:')
        for f in fails:
            print('  -', f)
        sys.exit(1)


if __name__ == '__main__':
    main()
