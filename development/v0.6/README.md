# DOT OS M6 v0.6 development
Android API 24 / 32-bit stock Android userspace. This directory contains original DOT Home & Store Java source, an offline compiled development APK, signed catalog, and reproducible system-only OTA tooling. No FiiO proprietary firmware is published.
The new application ID org.dot.m6.home coexists with the existing org.dot.m6.launcher and stock Home. Native original dot-matrix artwork; the actual playback app remains FiiO Music or a user-selected player. No background service, polling timer, root access or GMS dependency. The app store downloads from a pinned GitHub host or imports a local APK and checks signed metadata, digest, signer and SDK before the normal installer.
Build with JDK, Android platform 24, Android build-tools 34 and R8 8.7.18 set via tools/build-apk.sh. Development signing keys are held privately, never committed. For independent builds generate your own APK keystore and key, update catalog public pin, and sign the catalog. See docs.
Build private system image:
python3 tools/build-system.py v05.zip build/DOT-Home-v0.6.apk v06.img
Optional --keep-keyboards retains Japanese/Korean/Pinyin. Default lean profile removes them plus print recommendations. LatinIME, framework, audio HALs, hardware and old launchers retained. Optional standard zerofree erases unallocated blocks. Rebuilt images may have different timestamp/hash.
For the exact built report, see build/system-report.json. A test-key OTA is an untested device candidate, not a production firmware. See docs/HARDWARE-TEST.md.
