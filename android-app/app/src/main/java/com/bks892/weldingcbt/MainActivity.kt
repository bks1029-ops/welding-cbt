package com.bks892.weldingcbt

import android.annotation.SuppressLint
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.util.Log
import android.view.ViewGroup
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.webkit.WebViewAssetLoader

/**
 * 용접기능장 CBT — projects/welding-cbt 의 정적 웹앱을 앱 안에서 그대로 띄운다.
 *
 * · 로컬 애셋: https://appassets.androidplatform.net/assets/www/index.html (WebViewAssetLoader)
 *   — 문제 1,253문항·그림 137장이 앱 안에 들어 있어 비행기·지하에서도 바로 풀린다.
 * · 저장: localStorage(응시 기록·오답 노트·이어 풀기)가 앱 전용 저장소에 남는다.
 * · 복사: 결과 화면의 「틀린 문제 복사하기」를 네이티브 클립보드로 넘긴다(AndroidCBT.copyText).
 * · 뒤로가기: 웹의 cbtBack() 이 화면을 한 단계 되돌린다. 홈에서도 바로 끄지 않고
 *   "한 번 더 누르면 종료됩니다" 안내 뒤 2초 안에 다시 누를 때만 앱을 닫는다.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var container: FrameLayout
    private lateinit var webView: WebView

    /** 웹이 마지막으로 알려온 "지금 홈 화면" 여부. */
    @Volatile private var atHome = false

    /** 마지막 뒤로가기(종료 안내) 시각 — 이중 종료 판정용. */
    private var lastBackPressAt = 0L

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        container = FrameLayout(this)
        container.setBackgroundColor(Color.parseColor("#EEF1F6"))
        setContentView(container, ViewGroup.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT
        ))
        setupInsets()

        webView = WebView(this)
        webView.setBackgroundColor(Color.parseColor("#EEF1F6"))
        container.addView(
            webView,
            FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT)
        )
        if (BuildConfig.DEBUG) WebView.setWebContentsDebuggingEnabled(true)

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true          // localStorage — 응시 기록·오답 노트에 필수
            databaseEnabled = true
            allowFileAccess = false
            allowContentAccess = false
            javaScriptCanOpenWindowsAutomatically = false
            setSupportZoom(true)              // 작은 그림 문항을 손가락으로 확대해 본다
            builtInZoomControls = true
            displayZoomControls = false
            textZoom = 100                    // 기기 글자 크기로 표가 깨지지 않게
            cacheMode = WebSettings.LOAD_DEFAULT
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
        }

        webView.addJavascriptInterface(Bridge(), "AndroidCBT")

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
                return assetLoader.shouldInterceptRequest(request.url)
            }

            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val url = request.url
                if (url.host == "appassets.androidplatform.net") return false
                // 앱 밖 링크(다운로드 페이지·문의)는 브라우저로 — 시험 화면이 다른 사이트로 바뀌지 않게.
                return try {
                    startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url.toString())))
                    true
                } catch (e: Exception) {
                    true
                }
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(message: android.webkit.ConsoleMessage?): Boolean {
                message?.let { Log.d(TAG, "[web] ${it.message()}") }
                return true
            }
        }

        webView.loadUrl(ENTRY_URL)

        // 휴대폰 뒤로가기 — 웹 화면이 한 단계 되돌아갈 수 있으면 그쪽이 먼저다.
        // 이 콜백은 끝까지 살려 둔다(isEnabled=false 로 껐다 켜지 않는다). 예전처럼 껐다가
        // onBackPressedDispatcher.onBackPressed() 로 넘기면 targetSdk 36 · 예측 뒤로가기에서
        // 콜백이 없는 것으로 처리돼 앱이 곧바로 꺼졌다.
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                val now = SystemClock.elapsedRealtime()
                // 홈이라는 것을 이미 알고 있으면 두 번째 누름을 바로 종료로 처리한다.
                if (atHome && lastBackPressAt != 0L && now - lastBackPressAt <= EXIT_WINDOW_MS) {
                    lastBackPressAt = 0L
                    finish()
                    return
                }
                webView.evaluateJavascript(BACK_JS) { result ->
                    // "1" = 웹이 화면을 한 단계 되돌렸다(모달·OMR·일시정지·시험·결과·회차 목록)
                    if (result?.trim()?.trim('"') == "1") {
                        lastBackPressAt = 0L
                        return@evaluateJavascript
                    }
                    // "0" = 홈 화면. 바로 finish() 하지 않고 한 번 더 누를 때만 닫는다.
                    val pressedAt = SystemClock.elapsedRealtime()
                    if (lastBackPressAt != 0L && pressedAt - lastBackPressAt <= EXIT_WINDOW_MS) {
                        lastBackPressAt = 0L
                        finish()
                    } else {
                        lastBackPressAt = pressedAt
                        Toast.makeText(
                            this@MainActivity,
                            getString(R.string.back_again_to_exit),
                            Toast.LENGTH_SHORT
                        ).show()
                    }
                }
            }
        })

        syncHomeState()
    }

    /** 홈 여부를 웹에서 받아 둔다 — 뒤로가기 판정과 종료 안내 문구에 쓴다. */
    private fun syncHomeState() {
        webView.evaluateJavascript(HOME_JS) { atHome = it?.trim()?.trim('"') == "1" }
    }

    override fun onResume() {
        super.onResume()
        lastBackPressAt = 0L   // 앱으로 돌아오면 종료 대기는 처음부터
        syncHomeState()
    }

    /** Android 15+ edge-to-edge 대응 — 상태바·내비바·키보드 높이만큼 여백을 준다. */
    private fun setupInsets() {
        ViewCompat.setOnApplyWindowInsetsListener(container) { view, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
            )
            val ime = insets.getInsets(WindowInsetsCompat.Type.ime())
            view.setPadding(bars.left, bars.top, bars.right, maxOf(bars.bottom, ime.bottom))
            WindowInsetsCompat.CONSUMED
        }
    }

    /** 웹 → 네이티브: 클립보드 복사 */
    private inner class Bridge {
        @JavascriptInterface
        fun copyText(text: String) {
            runOnUiThread {
                try {
                    val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                    cm.setPrimaryClip(ClipData.newPlainText("용접기능장 CBT · 틀린 문제", text))
                } catch (e: Exception) {
                    Log.w(TAG, "클립보드에 복사하지 못했습니다", e)
                }
            }
        }

        @JavascriptInterface
        fun toast(message: String) {
            runOnUiThread { Toast.makeText(this@MainActivity, message, Toast.LENGTH_SHORT).show() }
        }

        /** 웹이 화면을 그릴 때마다 홈 여부를 알려 준다(render/renderLayers). */
        @JavascriptInterface
        fun setAtHome(home: Boolean) {
            atHome = home
        }
    }

    override fun onPause() {
        super.onPause()
        // 앱을 벗어날 때 이어 풀기 상태를 확실히 남긴다(시험 중이면 세션이 저장된다).
        webView.evaluateJavascript("try{saveSession()}catch(e){}", null)
    }

    companion object {
        private const val TAG = "WeldingCBT"
        private const val ENTRY_URL = "https://appassets.androidplatform.net/assets/www/index.html"

        /** 두 번째 뒤로가기로 앱을 닫는 시간 창(2초). */
        private const val EXIT_WINDOW_MS = 2000L

        private const val BACK_JS =
            "(function(){try{return (window.cbtBack && window.cbtBack())?'1':'0'}catch(e){return '0'}})()"

        private const val HOME_JS =
            "(function(){try{return (window.cbtIsHome && window.cbtIsHome())?'1':'0'}catch(e){return '0'}})()"
    }
}
