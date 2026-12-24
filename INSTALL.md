# DOT OS M6 — Installation and testing

**No flashable firmware is available from this repository.**

1. Keep the original FiiO M6 Android 7.0 / FW 1.0.4 recovery and audio path intact. Back up your data and verify ADB works.
2. Follow the [existing launcher build guide](https://github.com/ManiMaran420/FiiO_Kernel_Android_M6-M7-M9/tree/master/apps/DOTLauncher): JDK 17, Gradle 8.9, Android SDK platform 35, then `gradle assembleDebug` in the launcher directory.
3. Review the APK and build provenance. On your own M6, install the test launcher using the normal package installer or ADB if the stock OS permits it. Retain the stock Home app and remove the test APK to revert.
4. Measure UI response, memory, FiiO Music playback, Bluetooth/USB DAC, suspend and charging.
5. The [stock-derived system build](https://github.com/ManiMaran420/FiiO_Kernel_Android_M6-M7-M9/blob/master/docs/BUILD_SYSTEM.md) is offline experimental work only. Do not flash it or bypass stock recovery signature checks. Firmware installation requires an authorized signing path, confirmed partition layout and recovery validation.

[Release policy](RELEASE-POLICY.md)
