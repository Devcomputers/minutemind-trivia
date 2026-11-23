# MinuteMind Trivia — Android Studio source (prototype 0.2)

**8,000 built-in offline questions/challenges in eight categories (1,000 each)** plus optional online replenishment. Kotlin / Jetpack Compose source. Browser game preview distributed separately.

## What changed in the 8,000-question edition

- Exactly 1,000 items each in World, Science, History, Technology, Nature, Sports, Film & TV, and Everyday.
- Includes the original 120 starter questions, factual questions from structured data, a hand-seeded timeline of notable events and film/TV premiere years, animal classifications, and **rule-based math/logic challenges** using science, technology, sports, and personal-finance situations.
- **Important:** Much of the new inventory is programmatically assembled from a relatively small set of question formats. It is NOT a collection of 8,000 separately written, independently fact-checked trivia facts. It is suitable for technical gameplay testing but requires human editorial work on accuracy, variety, difficulty, sourcing, stale information, and localization before commercial release.
- Every included question has 4 answer options, a correct answer, an explanation, a stable content-derived identifier, and a category. A lint tool checks structural validity (not factual accuracy).
- Shuffle selection across category and Quick Play rounds. **All previously served offline question IDs are remembered on the device** until the relevant finite category pool is exhausted, including rounds that the player abandons.
- When the requested category runs low, the app tries the online Open Trivia DB (where applicable) and begins another shuffled local cycle if there still are not enough questions. **This is not an infinite inventory of unique questions.**
- Same approach in the companion HTML preview, where previously served IDs are remembered in browser storage, when available.

## Game features

- Premium-style dark interface, category cards, responsive layouts, answer feedback/explanations.
- Quick Play: 10 questions, 60 seconds; the timer pauses while feedback is displayed.
- Daily Challenge: 10 questions, reward on first completion of the day and streak tracking.
- Category Play: 8 categories, 1,000 offline questions/challenges each.
- Coins, score, progress and best scores saved locally. No sign-in or backend required.
- Open Trivia DB online content, subject to service availability, inventory limits, rate limits and attribution.

## Open and test on Windows

1. Extract `MinuteMind_Trivia_8000_Question_Android_Source.zip` and open its project folder (containing `settings.gradle.kts`) in Android Studio.
2. Allow Android Studio to sync dependencies and install required Android SDK 36.
3. The Gradle wrapper scripts and JAR are not included in the archive. If needed, generate wrapper files using an installed Gradle 8.13 (`gradle wrapper --gradle-version 8.13`), or point Android Studio to a compatible installed Gradle.
4. Use an Android emulator (API 26+) or a connected Android phone to run the app.
5. Before any store release: fix the package name, create a keystore and a signed AAB, test on hardware, add an appropriate privacy policy, age rating, ad consent and disclosures, and complete the content-review checklist.

Toolchain specified in this prototype: Android Gradle Plugin 8.13.2, Kotlin/Compose Compiler 2.2.20, Compose BOM 2026.02.01, compile/target SDK 36. **No Android build, APK, AAB, emulator test or signed release was produced in this environment.**

## Database and build scripts

- `app/src/main/assets/questions.json`: full 8,000-item offline JSON array (UTF-8).
- `tools/original_120.json`: preserved first 120 starter questions.
- `tools/build_question_bank.py`: reproducible generator based on structured data and arithmetic templates; requires Python with `countryinfo`, `pycountry` and `rdkit` to **regenerate**. These packages are not needed to *run* the Android app.
- `tools/validate_questions.py`: validates categories, IDs, uniqueness of stems, answer options, and explanation presence; does not fact-check.
- `tools/update_preview.py`: syncs the current JSON to the standalone HTML file (default path `/mnt/data/MinuteMind_Playable_Preview.html` in the provided working environment).
- `tools/test_preview.py`: headless browser smoke test; requires Python Playwright and Chromium and uses an in-memory storage substitute because this test environment blocks file / localhost navigation.
- `QUESTION_AUTHORING.md`: content quality and question-format rules.

Run structural checks after adding material:

```bash
python tools/validate_questions.py
```

## Licensing and content review

- Starter questions and the generated scenario questions are supplied for this prototype; generated descriptions rely partly on reference datasets and a manually drafted fact list.
- The local CountryInfo snapshot and period-table reference can be incomplete or out of date; independently verify country capitals, currencies, names, film release years and historical dates before publishing. Fact verification and source audits are mandatory for a commercial game.
- Open Trivia DB questions fetched live are licensed CC BY-SA 4.0 and displayed with attribution: <https://opentdb.com/> and <https://creativecommons.org/licenses/by-sa/4.0/>. Review share-alike obligations for any use, adaptation or redistribution of the online material.
- **Do not describe this version as containing 'unlimited never-repeating unique trivia questions' or '8,000 fully human-verified trivia facts.'** Each category contains 1,000 distinct question *texts*, some sharing base knowledge or a mathematical format. Once the full offline bank for a category is used, that category cycles or uses online content when available.

## Production launch blockers

The Android build has not been compiled or device-tested, AdMob and User Messaging Platform (UMP) consent are **not integrated**, the question database has not completed human QA, and the game currently has no content-reporting mechanism, moderation or remote editorial update pipeline. No revenue is generated by this prototype. See `RELEASE_AND_REVENUE_PLAN.md`.
