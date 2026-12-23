# Architecture

**Preserve the audio path. Optimize around it.**

Target: FiiO M6, Android 7.0 / stock firmware 1.0.4.

The existing project reports the stock kernel as 3.18.14-user-g70eb6b8-dirty, product m6, and 32-bit ARM userspace. The vendor DTB identifies the board using shared Exynos 7570/4210 compatibles; the reference BSP uses Exynos 7270 naming. Confirm the physical SoC and kernel configuration independently.

```text
DOT Launcher (native Java, Android API 24)
         |
Stock Android services and audio framework
         |
FiiO audio HAL / vendor playback components
         |
Stock kernel, device tree and hardware
```

- Keep the stock bootloader, kernel, DTB, proprietary audio/GPU/radio HALs and thermal management.
- Retain the stock home application and verified recovery route.
- Measure audio behavior before and after each change.
- Do not alter eMMC partitions, DRAM initialization or RPMB.
- Do not treat a rebuilt system image or debug APK as a flashable ROM.

[Verified device notes](https://github.com/ManiMaran420/FiiO_Kernel_Android_M6-M7-M9/blob/master/device/fiio/m6/README.md) · [Prototype launcher](https://github.com/ManiMaran420/FiiO_Kernel_Android_M6-M7-M9/tree/master/apps/DOTLauncher)
