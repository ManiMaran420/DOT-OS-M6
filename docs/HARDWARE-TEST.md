# Physical M6 acceptance matrix

Record firmware hash, device model/build, timestamp, observed results and logs for every test. Mark pass/fail/blocked; do not infer runtime results from static checks.

| Test | Acceptance |
|---|---|
| Baseline | Original FW1.0.4 boots, actual partition capacity, user data backup, official update and recovery path verified. |
| Launcher | Removable APK: same-signer upgrade, choose home, fallback, long labels, return from stock settings, ten restarts, hardware volume keys, screen-off keylock. |
| Framework | Boot completed, no critical crashes, PackageInstaller and DocumentsUI available, appropriate keyboard enabled, SELinux state unchanged. |
| Storage | Internal and microSD mounts, index music, scan/seek, file picker, card removal while idle, update file visibility. |
| Touch & display | All corners, scrolling, screen on/off, brightness extremes, display resolution; no blank frame or touch loss. |
| Analog | Low volume reference, headphones and line out with safe disconnected switching, left/right balance, digital filters, gapless, seek, sample rates and noise. |
| USB | USB DAC receive, USB audio output where supported, charging, reconnect, failure handling. |
| Bluetooth | Pair and reconnect after reboot, codec choices, transmit and receiver modes, range and audio continuity. |
| Wi-Fi | Scan, connect, persist after reboot, DNS, date/time, TLS, offline import, sleep/wake. |
| Store | Valid catalog, tampered signature, stale and conflicting revision, duplicate entries, bad APK size/hash/signer/SDK, interrupted downloads, rotation/back, cancellation, real OS permission prompts. |
| Power | Matched brightness, same audio file and route; available memory / application PSS, idle and 10+ min screen-off current, long playback, suspend and charging; use external meter for accurate savings. |
| Firmware | After all preflight gates pass on a dedicated test unit: FiiO app local update acceptance, recovery validation, ten cold/reboots, no unexpected writes, same functional matrix and verified official rollback. |
| Release | Record exact tested commit, APK and OTA digest, evidence, approval and signing provenance. No promotion on failed or blocked critical tests. |

Baseline and candidate reports use `development/v0.7/tools/device-check.py`. Use a separate output filename each time and review the private content before sharing.

## Capture and compare phases

Run on a PC with ADB installed and a single authorized M6. Specify the exact serial if multiple devices are present.

```sh
python3 development/v0.7/tools/device-check.py --phase stock --out stock.json
python3 development/v0.7/tools/device-check.py --phase apk --out apk.json
python3 development/v0.7/tools/device-check.py --phase candidate --out candidate.json
python3 development/v0.7/tools/device-check.py --phase rollback --out rollback.json
```

Only collect the phase corresponding to the actual installed software. No device writes are performed. The tool resolves the actual system partition by-name link and reports the sysfs sector count as bytes if accessible. Inspect each command exit status; missing permission, missing sysfs attributes and timeouts mean unknown rather than pass. Manually record backup/restore, analog measurements, key events, USB routes and actual update acceptance. Reports may contain personal information and must remain private until reviewed.
