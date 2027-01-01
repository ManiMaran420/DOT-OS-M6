# Roadmap

The source and build pipeline are development work in main. Stable firmware requires physical acceptance and maintainer approval.

1. **Stock baseline** — offline stock extraction and recovery inspection done in previous audits. Verify the real unit, backup, partition capacity and restore.
2. **Boot/kernel/drivers** — keep stock bootloader/kernel/DTB/recovery and vendor HALs. Validate all bindings and routes on device; independently reproduce matching kernel only after baseline.
3. **Framework and optional apps** — test stock app dependencies, keyboard, media provider, storage, updater and package installer. Remove optional preinstalls incrementally only after recovery, startup and playback pass; measure RAM and battery. M7/M9-only features are out of DOT UI scope.
4. **DOT UI** — v0.7 native launcher and store compiled; original FiiO Music retained. Complete the user's 266-item design brief, then implement SystemUI/settings and music-facing redesign in separate stages with automated navigation checks. Do not remove essential backend controls when hiding screens.
5. **App store** — signed v0.7 development entry, fixed verifier and unique installer staging; offline and live device tests. Evaluate additional M6-compatible APKs individually for SDK, ABI, licensing, signer, connectivity and device testing.
6. **OTA pipeline** — v0.7 private artifact compiled and verified offline; confirm stock updater's actual behavior. Use exact input digests, clean APK builds, filesystem diff, signature and package validation. No automatic public firmware release.
7. **Hardware acceptance** — run [the complete matrix](docs/HARDWARE-TEST.md). Regressions must become source changes and tests in main; record the exact artifact hash on every run.
8. **Release** — same tested bytes, approval, authorized recovery signing and safety documentation. Rebuilds require retest. Use dedicated test and stable artifact labels.

[Audit and issue register](docs/AUDIT.md) · [Install](INSTALL.md) · [Interactive preview source](docs/index.html).
