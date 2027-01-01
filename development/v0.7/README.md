# DOT Home / system test v0.7

API24 native Java launcher + signed-catalog development store. No replacement audio engine, root or Google services.

## APK

Use JDK17, Android SDK platform 24, build-tools 34.0.0, and a private development keystore. Set ANDROID_JAR, BUILD_TOOLS, DOT_KEYSTORE and DOT_KEY_PASS via your local shell. Optional DOT_KEY_ALIAS defaults to dotdev. Never commit signing keys/passwords. Run:

```sh
bash tools/build-apk.sh
python3 tests/verify-catalog.py
python3 tests/test_ota.py
```

The catalog test verifies the **published** APK and matching copies, not a newly rebuilt APK with a different signature; independent builds require their own compatible signed catalog and trust pin. Use `tools/sign-catalog.py` with a maintainer-held catalog key. The committed APK retains v0.6 signer. For a self-signed developer build install only on a device with no conflicting signature and restore the original Home if necessary.

## Private system candidate

Linux, Python 3.12+, e2fsprogs, OpenSSL, dissect.extfs. Run in a local path without whitespace. Supply exact v0.6 OTA from private storage and the corresponding public Android development OTA test key. Output paths must be absent. Do not flash these commands or run on Android.

```sh
python3 tools/build-system.py v06.zip build/DOT-Home-v0.7.apk v07.img --base-image v06.img --report candidate-system-report.json
python3 tests/compare-images.py v06.img v07.img > candidate-comparison.json
python3 tools/pack-ota.py v06.zip v07.img candidate-system-report.json testkey.pk8 DOT-OS-M6-v0.7-TESTKEY-UNTESTED.zip
python3 tests/check-ota.py v06.zip DOT-OS-M6-v0.7-TESTKEY-UNTESTED.zip candidate-system-report.json
```

Do not proceed if any step fails. Signing and build timestamps can change digests. The included report records the specific completed private build and cannot be substituted for a new build's evidence. No boot or recovery payload is generated, no proprietary system image is published. [Installation and limitations](../../INSTALL.md).
