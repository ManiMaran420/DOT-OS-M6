# Engineering audit · 1 January 2027

Baseline GitHub main: `a2e4c417c31630f68e48cacd707bb8a5e7bee5cf`. The test branch was also inspected; it held installation/release-policy docs, not newer application or firmware source. The v0.7 changes are applied to the active build in main. v0.6 remains a historical snapshot.

## Evidence and known issues

| ID | Stack | Finding / risk | Resolution and evidence |
|---|---|---|---|
| M6-01 | Boot | Vendor U-Boot 2012.07 reads kernel, ramdisk and DTB separately. Wrong image layout can brick a unit. | Preserve original boot partitions. Earlier Phase03/04 audit inspected U-Boot, DTB and recovery headers. No boot files in v0.7 ZIP. Actual boot pending. |
| M6-02 | Recovery | Earlier v0.4 signature matched stock recovery key statically; FiiO app preflight, installed recovery and physical restore were never proven. Public test key is insecure for releases. | Verified exact v0.6 base and newly packaged footer, fixed key/cert comparison, strict system-only membership and complete transfer range. Official recovery test pending. |
| M6-03 | Kernel | Exynos 7270 naming and shared DT compatibles; original kernel reports Linux 3.18.14 ARM64, userspace ARM32. Community kernel source is not proof of matching hardware or ABI. | Keep stock kernel and DTB. Reproducible source build requires exact config, toolchain, DTS and hardware validation. No M7/M9-specific settings exposed by DOT. |
| M6-04 | Drivers | ES9018Q2C, I2S, SCSC Wi-Fi/BT, DSI/DECON/Mali, PMIC, MMC and touch exist in stock evidence. Touch candidates include ftall and Goodix. Presence is not live binding. | Preserve all original HALs, firmware, libraries and configs from the v0.6 baseline. Compare every path; collect live binding and route reports. |
| M6-05 | Framework | Earlier v0.4 changed heapstartsize 32m→8m without measured improvement. v0.5/6 are untested stock-derived experiments. v0.6 removed keyboard packages and print recommendations. | Preserve v0.6 bytes outside the new APK for this iteration. Benchmark heap and keyboard migration, including stock baseline; do not assume RAM savings. |
| M6-06 | APK build | Incremental build reused classes/dex, allowing removed code to persist. | Fresh temp build directory per invocation, output replacement only after verification, actual Java 8/API24 compile and signing. |
| M6-07 | UI / playback | FiiO Music selected by label, route claim unsupported, volume key stream unspecified. | Prefer stock package com.fiio.music or label fallback; label the launch action accurately; direct hardware volume to music stream, catch restricted setting. Test localized label, fallback, keylock, display and long names on M6. |
| M6-08 | Store | One fixed verified.apk could be replaced between confirmation and install; file picker selection lost on recreation. | Per-verification unique private file and URI, retain selected entry across recreation, block non-matching restored selection; cancel deletes its own file, old staging expires. Provider exposes read-only URI. Android installer remains final authority. |
| M6-09 | Store | Cache update and revision separately persisted; same revision could replace different content. | AtomicFile, serialized acceptance, monotonic floor including previous persisted value, reject same-revision conflicts. Device tests include interrupted download and cache corruption. |
| M6-10 | Network | Redirects disallowed previously but host-only URL policy allowed arbitrary GitHub raw paths. Android 7 TLS roots, time and DNS may fail. | Restrict signed URLs to designated repo appstore paths; restrict format and duplicate packages; timeout and close HTTP connections; retain offline signed import. No TLS bypass. Real Wi-Fi/TLS pending. |
| M6-11 | OTA build | v0.6 packer compared every future image to a single historical digest. Build failures left output paths. | v0.7 builder starts only from the exact v0.6 OTA; a fresh report binds candidate image and base, stage outputs before rename, compare all paths/metadata then pack. Re-run checks from actual final ZIP. |
| M6-12 | CI | Green previous job only checked catalog and identical copies. | New CI verifies catalog pin/digests/signature/APK metadata, six negative/positive OTA parser tests and clean Android API24 compilation using disposable key; Python syntax check. Real pipeline run status separate. |
| M6-13 | Prebuilt software | v0.6 stored two APK copies and two catalog copies; old docs referenced different project. Third-party preinstalls, FiiO update and original home have dependencies. | Test identical copies, publish signed v0.7 entry; inventory/dependency checks before further removal; keep stock fallback/recovery/keyboard/audio controls. Update install guide and preview. |
| M6-14 | Security | Android 7 and public OTA test key are unsuitable for production security assurances. Signed catalog alone does not establish hardware acceptance. | Keep OTA private, development key only; require maintainer-controlled release key + recovery trust and a vulnerability assessment. No stable release claim. |
| M6-15 | Runtime | No connected M6; all electrical, audio, thermal, power, package installation and boot outcomes unknown. | Expanded device-check script and target acceptance checklist. No fabricated test results. |

