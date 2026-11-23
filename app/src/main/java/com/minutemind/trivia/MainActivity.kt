package com.minutemind.trivia

import android.annotation.SuppressLint
import android.app.Activity
import android.graphics.Color
import android.os.Bundle
import android.os.SystemClock
import android.util.Log
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import com.google.android.gms.ads.AdError
import com.google.android.gms.ads.AdRequest
import com.google.android.gms.ads.FullScreenContentCallback
import com.google.android.gms.ads.LoadAdError
import com.google.android.gms.ads.MobileAds
import com.google.android.gms.ads.OnUserEarnedRewardListener
import com.google.android.gms.ads.interstitial.InterstitialAd
import com.google.android.gms.ads.interstitial.InterstitialAdLoadCallback
import com.google.android.gms.ads.rewarded.RewardedAd
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback
import com.google.android.ump.ConsentInformation
import com.google.android.ump.ConsentRequestParameters
import com.google.android.ump.UserMessagingPlatform

/** Offline game inside WebView, with native UMP and Mobile Ads SDK integration. */
class MainActivity : Activity() {
    private lateinit var game: WebView
    private lateinit var consentInformation: ConsentInformation
    private var rewardedAd: RewardedAd? = null
    private var interstitialAd: InterstitialAd? = null
    private var adsInitialized = false
    private var rewardedLoading = false
    private var interstitialLoading = false
    private var adOnScreen = false
    private var lastInterstitial = 0L

    companion object {
        private const val TAG = "MinuteMindAds"
        private const val INTERSTITIAL_GAP_MS = 90_000L
    }

    /** No untrusted parameters are accepted over the JavaScript bridge. */
    inner class GameAdsBridge {
        @JavascriptInterface
        fun watchAdForHint() = runOnUiThread { showRewardedHint() }

        @JavascriptInterface
        fun betweenRounds() = runOnUiThread { showInterstitialOrContinue() }

        @JavascriptInterface
        fun privacyOptions() = runOnUiThread { showPrivacyOptions() }

        @JavascriptInterface
        fun requestStatus() = runOnUiThread { sendStatus() }
    }

