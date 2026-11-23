# MinuteMind Trivia — Android Crafted WebView Edition

This Android Studio project bundles the same HTML/CSS/JavaScript gameplay as the browser preview inside a native WebView (not the previous Jetpack Compose screens). This means the Android version gets the sound, round settings, keyboard controls, and interface polish without implementing them separately.

Open `MinuteMindTrivia/` in Android Studio and sync Gradle. Build an APK or AAB using the IDE after updating the package ID, signing, SDK and policies. The project includes the existing Gradle wrapper properties but **does not include gradle-wrapper.jar**, so use Android Studio's Gradle environment if needed.

All 29 optimized artwork assets and 8,000 questions are bundled at `app/src/main/assets/app/`.

Important: The APK/AAB has **not** been compiled or tested on an Android phone. WebView `file://` storage, sound, lifecycle and local asset loading require on-device checks. The app is currently offline; no AdMob SDK, privacy consent UI, analytics, or production release configuration is included. The question collection is not fully editorially verified. Enable internet permission only after deliberately implementing online functions and compliant advertising.
