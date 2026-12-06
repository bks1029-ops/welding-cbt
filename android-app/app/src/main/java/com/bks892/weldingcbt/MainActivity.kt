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
 * · 뒤로가기: 웹의 cbtBack() 이 화면을 한 단계 되돌리고, 홈에서만 앱을 닫는다.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var container: FrameLayout
    private lateinit var webView: WebView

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
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                webView.evaluateJavascript(BACK_JS) { result ->
                    if (result?.contains("1") != true) {
                        isEnabled = false
                        onBackPressedDispatcher.onBackPressed()
                    }
                }
            }
        })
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
    }

    override fun onPause() {
        super.onPause()
        // 앱을 벗어날 때 이어 풀기 상태를 확실히 남긴다(시험 중이면 세션이 저장된다).
        webView.evaluateJavascript("try{saveSession()}catch(e){}", null)
    }

    companion object {
        private const val TAG = "WeldingCBT"
        private const val ENTRY_URL = "https://appassets.androidplatform.net/assets/www/index.html"
        private const val BACK_JS =
            "(function(){try{return (window.cbtBack && window.cbtBack())?'1':'0'}catch(e){return '0'}})()"
    }
}
