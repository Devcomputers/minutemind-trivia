# MinuteMind Trivia — Premium Visual Edition 0.3

## Included

- Android Studio Kotlin + Jetpack Compose source project.
- 8,000 built-in offline question/challenge records: 1,000 each for World, Science, History, Technology, Nature, Sports, Film & TV and Everyday.
- A new illustrated game interface, hero and daily challenge cards, image-backed topic selections, mascot quiz feedback, result artwork, progress display and an in-app 29-art gallery.
- Reusable images in `app/src/main/res/drawable/`: 29 optimized WebP assets plus a clean 512×512 PNG launcher icon. Original source artwork is included in the separate artwork ZIP.
- 50/50, +15 seconds in Quick Play, and Skip, each available once per round. These are not purchasable boosts and have no real-money value.
- Local coin/streak/score storage. No sign-in necessary.
- Optional Open Trivia DB integration from the previous prototype. Internet access for that optional service depends on external uptime.

## How to open the Android project

1. Extract the Android source ZIP.
2. In **Android Studio**, choose **Open** and select the `MinuteMindTrivia` folder containing `settings.gradle.kts`.
3. Gradle 8.13 and Android SDK 36 are specified. Dependencies require a working Gradle/Android Studio installation and Internet access for first sync.
4. **Important:** The Gradle wrapper executable/JAR is *not* bundled. If Android Studio cannot sync, point it to an installed compatible Gradle or generate wrapper files using an installed Gradle 8.13 (`gradle wrapper --gradle-version 8.13`).
5. Run an emulator/device with Android 8.0 (API 26) or higher. Check all screen sizes, notch safe areas, low-memory devices and dark theme readability.
6. Package and sign an AAB only after completing testing and launch requirements.

## How to view the finished web prototype

The separate `MinuteMind_Premium_Playable.html` opens offline in Chrome/Edge. It contains images and questions inline, so it needs no local server. It is a *companion web implementation*, not a compiled Android app.

## Artwork mapping

- Homepage: `brain_hero`, `streak` and eight `world/science/history/technology/nature/sports/film/everyday` icons.
- Quiz: `bg_quiz`, `thinking_mascot`, `happy_mascot`, `splash_mascot`, `fifty`, `time`, and `skip`.
- Results: `bg_results`, `victory_mascot`, `winking_mascot` and `medal`.
- Artwork gallery: all 29 images. Includes bonus reward, coin, trophy, badge, extra life and other mascot visuals.
- Launcher: a clean mascot-derived icon, **not** the user-supplied concept crop containing misspelled text.

## Not yet production ready

- There was **no successful Android compile, APK/AAB build or emulator/device QA** in the authoring environment; verify Android Studio/Kotlin API compatibility locally.
- The generated question database passed structural checks, but thousands of items have not been independently fact-checked, varied, or editorially reviewed. This is a development test inventory.
- 8,000 distinct question texts are finite. Randomization and seen-item tracking reduce repeats, but the game cannot promise infinite unique content.
- AdMob, UMP consent, Data Safety disclosures, privacy policy and a content-reporting/editorial-update system are not yet implemented. No advertising revenue is generated.
- Extra-life/award illustrations are present in the gallery, but achievements and a life-loss mechanic have not been implemented as unlockable game systems.
- If using CC BY-SA questions via Open Trivia DB, comply with attribution and licence conditions and confirm commercial reuse requirements.

## Question review

Run `python tools/validate_questions.py` for automated structural checks. This tool does not verify factual correctness or cultural suitability.
