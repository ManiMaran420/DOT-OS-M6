#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${ANDROID_JAR:?Android API 24 jar}"
: "${BUILD_TOOLS:?Android build-tools 34 directory}"
: "${DOT_KEYSTORE:?keystore path}"
: "${DOT_KEY_PASS:?keystore password}"
export DOT_KEY_PASS
mkdir -p build
work=$(mktemp -d "$PWD/build/work.XXXXXX")
trap 'rm -rf "$work"' EXIT
mkdir "$work/classes" "$work/dex"
mapfile -d '' sources < <(find src -name '*.java' -print0 | sort -z)
javac --release 8 -classpath "$ANDROID_JAR" -d "$work/classes" "${sources[@]}"
jar cf "$work/classes.jar" -C "$work/classes" .
if [[ -n "${R8_JAR:-}" ]]; then java -cp "$R8_JAR" com.android.tools.r8.D8 --min-api 24 --lib "$ANDROID_JAR" --output "$work/dex" "$work/classes.jar"; else "$BUILD_TOOLS/d8" --min-api 24 --lib "$ANDROID_JAR" --output "$work/dex" "$work/classes.jar"; fi
"$BUILD_TOOLS/aapt" package -f -M AndroidManifest.xml -S res -I "$ANDROID_JAR" -F "$work/unsigned.apk"
(cd "$work/dex" && "$BUILD_TOOLS/aapt" add ../unsigned.apk classes.dex)
"$BUILD_TOOLS/zipalign" -f 4 "$work/unsigned.apk" "$work/aligned.apk"
"$BUILD_TOOLS/apksigner" sign --ks "$DOT_KEYSTORE" --ks-key-alias "${DOT_KEY_ALIAS:-dotdev}" --ks-pass env:DOT_KEY_PASS --key-pass env:DOT_KEY_PASS --min-sdk-version 24 --out "$work/DOT-Home-v0.7.apk" "$work/aligned.apk"
"$BUILD_TOOLS/apksigner" verify --min-sdk-version 24 --verbose --print-certs "$work/DOT-Home-v0.7.apk"
mv "$work/DOT-Home-v0.7.apk" build/DOT-Home-v0.7.apk
