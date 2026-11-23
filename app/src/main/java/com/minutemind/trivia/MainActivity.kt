package com.minutemind.trivia

import android.app.Activity
import android.os.Bundle
import android.graphics.Color
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient

/** Offline premium trivia UI, delivered from bundled app assets. */
class MainActivity : Activity() {
    private lateinit var game: WebView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = Color.rgb(10, 16, 32)
        window.navigationBarColor = Color.rgb(10, 16, 32)
        game = WebView(this).apply {
            setBackgroundColor(Color.rgb(7, 11, 29))
            settings.apply {
                javaScriptEnabled = true
                domStorageEnabled = true
                allowFileAccess = true
                allowContentAccess = false
                allowFileAccessFromFileURLs = false
                allowUniversalAccessFromFileURLs = false
                mediaPlaybackRequiresUserGesture = true
                builtInZoomControls = false
                displayZoomControls = false
            }
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                    val url = request?.url?.toString() ?: return true
                    // The app is intentionally offline: don't navigate to remote or unknown URLs.
                    return !url.startsWith("file:///android_asset/app/")
                }
            }
            webChromeClient = WebChromeClient()
            loadUrl("file:///android_asset/app/index.html")
        }
        setContentView(game)
    }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        game.evaluateJavascript("typeof state !== 'undefined' && state.page !== 'home'") { isInsideGame ->
            if (isInsideGame == "true") {
                game.evaluateJavascript("nav('home')", null)
            } else {
                finish()
            }
        }
    }

    override fun onPause() { game.onPause(); super.onPause() }
    override fun onResume() { super.onResume(); game.onResume() }
    override fun onDestroy() { game.destroy(); super.onDestroy() }
}
