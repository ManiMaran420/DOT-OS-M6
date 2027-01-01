# M6 recovery and rollback

Use only a dedicated FiiO M6 test unit. The DOT package is a system-only full-block update and uses a public test certificate. Offline signature verification proves consistency with the earlier test package, not acceptance by installed FiiO recovery.

## Prepare two microSD cards

- Test card: one intact private DOT v0.7 OTA ZIP with the exact digest from the published offline report.
- Recovery card: official FiiO M6 FW1.0.4 package obtained from FiiO. Use the vendor package unchanged. Do not mix M7/M9 firmware or use a mirrored image of unknown provenance.
- Back up personal files, library databases and settings externally. A system restore may not preserve user data. Verify recovery access and the vendor's restore instructions on the actual device. Have stable power available.
- Run the read-only stock diagnostic with authorized ADB (see [hardware matrix](HARDWARE-TEST.md)). Check that product/device match, system capacity is at least 1,048,576,000 bytes, and Android boot completed. An unknown capacity or unavailable backup/recovery path blocks the experimental flash until confirmed. The script does not change settings or partitions.

## Low-risk launcher trial

Install only the published DOT APK through the supported package installer. Choose DOT Home temporarily if offered. Exercise FiiO Music and return to existing Home. If it crashes, switch back to FiiO Home through system settings and remove the user-installed DOT APK. Leave system packages intact.

## Full OTA trial

Only after the baseline and recovery path are confirmed, insert the test card, open Technical Support → Firmware update → Local update, select the intact DOT ZIP, and follow the device prompts. This procedure is intended to match the vendor's local-update flow. Do not assume the test certificate is accepted. If the updater rejects it, record the exact message and stop. Never bypass verification.

Do not turn the player off while writing. If boot completes, collect candidate diagnostics and test every route before deciding whether to keep it. If the UI fails but Android boots, prefer stock Home. If Android cannot boot, wait for the recovery process to finish, then use the official M6 recovery and restore procedure documented by FiiO with the recovery card. If recovery is unavailable, stop and contact FiiO support rather than guessing key combinations or writing raw partitions. Factory reset is destructive and does not restore modified system files; use it only if official guidance requires it and user data is already backed up.

After restoring, collect a rollback report and confirm stock build, launcher, playback, USB, microSD, keys, Wi-Fi, Bluetooth, charging and suspend. No recovery or installation success is asserted until these observations are recorded.

[Original FiiO M6 manual](https://user-guide.fiio.net/M6%20Comlete%20User%20Manual-V1.1-EN.pdf) · [Install guide](../INSTALL.md)