    @SuppressLint("SetJavaScriptEnabled")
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
            // Only first-party bundled content is loaded. Never expose this bridge to a remote page.
            addJavascriptInterface(GameAdsBridge(), "MinuteMindAds")
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                    val url = request?.url?.toString() ?: return true
                    return !url.startsWith("file:///android_asset/app/")
                }
                override fun onPageFinished(view: WebView?, url: String?) {
                    super.onPageFinished(view, url)
                    sendStatus()
                }
            }
            webChromeClient = WebChromeClient()
            loadUrl("file:///android_asset/app/index.html")
        }
        setContentView(game)
        consentInformation = UserMessagingPlatform.getConsentInformation(this)
        requestConsentOnLaunch()
    }

    private fun requestConsentOnLaunch() {
        val params = ConsentRequestParameters.Builder().build()
        consentInformation.requestConsentInfoUpdate(this, params, {
            sendStatus()
            UserMessagingPlatform.loadAndShowConsentFormIfRequired(this) { error ->
                if (error != null) Log.w(TAG, "Consent form: ${error.message}")
                sendStatus()
                maybeInitializeAds()
            }
        }, { error ->
            Log.w(TAG, "Consent update: ${error.message}")
            sendStatus()
            // A saved valid decision may allow ads even when the refresh failed.
            maybeInitializeAds()
        })
    }

    private fun maybeInitializeAds() {
        if (adsInitialized || !consentInformation.canRequestAds()) return
        adsInitialized = true // prevent duplicate initialization and ad requests
        Thread {
            MobileAds.initialize(this) {
                runOnUiThread {
                    if (!isFinishing && !isDestroyed) {
                        loadRewarded()
                        loadInterstitial()
                        sendStatus()
                    }
                }
            }
        }.start()
    }

    private fun loadRewarded() {
        if (!adsInitialized || rewardedLoading || rewardedAd != null) return
        rewardedLoading = true
        RewardedAd.load(this, AdConfig.rewardedUnitId, AdRequest.Builder().build(),
            object : RewardedAdLoadCallback() {
                override fun onAdLoaded(ad: RewardedAd) {
                    rewardedLoading = false
                    rewardedAd = ad
                    sendStatus()
                }
                override fun onAdFailedToLoad(error: LoadAdError) {
                    rewardedLoading = false
                    rewardedAd = null
                    Log.w(TAG, "Rewarded test ad unavailable: ${error.message}")
                    sendStatus()
                }
            })
    }

    private fun loadInterstitial() {
        if (!adsInitialized || interstitialLoading || interstitialAd != null) return
        interstitialLoading = true
        InterstitialAd.load(this, AdConfig.interstitialUnitId, AdRequest.Builder().build(),
            object : InterstitialAdLoadCallback() {
                override fun onAdLoaded(ad: InterstitialAd) {
                    interstitialLoading = false
                    interstitialAd = ad
                }
                override fun onAdFailedToLoad(error: LoadAdError) {
                    interstitialLoading = false
                    interstitialAd = null
                    Log.w(TAG, "Interstitial test ad unavailable: ${error.message}")
                }
            })
    }

    private fun showRewardedHint() {
        if (adOnScreen) {
            emit("unavailable()")
            emit("adClosed()")
            return
        }
        val ad = rewardedAd
        if (ad == null || !consentInformation.canRequestAds()) {
            emit("unavailable()")
            emit("adClosed()")
            if (ad == null) loadRewarded()
            return
        }
        rewardedAd = null // never show the same ad twice
        adOnScreen = true
        var rewardEarned = false
        ad.fullScreenContentCallback = object : FullScreenContentCallback() {
            override fun onAdDismissedFullScreenContent() {
                adOnScreen = false
                // Only award when the SDK confirmed the full rewarded event.
                if (rewardEarned) emit("earnedHint()") else emit("unavailable()")
                emit("adClosed()")
                loadRewarded()
                sendStatus()
            }
            override fun onAdFailedToShowFullScreenContent(error: AdError) {
                adOnScreen = false
                emit("unavailable()")
                emit("adClosed()")
                loadRewarded()
                sendStatus()
            }
        }
        sendStatus()
        ad.show(this, OnUserEarnedRewardListener {
            rewardEarned = true
        })
    }

    private fun showInterstitialOrContinue() {
        val ad = interstitialAd
        val now = SystemClock.elapsedRealtime()
        if (adOnScreen || ad == null || !consentInformation.canRequestAds() ||
            now - lastInterstitial < INTERSTITIAL_GAP_MS) {
            emit("roundTransitionComplete()")
            if (ad == null) loadInterstitial()
            return
        }
        interstitialAd = null
        adOnScreen = true
        var advanced = false
        fun continueOnce() {
            if (!advanced) {
                advanced = true
                emit("roundTransitionComplete()")
            }
        }
        ad.fullScreenContentCallback = object : FullScreenContentCallback() {
            override fun onAdShowedFullScreenContent() {
                lastInterstitial = SystemClock.elapsedRealtime()
            }
            override fun onAdDismissedFullScreenContent() {
                adOnScreen = false
                continueOnce()
                loadInterstitial()
            }
            override fun onAdFailedToShowFullScreenContent(error: AdError) {
                adOnScreen = false
                continueOnce()
                loadInterstitial()
            }
        }
        ad.show(this)
    }

    private fun showPrivacyOptions() {
        if (consentInformation.privacyOptionsRequirementStatus !=
            ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED) return
        UserMessagingPlatform.showPrivacyOptionsForm(this) { error ->
            if (error != null) Log.w(TAG, "Privacy options: ${error.message}")
            sendStatus()
            maybeInitializeAds()
        }
    }

    private fun sendStatus() {
        if (!::game.isInitialized || !::consentInformation.isInitialized) return
        val ready = rewardedAd != null && !adOnScreen
        val privacy = consentInformation.privacyOptionsRequirementStatus ==
            ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED
        emit("status(${ready}, ${privacy}, ${!AdConfig.liveAds})")
    }

    private fun emit(event: String) {
        if (!::game.isInitialized) return
        // Event strings are hardcoded by our native app; no user input is evaluated here.
        game.evaluateJavascript("window.MinuteMindNativeAds && window.MinuteMindNativeAds.$event", null)
    }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        game.evaluateJavascript("typeof state !== 'undefined' && state.page !== 'home'") { inside ->
            if (inside == "true") game.evaluateJavascript("nav('home')", null) else finish()
        }
    }

    override fun onPause() { game.onPause(); super.onPause() }
    override fun onResume() { super.onResume(); game.onResume() }
    override fun onDestroy() {
        rewardedAd = null
        interstitialAd = null
        game.removeJavascriptInterface("MinuteMindAds")
        game.destroy()
        super.onDestroy()
    }
}
