# Installation · DOT M6 v0.7 TEST

Target **FiiO M6**, stock FW1.0.4 (Android 7.0 / API 24 / 32-bit ARM). M7/M9 are outside the target. No physical device has passed release acceptance.

## 1. Start with the removable launcher

Download [DOT Home v0.7 APK](https://raw.githubusercontent.com/ManiMaran420/DOT-OS-M6/main/appstore/apks/DOT-Home-v0.7.apk). Check SHA-256 and signer against the [signed catalog](appstore/catalog.signed.json) using the [verification instructions](development/v0.7/README.md).

- Back up personal files and settings. Keep the original Home and FiiO Music available.
- Copy the APK to the player. Use its normal package installer if supported; do not bypass firmware app-installation restrictions.
- Alternatively, with already authorized Android Debug Bridge and an attached device, first confirm identity:

```sh
adb devices
adb shell getprop ro.product.name
adb shell getprop ro.product.device
adb install -r DOT-Home-v0.7.apk
```

The expected product is `m6`, device `smdk7270`. Run the install command only after checking both values. The v0.7 APK uses the same package name and development certificate as v0.6. A different signing certificate cannot upgrade an existing installation. No root is required. If the stock updater or installer rejects the APK, stop and record the real error.

Press Home and choose DOT Home temporarily if offered. The native FiiO launcher remains installed. Exercise Player, Apps, Store and Device. To revert, select the stock Home via settings, then uninstall DOT Home (if installed as a user app). If testing a preinstalled system APK, uninstalling an update reverts to the packaged system version; restore the official firmware to remove system modifications.

## 2. Capture a baseline

```sh
python3 development/v0.7/tools/device-check.py --out stock-idle.json
```

The expanded script is read-only. Repeat with unique filenames at idle, screen-on and after 10 minutes screen-off playback. Review the report for device identifiers, network information and log contents before sharing. Complete [hardware acceptance](docs/HARDWARE-TEST.md).

## 3. Firmware testing (private candidate only)

The locally built `DOT-OS-M6-v0.7-TESTKEY-UNTESTED.zip` contains a stock-derived full system partition, signed with the public Android development test key. The public GitHub repo contains source, original DOT APK and audit hashes only. The firmware and private APK/catalog keys are not distributed here.

Offline CRC, SHA-256, recovery-signature and filesystem checks passed. The package is **not hardware validated**. The official recovery may accept or reject it. This key is publicly known and is unsuitable for trusting third-party packages.

Before trying it:
1. Confirm FW1.0.4, recovery access, actual system partition capacity (at least 1,048,576,000 bytes), battery and external power. Back up files/settings and prove the official restore path on the test unit.
2. Keep the official M6 1.0.4 update ZIP on a separate readable microSD card. Do not mix models.
3. Compare the private candidate with [the offline OTA report](development/v0.7/build/ota-report.json). Complete read-only preflight and APK testing first.
4. The intended manual-update path in the stock UI is **Technical Support → Firmware update → Local update → select ZIP**. Keep the file intact. This is a future hardware test, not a verified installation method for the DOT candidate. If the FiiO app refuses the package or recovery rejects it, retain stock and collect the error. Never bypass signature checks or write bootloader, kernel, recovery, DTB, RPMB or raw partitions to force installation.
5. On a dedicated test device, record flash/boot result, ten boots, all audio routes, Wi-Fi, Bluetooth, USB, microSD, suspend/wake and rollback. Validate official restore before promotion.

For the original instructions see the [FiiO M6 user manual](https://user-guide.fiio.net/M6%20Comlete%20User%20Manual-V1.1-EN.pdf).

See the detailed [recovery and rollback plan](docs/RECOVERY.md) before any full-system TEST installation. The public [interactive preview](https://manimaran420.github.io/DOT-OS-M6/) is a simulation only.
