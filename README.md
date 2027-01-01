# 용접기능장 CBT — 웹사이트 · 안드로이드 앱

용접기능장 필기 CBT 모의고사. 공단 기출 **31회차 1,853문항**(그림 있는 문항 77개 · 그림 183장)을
60분 실전 타이머·OMR 답안지·오답 노트와 함께 푸는 정적 웹앱이고, 같은 파일을 안드로이드 앱에
그대로 담아 오프라인에서도 돌아갑니다.

| 항목 | 값 |
| --- | --- |
| 웹 | https://bks1029-ops.github.io/welding-cbt/ |
| 다운로드 페이지 | https://bks1029-ops.github.io/welding-cbt/download.html |
| 저장소 | `bks1029-ops/welding-cbt` (public, `main` → GitHub Pages) |
| 앱 이름 | **용접기능장 CBT** |
| 패키지(applicationId) | `com.bks892.weldingcbt` |
| 버전 | versionCode `9` · versionName `1.0.8` |
| SDK | minSdk 24 · targetSdk 36 · compileSdk 36 |
| APK | `downloads/welding-cbt-v1.0.8.apk` (14.62MB · SHA-256 `8b837af750a5c33f23ee636a7ae76f5eacdfd786f72bc13d8d202d8fe967970e`) |
| 진입 화면 | `https://appassets.androidplatform.net/assets/www/index.html` (WebViewAssetLoader) |

## 파일

| 경로 | 내용 |
| --- | --- |
| `index.html` | 화면 전체(HTML+CSS+JS 한 파일). `data.js`·`study.js`를 `<script>`로 읽는다 |
| `data.js` | `questions.json` + 그림 137장(base64) — `pack.py`가 만든다 |
| `study.js` | 학습실 30주제 원고(원리·함정·기출 ID·빈도) — `tools/build_study.py`가 `questions.json`과 대조해 만든다 |
| `materials.js` | 그림으로 이해하기 · 전 30토픽 — 도해 29장 요약 + 함정 OX 퀴즈 96문제(정답·해설). `tools/build_materials.py`가 ai-collab-hub 정리본 MD에서 만든다 |
| `explanations.js` | **전체 1,853문항 심화 해설** — id → `{correct_why, wrong_why{보기번호}, tip, note?, visual{file,alt}?}`. `tools/build_explanations.py`가 ai-collab-hub `all-1853-v1.json`(커밋 e907807)에서 만든다 |
| `assets/explain/*.svg` | **문항별 심화 도해 781장**(벡터 SVG 4.12MB) — 해설이 실제 참조하는 도해만 추출. 원본 PNG 변환본 47.6MB보다 11배 가볍고 확대해도 선명 |
| `assets/materials/*.png` | 개념 도해 29장 — 기존 용접재료 5장(2778px) + 신규 24장(2000px · 256색 팔레트 PNG) |
| `tools/study_topics.py` | 학습실 30주제 원고(편집용) |
| `tools/build_study.py` | 원고 검증(문항 ID·빈도) → `study.js` 생성 |
| `tools/verify-study.py` | 학습실 검증 — 홈 진입·필터·상세·기출 정답·이해 완료·뒤로가기·콘솔·가로 넘침 (`--live` 가능) |
| `tools/verify-v105.py` | v1.0.5 검증 — 그림 5주제·OX 24·문제 풀이 중 정답·해설·오타 수정·기존 흐름 회귀 (`--live` 가능) |
| `tools/build_materials.py` | 그림으로 이해하기 데이터 생성 — ai-collab-hub 정리본 MD 3개 → `materials.js`(30토픽·OX 96) + 도해 SVG 24장 → PNG 렌더(`--render`) |
| `tools/build_explanations.py` | 심화 해설·도해 번들 생성 — `all-1853-v1.json` 검증(1,853 ID·정답·wrong_why 3개) → `explanations.js` + `assets/explain/*.svg` |
| `tools/verify-v108.py` | v1.0.8 검증 — 1,853/1,853 심화 해설 로드·깨진 도해 0 · 대표 문항(31-01·31-05·75-48·66-36·59-41·53-30·67-51·none 78-02) · 시험·복습·오답 노트·결과 화면 심화 카드·확대 모달·회귀 (`--live` 가능) |
| `tools/verify-v106.py` | v1.0.6 회귀 검증 — 30토픽 29장 로드·챕터 필터·학습실 30주제 바로가기·OX 96문제·즉시 정오답 피드백(기본 ON)·오답 노트·회귀 (`--live` 가능) |
| `tools/verify-v107.py` | v1.0.7 검증 — 75-48 표준 기호·볼록 오타·용접 두께 6.4mm·하단 v1.0.7·복습 모드(학습실·그림 즉시 표시·원본 해설 접힘·남은 오답 다시 복습)·자동 저장 이어서 풀기 (`--live` 가능) |
| `questions.json` | 문항 원본(편집용). 회차를 추가하면 `pack.py`로 `data.js` 재생성 |
| `pack.py` | `questions.json` → `data.js` (그림 인라인) |
| `download.html` | 설치 안내 페이지(APK 내려받기·아이폰 웹 안내) |
| `privacy.html` | 개인정보처리방침 |
| `favicon.svg` · `icon-*.png` · `manifest.webmanifest` | 아이콘·PWA 매니페스트 |
| `tools/make_icons.py` | 아이콘 일괄 생성(웹 PNG + 안드로이드 mipmap) |
| `tools/verify-v103.py` | v1.0.3 기능 검증 — 오답만 보기 모달·해설 토글·AI 질문 복사·콘솔 오류·가로 넘침 (`--live` 가능) |
| `tools/exp/*.json` | 2002~2014년 회차 해설 원본(회차별) — `tools/merge_exp.py`가 `questions.json`에 병합 |
| `tools/verify-web.py` | Playwright 검증 — 31회차·1,853문항·새 회차 그림 표시·오답 복사·뒤로가기·콘솔 오류 (`--live` 로 배포본 확인) |
| `tools/verify-back.py` | 뒤로가기(cbtBack) 집중 검증 — 홈/회차/시험/일시정지/OMR/결과 (`--live` 가능) |
| `tools/verify-apk-assets.py` | APK 안의 index.html·data.js 가 저장소와 같은지, 앱 브리지로 복사가 넘어가는지 |
| `android-app/` | 안드로이드 앱 소스(웹 파일을 assets로 복사해 빌드) |
| `downloads/` | 배포한 APK 보관 |

