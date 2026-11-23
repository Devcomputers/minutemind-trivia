# MinuteMind Trivia — cloud APK build (no Android Studio)

This project can be built by GitHub Actions on a remote Linux machine. It does **not** contain a finished APK; GitHub creates the APK when its workflow runs successfully.

## Prepare a private GitHub repository

1. Create or sign in to a GitHub account at https://github.com .
2. Open https://github.com/new and name your repository `minutemind-trivia`.
3. Choose **Private**, then Create repository.
4. Extract `MinuteMind_Cloud_Build_Ready.zip` on your computer using Windows Extract All.
5. Open the extracted `MinuteMind_Cloud_Build_Ready` folder. **Drag that folder's contents** (files and folders including `.github`, `app`, `settings.gradle.kts`, `build.gradle.kts`) onto GitHub's **uploading an existing file** area. Do not upload the ZIP itself, and do not put another outer folder above `app`.
6. Click **Commit changes**.

## Build the debug APK

1. Open the GitHub repository, then the **Actions** tab.
2. Select **Build MinuteMind Android APK**. If GitHub asks you to enable workflows, enable them.
3. Select **Run workflow** > **Run workflow**. A push to main may have already started the build automatically.
4. Open the successful run. Under **Artifacts**, click **MinuteMind-Android-Debug-APK** to download the generated artifact ZIP.
5. Extract the artifact ZIP: it contains `app-debug.apk`.
6. Send `app-debug.apk` to your Android phone. Open the file in Files, approve *Install unknown apps* for that source if prompted, and install.

## Notes

- Free included GitHub Actions usage depends on repository visibility, account and current usage. A private repository protects your proprietary question bank from public viewing; avoid posting it publicly unless intended.
- This is a **debug/testing APK**, **not a Play Store release**. Google Play generally expects a signed release AAB for normal publishing. Debug APKs are fine for direct personal testing.
- Cloud build is configured but **has not been run in GitHub**. If it fails, copy the exact error from GitHub Actions log so it can be fixed.
- Existing Android WebView source is designed as an offline app. There is no AdMob integration in this build.
- Safety: install only APKs you built yourself; do not share or publish debug artifacts as finished releases.

## What the cloud build performs

1. Loads Java 17 and the Android command-line SDK.
2. Installs Android SDK 36 and build tools.
3. Uses Gradle 8.13 installed on GitHub, avoiding the original project's missing wrapper scripts.
4. Compiles `:app:assembleDebug` and exposes the APK as a GitHub artifact.
