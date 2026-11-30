# Mobile builds

## Android (first target)
Tested in the dev container: Godot 4.6 stable + official export templates, Android SDK (platform 35, build-tools 35.0.1),
OpenJDK 17, debug keystore. Preset "Android" in `export_presets.cfg`: arm64-v8a, immersive, edge-to-edge, vibrate permission,
no internet permission, package `com.snacksmash.game` (placeholder – change before publishing).

```
tools/build_android.sh            # signed debug APK -> build/android/SnackSmash.apk
```
Godot editor settings needed (`~/.config/godot/editor_settings-4.6.tres`):
`export/android/android_sdk_path`, `export/android/java_sdk_path`, `export/android/debug_keystore(_user/_pass)`.
Install on a phone: `adb install -r build/android/SnackSmash.apk`.

The build script exports into a private temporary project. It checks the APK archive, campaign index, world data and every indexed level against the current checkout before replacing the output. CI runs the same build command and verifies the APK signature before uploading its artifact.

Run this command from the current checkout to verify the campaign in an existing APK.

```sh
python3 tools/ci/check_android_apk.py build/android/SnackSmash.apk
```

Release for Google Play: create an upload keystore, set `GODOT_ANDROID_KEYSTORE_RELEASE_PATH/_USER/_PASSWORD`,
switch to Gradle build + AAB (`gradle_build/use_gradle_build=true`, `export_format=1`), target SDK 35.

## iOS (second target)
Preset "iOS" exports an Xcode project (`application/export_project_only=true`). Building/signing requires macOS + Xcode
and an Apple Developer team id (`application/app_store_team_id`). Not possible inside this Linux container.