## 웹/앱 공통 동작

* **📘 전 문항 심화 해설 + 문항별 도해(v1.0.8)**: 31회차 1,853문항 전부에 `explanations.js`의 이해용 심화 해설이 붙는다.
  카드 구성은 ① **정답 원리**(`correct_why` — 왜 이 답인가) ② **문항별 도해**(`visual.file`, 있으면; 탭하면 확대 모달, `alt` 캡션) ③ **보기별 오답 이유**(`wrong_why` — 정답을 뺀 ①~④ 3개) ④ **암기 팁**(`tip`) ⑤ **원문 참고 메모**(`note`, 있을 때만).
  기존 **학습실 핵심 요약**과 **기출 원본 해설**(`exp`)은 카드 아래 `details`로 접혀 있고, **AI 질문 복사** 버튼은 그대로 있다.
  도해가 있는 1,602문항(고유 도해 781장, 벡터 SVG), 없는 `none` 유형 251문항은 도해 없이 원리·오답 이유·팁만 표시한다.
  이 카드는 **일반 시험**(`[정답·해설 보기]` 펼침 / `선택하면 바로 정답·해설` ON), **틀린 문제만 복습하기**(보기를 고르면 가장 먼저), **약점 집중 복습**, 결과·오답 노트의 **[해설 보기]**에서 모두 같은 모양으로 열린다.
  확대 모달은 `dxZoom`(✕·뒤로가기로 닫힘) — 도해는 1200px 폭으로 보여 주고 좌우로 밀어 본다.

* **📖 틀린 문제만 복습하기(v1.0.7)**: 회차 시험을 최종 제출한 결과 화면의 주 버튼 **틀린 문제만 복습하기 (N문항)**(오답+미응답)으로 들어간다.
  틀린 문항만 순서대로 다시 풀고(`1 / N` · `복습` 배지), 보기를 고르면 정·오답 배지와 함께 **학습실 핵심 정리 + 그림으로 이해하기 도해**가 바로 열린다(도해를 누르면 크게 보기).
  학습실 주제는 `questions.json`의 `topic`을 학습실 30토픽에 키워드로 연결한다(`study.js`의 `mapRules`/`mapGlobal`, 1,853문항 중 1,847문항 연결, 나머지 6문항은 기출 해설 자동 표시).
  기출 원본 해설(`exp`)은 맨 아래 **원본 해설 보기**로 접혀 있고 AI 질문 복사 버튼도 그 안에 있다. 마지막 문항의 **복습 완료**를 누르면 맞춘 개수·남은 오답을 보여 주고 **남은 오답만 다시 복습**으로 이어진다.
  복습 결과는 `cbt_history`·오답 노트를 건드리지 않아 원래 회차 성적이 그대로 보존된다. 회차 목록 모달의 **이 회차 틀린 것만 복습하기**, 틀린 문항 목록 화면의 같은 버튼으로도 들어간다.