## Offline evidence

- Previous stock FW1.0.4 SHA-256: `18aade002af1f2822c27fa3d55a76b980e628a864aceb0ada4c52b8977fece9c`. From earlier Phase03/04 audit; original image was not reconstructed again for v0.7.
- v0.6 OTA and its system image hash verified; v0.7 built from it. Version 0.6 stock-derived base already included experimental changes; the new comparison is against that base, not original FiiO.
- [System report](../development/v0.7/build/system-report.json) and [file comparison](../development/v0.7/build/file-comparison.json): 1,774 paths compared, only the DOT Home file content changes; listed xattrs, modes, owner and group unchanged; full ext4 read-only filesystem check passed.
- [OTA report](../development/v0.7/build/ota-report.json): 502,904,854 bytes, ZIP CRC, exact non-system member comparison and actual whole-file CMS footer checked against the embedded base test certificate. Signature consistency is not publisher authentication or recovery acceptance.
- [APK](../development/v0.7/build/DOT-Home-v0.7.apk): compiled and verified with API24 Android tools; signer retained from v0.6. Store signature, tamper rejection, public key pin, duplicate artifact checks and SDK/version/signer verification passed.
- Six OTA parser tests passed. Preview checked at 360, 480 and 1280 CSS pixels with navigation, volume, simulated install/cancel and corrupt APK rejection. Preview does not test Android runtime.
- Hardware acceptance: **not run**.

## Sources

[Stock FiiO kernel source](https://github.com/FiiOapp/FiiO_Kernel_Android_M6-M7-M9) · [M6 development fork](https://github.com/ManiMaran420/FiiO_Kernel_Android_M6-M7-M9) · [FiiO manual](https://user-guide.fiio.net/M6%20Comlete%20User%20Manual-V1.1-EN.pdf). Prior private Phase03/04 audit contains stock recovery fstab, DTB and original/derived file hashes. See NOTICE for third-party obligations.

## Release automation follow-up

Main at `4dabffcf6e082ee8003e215716fbec7248a8d5f6` was independently downloaded, and all 74 tracked paths matched the local source and artifacts. GitHub Actions run 53169294081 passed both Android compilation and browser tests. The live HTTPS Pages HTML returned HTTP 200 and matched the committed docs/index.html byte-for-byte.

The follow-up adds a mandatory pre-sign filesystem comparison and clean ext4 check in the direct packer, with the published APK digest enforced. A private release gate verifies the real canonical OTA or rebuilds a new test candidate and validates its actual recovery footer. Mock ADB and synthetic ext4 regressions cover wrong hardware, insufficient system capacity, unwanted file changes, modes and extended attributes. The physical unit is still unavailable; no boot, audio, network or recovery acceptance has been measured.

Both the reconstructed candidate and the previously delivered canonical OTA independently passed the new gate on the local host. The rebuilt candidate has the same APK hash and only one changed named filesystem path compared to v0.6. Metadata comparison and CRC checks passed for both. The canonical package remains the recommended private artifact to avoid duplicate downloads. The new build's image/ZIP hashes differ because filesystem and ZIP metadata are not normalized. See [canonical evidence](../development/v0.7/build/canonical-release-evidence.json) and [fresh rebuild evidence](../development/v0.7/build/rebuild-evidence.json). Neither ZIP is published to GitHub.
