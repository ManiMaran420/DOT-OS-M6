#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${ANDROID_JAR:?set path to android-24/android.jar}"
: "${BUILD_TOOLS:?set Android SDK build-tools directory}"
: "${DOT_KEYSTORE:?set development keystore path}"
: "${DOT_KEY_PASS:?set keystore password}"
mkdir -p build/classes build/dex
javac --release 8 -classpath "$ANDROID_JAR" -d build/classes $(find src -name '*.java')
jar cf build/classes.jar -C build/classes .
if [[ -n "${R8_JAR:-}" ]]; then java -cp "$R8_JAR" com.android.tools.r8.D8 --min-api 24 --lib "$ANDROID_JAR" --output build/dex build/classes.jar; else "$BUILD_TOOLS/d8" --min-api 24 --lib "$ANDROID_JAR" --output build/dex build/classes.jar; fi
"$BUILD_TOOLS/aapt" package -f -M AndroidManifest.xml -S res -I "$ANDROID_JAR" -F build/unsigned.apk
(cd build/dex && "$BUILD_TOOLS/aapt" add ../unsigned.apk classes.dex)
"$BUILD_TOOLS/zipalign" -f 4 build/unsigned.apk build/aligned.apk
"$BUILD_TOOLS/apksigner" sign --ks "$DOT_KEYSTORE" --ks-key-alias dotdev --ks-pass env:DOT_KEY_PASS --key-pass env:DOT_KEY_PASS --min-sdk-version 24 --out build/DOT-Home-v0.6.apk build/aligned.apk
"$BUILD_TOOLS/apksigner" verify --min-sdk-version 24 --verbose --print-certs build/DOT-Home-v0.6.apk