* **💾 자동 저장 · 이어서 풀기(v1.0.7)**: 풀이 중인 회차·문항 번호·선택 답안·남은 시간이 localStorage(`cbt_session`)에 실시간 저장된다(`visibilitychange`·`pagehide`에서도 한 번 더).
* **🎯 약점 집중 복습(v1.0.7)**: 완료한 회차 시험 기록(`cbt_history`의 mode `round`, 구버전은 `wrongIds` 또는 `lastAnswers`로 호환 집계)에서 문항·토픽별 출제/오답 수와 오답률을 계산한다.
  홈과 회차별 풀기(기록) 화면에 카드가 뜨고, **3회차 이상**(서로 다른 회차 3개 또는 총 3회 응시)이면 상위 토픽 5개(오답 건수·오답률)와 **자주 틀리는 문제 집중 복습 (N문항)**(2회 이상 틀린 문항 우선 + 오답률 높은 토픽 문항, 최대 30문항) 버튼이 열린다.
  토픽 행을 누르면 그 토픽에서 틀렸던 문항만 복습 모드로 들어간다. 3회차 미만에는 `현재 N/3회 완료 · 3회차 이상 풀면 자주 틀리는 약점 분석이 열려요` 진행 표시와 함께 **지금까지 틀린 문제 복습하기** 버튼을 바로 쓴다.
  앱을 껐다 열면 홈 맨 위 **이어서 풀기** 배너에 `75회 진행 중 · 48 / 60번 (답변 47개) · 남은 시간`이 뜨고, **이어서 풀기 / 버리기(처음부터)**를 고른다.
  회차 목록에서 풀던 회차를 다시 누르면 **이어서 풀기 / 처음부터 풀기**를 먼저 묻는다. 최종 제출하면 저장본이 자동 삭제된다. 복습 모드 진행도 `cbt_review`에 저장되어 같은 방식으로 이어진다.
* **🖼️ 75회 48번 도해 교체(v1.0.7)**: 스캔 조각이던 `fig/r75_48_q.png`를 KS B ISO 2553(구 KS B 0052) **오목 필릿용접 기호** 벡터 도해(기준선·지시선·직각삼각형·오목 곡선 보조기호)로 새로 그렸다(1000×757). 같은 문항 보기 ① 오타 `블록 필릿용접` → `볼록 필릿용접` 수정. `ins-ndt` 도해 문구 `두께 6.4mm` → `용접 두께 6.4mm (69회 해설)`.
* **🖼️ 그림으로 이해하기 · 전 30토픽(v1.0.6)**: 홈의 그림 카드·학습실 목록 배너·**학습실 모든 30개 주제 상세의 [이 주제를 그림으로 보기]** 한 번으로 해당 주제 도해 카드로 바로 이동한다.
  도해 29장(30주제): 용접공학 11 · 용접재료 6(도해 5, 기존 v1.0.5) · 용접설계시공 5 · 검사·자동화 3 · 공업경영 4.
  챕터 필터 **전체/공학/재료/설계/검사/경영**, 그림 이동 칩, 그림을 누르면 크게 보기(1900px 가로 스크롤).
  두 번째 탭 **함정 OX 96문제**(기존 용접재료 24 + 신규 72)는 O·X를 누르면 바로 정오답과 한 줄 해설, 챕터별 점수 `맞힘 X / N`·`오답만 다시 풀기`·`이 챕터 초기화`. 원문은 `projects/ai-collab-hub/welding/2027-01-01-*-explainer.md`.
* **⚡ 보기 선택 즉시 정오답 피드백 — 기본값 ON(v1.0.6)**: 시험(회차·랜덤·오답만 보기·오답 노트)에서 보기를 고르면 즉시 피드백한다.
  틀리면 선택한 보기에 **빨간 테두리 + `오답이에요` 배지**, 실제 정답은 초록 강조(`정답`), 해설 자동 펼침·`❌ 오답이에요 — 정답은 ③번` 안내. 맞으면 **초록 `정답이에요` 배지**와 해설 펼침.
  화면 아래 **선택하면 바로 정답·해설** 토글이 기본 ON이며, 사용자가 끈 경우 `cbt_exam_auto`에 저장되어 실전처럼 가려서 푼다.
