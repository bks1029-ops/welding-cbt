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
| 버전 | versionCode `3` · versionName `1.0.2` |
| SDK | minSdk 24 · targetSdk 36 · compileSdk 36 |
| APK | `downloads/welding-cbt-v1.0.2.apk` (6.01MB · SHA-256 `d8f83b6bd4a60332cfdea87a7b54bde62e94d31c6fa11448eed562dc3c359e7a`) |
| 진입 화면 | `https://appassets.androidplatform.net/assets/www/index.html` (WebViewAssetLoader) |

## 파일

| 경로 | 내용 |
| --- | --- |
| `index.html` | 화면 전체(HTML+CSS+JS 한 파일). `data.js`를 `<script>`로 읽는다 |
| `data.js` | `questions.json` + 그림 137장(base64) — `pack.py`가 만든다 |
| `questions.json` | 문항 원본(편집용). 회차를 추가하면 `pack.py`로 `data.js` 재생성 |
| `pack.py` | `questions.json` → `data.js` (그림 인라인) |
| `download.html` | 설치 안내 페이지(APK 내려받기·아이폰 웹 안내) |
| `privacy.html` | 개인정보처리방침 |
| `favicon.svg` · `icon-*.png` · `manifest.webmanifest` | 아이콘·PWA 매니페스트 |
| `tools/make_icons.py` | 아이콘 일괄 생성(웹 PNG + 안드로이드 mipmap) |
| `tools/verify-web.py` | Playwright 검증 — 31회차·1,853문항·새 회차 그림 표시·오답 복사·뒤로가기·콘솔 오류 (`--live` 로 배포본 확인) |
| `tools/verify-back.py` | 뒤로가기(cbtBack) 집중 검증 — 홈/회차/시험/일시정지/OMR/결과 (`--live` 가능) |
| `tools/verify-apk-assets.py` | APK 안의 index.html·data.js 가 저장소와 같은지, 앱 브리지로 복사가 넘어가는지 |
| `android-app/` | 안드로이드 앱 소스(웹 파일을 assets로 복사해 빌드) |
| `downloads/` | 배포한 APK 보관 |

## 웹/앱 공통 동작

* 결과 화면의 **틀린 문제 복사하기** — 회차·점수·틀린 문항 번호와 문제 요약을 클립보드에 넣고 토스트로 알린다.
  (미니앱 전용이던 `prompt:` 복습 링크는 독립 웹·APK에서 동작하지 않아 이 버튼으로 바꿨다.)
  앱에서는 `AndroidCBT.copyText()` 네이티브 브리지가 받고, 웹에서는 `navigator.clipboard` → `execCommand` 순서로 시도한다.
* 저장 키(localStorage): `cbt_history`(응시 기록 300건) · `cbt_wrong_ids`(누적 오답) · `cbt_last_wrong`(방금 틀린 문항)
* 앱 뒤로가기(v1.0.1): `window.cbtBack()`이 모달 → OMR → 일시정지 → 시험 나가기 확인 → 결과 → 회차 목록 순으로 되돌리고,
  홈에서는 `cbtIsHome()` 이 `true`가 된다. `renderLayers()`가 그릴 때마다 `AndroidCBT.setAtHome()`으로 네이티브에 알린다.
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

* `preBuild`의 `syncWebAssets`가 `projects/welding-cbt/`의 `index.html · data.js · 아이콘 · 매니페스트`를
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
3. 웹: `git commit && git push` / 앱: `versionCode`+1, `versionName` 올려 다시 빌드

## 데이터 출처와 검증

* 2002~2014년 공개 기출 **20회차 1,200문항** — 공단 공개 기출 PDF에서 문제·보기·정답 추출.
  정답은 PDF 정답표와 **1,193문항 전수 대조, 불일치 0건**.
* 2015년 제57회 **60문항** — 교재 사진으로 복원(이 60문항만 해설 수록).
* 합계 **21회차 1,253문항**, 그림 있는 문항 58개 — 문제 그림 34 + 보기 그림 26(겹침 2), 그림 파일 137장.
