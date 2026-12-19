# Atlas Android Manager

A small Android WebView client for the Atlas cloud dashboard. It does not run the simulation locally.

- Configure the deployed HTTPS service URL in the app.
- For Android emulator local development only, `http://10.0.2.2:8000` is accepted.
- No APK is committed; GitHub Actions builds a debug APK artifact.
- Do not connect this client to an internet-exposed API until authentication is implemented and enabled.

Build workflow: `.github/workflows/atlas-android-ci.yml`.

Android CI SDK bootstrap now uses preinstalled command-line tools directly.