* **🖼️ 그림으로 이해하기 · 용접재료(v1.0.5)**: 홈의 그림 카드(또는 학습실 목록 배너·용접재료 6개 주제 상세의 [이 주제를 그림으로 보기])로 들어간다.
  도해 5주제(철의 변태점 · 열처리 4형제 · 스테인리스 예민화 · 알루미늄과 주철 · 비철 이름표)를 그림 + 핵심 정리 카드로 읽고,
  그림을 누르면 크게(1900px, 가로 스크롤) 볼 수 있다. 두 번째 탭 **함정 OX 24문제**는 O·X를 누르면 바로 정오답과 한 줄 해설이 나오고,
  `맞힘 X / 24` 점수·`오답만 다시 풀기`·`전체 초기화`가 있다. 원문은 `projects/ai-collab-hub/welding/2027-01-01-materials-explainer.md`.
* **문제 풀이 중 정답·해설 보기(v1.0.5)**: 시험 화면 보기 아래의 **[정답·해설 보기]** 를 누르면 제출 전에도 정답 보기 초록 강조·정답 배지·해설 전문·`AI 질문 복사`가 펼쳐진다.
  다시 누르면 접히고(`정답·해설 숨기기`), 다음/이전 문제로 넘어가면 접힌 채로 시작한다. 작은 토글 **선택하면 바로 정답·해설**을 켜면 보기를 고르는 즉시 펼쳐진다.
  답안(`exam.ans`)·채점·OMR·타이머는 건드리지 않는다.
* **📖 학습실(v1.0.4)**: 홈의 **학습실 (최근 기출 원리 공부)** 카드로 들어가 30개 주제를 읽는다.
  과목 필터(전체·용접공학·용접재료·용접설계시공·검사·자동화·공업경영)와 주제 카드의 **최근 N회 출제** 배지가 있고,
  상세 화면은 **① 핵심 원리(왜 그럴까) → ② 시험 함정·공식 → ③ 최근 기출 2~3문항(보기를 눌러 정답·해설 확인)** 순서다.
  하단의 **[이해 완료 ✓]** 토글이 `cbt_study_done`(주제 id → 시각)에 저장되어 홈·목록의 `완료 N / 30` 진도에 반영되고,
  **[이 개념 AI한테 더 쉽게 물어보기 (복사)]** 는 원리·기준·공식을 한글 질문으로 클립보드에 넣는다(미니앱은 `prompt:` 링크도 함께).
  빈도 배지는 `tools/build_study.py`가 최근 11회차(57·59·61·64·66·67·69·72·74·75·78회) 660문항을 주제별 정규식으로 훑어 센 실제 회차 수다.
* 결과 화면의 **틀린 문제 복사하기** — 회차·점수·틀린 문항 번호와 문제 요약을 클립보드에 넣고 토스트로 알린다.
  (미니앱 전용이던 `prompt:` 복습 링크는 독립 웹·APK에서 동작하지 않아 이 버튼으로 바꿨다.)
  앱에서는 `AndroidCBT.copyText()` 네이티브 브리지가 받고, 웹에서는 `navigator.clipboard` → `execCommand` 순서로 시도한다.
* **회차별 오답만 보기(v1.0.3)**: `회차별 풀기`에서 이미 푼 회차를 누르면 모달이 떠 **[틀린 문항만 보기]** 와 **[전체 60문항 풀기]** 를 고른다.
  채점할 때 `cbt_history`의 회차 기록에 `wrongIds`(틀린 문항 ID)와 `lastAnswers`(내가 고른 답)를 함께 저장한다.
  v1.0.3 이전에 푼 기록에는 `wrongIds`가 없어 "이전 버전에서 푼 기록이라 오답 목록이 저장되지 않았어요"를 안내하고 전체 풀기로 보낸다.
  오답만 보기 화면 아래에는 **[틀린 N문항 다시 풀기]**(mode `roundwrong`)와 **[이 회차 전체 풀기]** 가 있다.
* **해설 보기(v1.0.3)**: 결과 화면과 회차 오답만 보기 화면의 모든 문항 카드에 **[해설 보기]** 버튼이 있고, 누르면 원리 해설이 펼쳐진다(다시 누르면 접힘).
  해설은 1,853문항 전부 들어 있다 — 2016~2025년 600문항은 `study/tig-master-welder/20*_용접기능장_기출.md`의 `**해설**`을 그대로 옮겼고,
  2002~2014년 1,193문항은 문항의 주제·보기·정답을 바탕으로 원리와 정답 이유를 새로 썼다(`tools/exp/*.json`).
