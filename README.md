# ORBIT APK Studio

ORBIT is a Turkish, responsive ZIP-inspection workspace for Android projects. The same local-first UI runs in a desktop browser and in the included Android WebView shell.

## What works
- Drag/drop or choose a ZIP; inspect its central directory in the browser without uploading the ZIP.
- Detect common Android project markers, list archive entries, and flag unsafe archive paths, missing Gradle wrapper clues, and common build setup risks.
- Export a JSON diagnostic report; on Android, open the system share sheet (Quick Share may appear if installed/enabled).
- On Android, choose an existing APK from the device and send it through the system chooser/Quick Share; AI guidance can be exported as Markdown and shared as a file.
- Optional OpenAI-compatible chat endpoint. No endpoint or key is configured by default; a key stays in page memory only and is sent only to the endpoint you enter.
- `build_android.py` safely extracts a trusted Android project ZIP and invokes Gradle to build a debug APK.

## Important limitation
A ZIP is only a container: arbitrary ZIP files cannot be converted into APKs. A real build needs Android source code, a Gradle Android project, a compatible JDK/Gradle/Android SDK, dependencies, and (for release distribution) a signing key. This machine did not have Android SDK/Gradle configured when this package was made, so no installable APK is included. Do not trust APKs from unknown sources.

## Desktop use
Open `index.html` in a modern Chrome/Edge browser. ZIP inspection works locally. Web share support depends on browser/OS; if unavailable, the JSON report downloads instead.

## Build the APK on GitHub (no local SDK needed)

The repository includes `.github/workflows/build-apk.yml`. Upload the **extracted project files** to a GitHub repository (not the ZIP as a single file), then open the repository's **Actions** tab. The workflow starts on a push to `main`/`master`; you can also choose **Build Android APK → Run workflow**. When it succeeds, open the run, download the `orbit-apk-studio-debug` artifact, and extract the APK from it. GitHub's runner downloads/configures the Android SDK; nothing is installed on your PC. The workflow produces a debug APK, not a Play Store release-signed APK.

## Build this companion Android app (Windows)
1. Install Android Studio, JDK 17, Android SDK Platform 35, and Build Tools through SDK Manager.
2. Open this folder in Android Studio and allow Gradle sync/downloads.
3. Build > Build Bundle(s) / APK(s) > Build APK(s), or run `gradlew.bat assembleDebug` from this project root.
4. The companion debug APK should be at `app/build/outputs/apk/debug/app-debug.apk`.

This source project uses Android Gradle Plugin 8.7.3, compileSdk 35, minSdk 23. Gradle needs internet access on first sync to download dependencies. A release APK must be signed separately.

## Build another Android project ZIP (Windows)
Install the project's required Android SDK/JDK and make sure its ZIP contains one Gradle Android project (preferably with `gradlew.bat`), then run:

```bat
build-apk.bat C:\path\to\android-project.zip
```

Output: `dist\orbit-app-debug.apk`. Or use `python build_android.py path\to\android-project.zip`.

The builder blocks ZIP path traversal, rejects oversized archives, and only runs Gradle from a detected project root. Still build only source ZIPs you trust: Gradle plugins and build scripts execute code.

## Android project structure
`app/src/main/assets/index.html` is the same interface as the desktop version. The WebView wrapper provides Android's document picker and system share chooser for the diagnostic JSON report. It does not yet compile arbitrary uploaded web assets into Android apps.
