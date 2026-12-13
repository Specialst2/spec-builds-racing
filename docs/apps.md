# Spec Builds Racing apps

Spec Builds Racing is an independent, non-commercial project based on [LibreCorsa](https://librecorsa.org). The [browser edition](https://corsa.uptimelabs.dev/play) is the published game. The native wrappers use separate identities.

## Android (Trusted Web Activity)

The wrapper in `android/` opens `https://corsa.uptimelabs.dev/play` in Chrome on Android 7 or later. Its package ID and Java namespace are `dev.uptimelabs.specbuildsracing`. It installs separately from LibreCorsa.

### Signing key

Keep the project's own signing key and passwords outside the repository. The CI workflow uses the same variable names as the local build, except the keystore file becomes a base64-encoded secret named `SPEC_BUILDS_ANDROID_KEYSTORE_BASE64`. Only an `android-v*` tag can publish a signed APK. A manual build never publishes a release.

### Digital Asset Links

The site declares no authorized Android certificate yet. Until a Spec Builds Racing certificate is configured, Chrome may show the address bar. Never use a LibreCorsa signing fingerprint.

For a signed release, verify the APK with `apksigner verify --print-certs`. Set the verified SHA-256 fingerprint in `android/twa-manifest.json` and add the corresponding [Digital Asset Links statement](https://developer.android.com/training/app-links/configure-assetlinks) for `dev.uptimelabs.specbuildsracing` in `public/.well-known/assetlinks.json`. Deploy and check [the site's associations](https://corsa.uptimelabs.dev/.well-known/assetlinks.json). For Play App Signing, use the app signing certificate for the distributed APK.

### Build

`android/app/build.gradle` reads release signing and optional version overrides from environment variables so no secret lives in the repository. (Avoid running `npx @bubblewrap/cli update`, which would overwrite the manual changes in `AndroidManifest.xml`, `LauncherActivity.java` and `build.gradle`.)

```bash
cd android
export JAVA_HOME=/Library/Java/JavaVirtualMachines/temurin-21.jdk/Contents/Home
export ANDROID_HOME="$HOME/.bubblewrap/android-sdk"
export SPEC_BUILDS_ANDROID_KEYSTORE="$HOME/_android-signing/spec-builds-upload.jks"
export SPEC_BUILDS_ANDROID_KEY_ALIAS="upload"
export SPEC_BUILDS_ANDROID_KEYSTORE_PASSWORD=...
export SPEC_BUILDS_ANDROID_KEY_PASSWORD=...
# Optional tag/release version overrides (defaults: 0.2.0 / versionCode 2):
# export SPEC_BUILDS_ANDROID_VERSION_NAME=0.2.4
# export SPEC_BUILDS_ANDROID_VERSION_CODE=204

./gradlew assembleRelease --no-daemon   # signed APK -> android/app/build/outputs/apk/release/app-release.apk
./gradlew bundleRelease --no-daemon     # signed AAB -> android/app/build/outputs/bundle/release/app-release.aab
```

With any of the four signing variables unset, Gradle still builds an unsigned release artifact (useful for CI compilation checks, though Android refuses to install unsigned APKs). Verify a signed APK locally with:

```bash
"$(ls -1 "$ANDROID_HOME"/build-tools/*/apksigner | sort -V | tail -n 1)" \
  verify --verbose --print-certs android/app/build/outputs/apk/release/app-release.apk
```

## Desktop

For local builds and packaging, see the [desktop launcher guide](../launcher/README.md). The original project's release signing keys and signing service configuration belong to the upstream maintainers. A separate signing setup is required before publishing native builds.