* **AI 질문 복사(v1.0.3)**: 해설을 펼치면 **[AI한테 추가 설명 질문하기 (복사)]** 가 나온다. 회차·번호·과목·문제·보기·내 답·정답·해설·요청 문장을 클립보드에 넣고
  `복사됐어요! 피클 채팅창에 붙여넣기 하세요` 토스트를 띄운다. 미니앱 빌드(`MINI_APP = true`)에서는 같은 화면에 `prompt:` 링크도 함께 붙는다.
* 저장 키(localStorage): `cbt_history`(응시 기록 300건 · 회차별 `wrongIds`·`lastAnswers` 포함) · `cbt_wrong_ids`(누적 오답) · `cbt_last_wrong`(방금 틀린 문항) · `cbt_study_done`(학습실 이해 완료)
* 앱 뒤로가기(v1.0.1): `window.cbtBack()`이 모달 → OMR → 일시정지 → 시험 나가기 확인 → 결과 → 회차 목록 순으로 되돌리고,
  학습실은 **상세 → 목록 → 홈** 순으로 되돌린다. 홈에서는 `cbtIsHome()` 이 `true`가 된다. `renderLayers()`가 그릴 때마다 `AndroidCBT.setAtHome()`으로 네이티브에 알린다.
* 앱은 홈에서도 바로 끄지 않는다 — `"한 번 더 누르면 종료됩니다"` 안내 뒤 **2초 안에 다시 누를 때만** 종료한다.
  예측 뒤로가기(Android 13+)가 콜백을 우회하지 않도록 매니페스트에 `android:enableOnBackInvokedCallback="false"`를 둔다.
  (v1.0.0은 `isEnabled = false` + `onBackPressedDispatcher.onBackPressed()` 로 넘겨 앱이 곧바로 꺼졌다.)

## 빌드 (안드로이드)

```bash
export JAVA_HOME=/workspace/.cache/android-build/jdk-17.0.21.1+2
export ANDROID_HOME=/workspace/.cache/android-build/sdk
export GRADLE_USER_HOME=/workspace/.cache/android-build/gradle-home
cd projects/welding-cbt/android-app
/workspace/.cache/android-build/gradle-8.4/bin/gradle assembleRelease --no-daemon
```

* `preBuild`의 `syncWebAssets`가 `projects/welding-cbt/`의 `index.html · data.js · study.js · 아이콘 · 매니페스트`를
  `app/src/main/assets/www/`로 복사한다. **웹을 고치고 다시 빌드하면 앱에도 그대로 반영**된다.
* 산출물: `app/build/outputs/apk/release/app-release.apk`

### 서명 키 (잃어버리면 업데이트 불가)

* 키스토어: `android-app/.signing/weldingcbt-release.jks` (PKCS12, 별칭 `weldingcbt-release`, 유효 2054-04-23까지)
* 비밀번호·경로: `android-app/keystore.properties` (600, git 제외)
* 인증서 SHA-256: `73:4D:B7:B8:B1:0D:9F:4E:79:D5:A4:B3:B8:69:E0:C4:97:C6:06:B1:E4:B8:AB:2B:00:8D:E0:1C:69:B1:DE:17`
* 이 두 파일은 저장소에 올리지 않는다. 따로 백업해 두어야 같은 앱으로 다음 버전을 올릴 수 있다.

## 회차를 추가할 때

1. `questions.json`의 `questions` 배열에 문항 추가 (`rounds`에도 회차 추가)
2. `python3 pack.py` → `data.js` 재생성 (그림은 `../welding-cbt/fig/`, 앱 폴더 안 `fig/`)
3. 학습실 원고를 고쳤으면 `python3 tools/build_study.py` → `study.js` 재생성
4. 웹: `git commit && git push` / 앱: `versionCode`+1, `versionName` 올려 다시 빌드

## 데이터 출처와 검증

* 2002~2014년 공개 기출 **20회차 1,200문항** — 공단 공개 기출 PDF에서 문제·보기·정답 추출.
  정답은 PDF 정답표와 **1,193문항 전수 대조, 불일치 0건**.
* 2015년 제57회 **60문항** — 교재 사진으로 복원.
* 합계 **31회차 1,853문항**(그림 문항 77개 · 그림 183장) — **전 문항 해설 수록**.
