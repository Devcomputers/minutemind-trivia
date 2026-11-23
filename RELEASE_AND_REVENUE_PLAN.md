# MinuteMind: Publishing and Revenue Plan

## Positioning, not a promise of rankings

The general trivia market is competitive. Our proposed differentiation is a 60-second micro-trivia format plus daily habit, approachable knowledge, clear explanations and a polished no-paywall experience. Ranking #1, 'low competition', paid acquisition performance, earnings, and high demand for a specific title cannot be guaranteed without up-to-date keyword research and user testing in the USA and UK.

Research references (checked 2026-11-23):
- US trivia chart: https://www.appbrain.com/stats/google-play-rankings/top_free/trivia/us
- UK trivia chart: https://www.appbrain.com/stats/google-play-rankings/top_free/trivia/gb
- Existing daily quiz competitor: https://play.google.com/store/apps/details?id=de.knowdown
- OpenTDB license: https://opentdb.com/api_config.php
- Android submission target API requirements: https://developer.android.com/google/play/requirements/target-sdk

## Monetization that respects players

**Not included in prototype yet.** Implementation should include:

- Opt-in rewarded ad after a round for an optional bonus, cosmetic item or extra play option. Deliver rewards only after confirmed callbacks.
- One interstitial at a natural break, e.g. between completed rounds, with a conservative frequency cap (start with no more than one every 3 completed rounds and measure retention). Never place full-screen ads mid-question.
- No deceptive buttons or artificial forced wait times.
- Keep first-session onboarding and first game ad-light.

Official docs:
- Google Mobile Ads Android: https://developers.google.com/admob/android/quick-start
- Google test ads: https://developers.google.com/admob/android/test-ads
- Google UMP privacy/consent: https://developers.google.com/admob/android/privacy
- UK/EEA publisher consent: https://developers.google.com/admob/android/privacy/gdpr

**Ad metrics to measure**: daily active users (DAU), day-1/day-7 retention, games per active user, average session time, ad opportunities, ad fill, eCPM, revenue per DAU, store listing conversion and crashes. Example arithmetic only: 1,000 DAU × 2 ad impressions/DAU × $2 example eCPM ÷ 1,000 = $4/day before effects of fill/region/format. That is only an illustrative scenario, not an earnings forecast or current rate.

## Release gates

- Unique package name, signing key backup, privacy policy and support email.
- Editorially reviewed question bank: 8,000 structurally valid items are present, but many are automatically templated or derived from a small factual seed and require accuracy and variety review; maintain per-question citations, status and reviewed date.
- Approved licensing/attribution for any third-party online content.
- Age rating/target audience appropriate to the gameplay and advertising plan.
- No SDK ads until a functioning consent/privacy path and reviewed data declarations are in place.
- Test ads only while developing; switch to your own verified AdMob IDs after review.
- Test on narrow phones, large phones, tablets, slow connections, airplane mode, Android background/resume and device rotation.
- Publish a signed AAB and complete Play Console testing and production-access requirements.
- Use clean ASO metadata; avoid trademark confusion and false claims such as "unlimited unique questions" when the database is finite.
