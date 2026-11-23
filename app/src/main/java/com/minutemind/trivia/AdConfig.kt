package com.minutemind.trivia

/**
 * Google sample ad units are always used for debug builds.
 * The production IDs below are inactive until a signed release is deliberately
 * built with -PadmobLiveAds=true and all release/consent checks are complete.
 */
internal object AdConfig {
    private const val TEST_REWARDED = "ca-app-pub-3940256099942544/5224354917"
    private const val TEST_INTERSTITIAL = "ca-app-pub-3940256099942544/1033173712"

    // From the owner's AdMob screens. Ad unit IDs are public identifiers, not passwords.
    private const val LIVE_REWARDED = "ca-app-pub-1991930087957589/6902766254"
    private const val LIVE_INTERSTITIAL = "ca-app-pub-1991930087957589/6930686413"

    val liveAds: Boolean get() = !BuildConfig.DEBUG && BuildConfig.LIVE_ADS
    val rewardedUnitId: String get() = if (liveAds) LIVE_REWARDED else TEST_REWARDED
    val interstitialUnitId: String get() = if (liveAds) LIVE_INTERSTITIAL else TEST_INTERSTITIAL
}
