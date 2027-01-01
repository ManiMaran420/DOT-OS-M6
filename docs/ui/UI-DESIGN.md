# DOT M6 · Precision Void design specification

Status: revised visual proposal, ready for user testing; no native v0.8 build. The linked, user-owned Precision Void simulator was inspected as a design reference. This public workbench is an independent implementation of the requested design direction, not a copy of the private reference project's source or assets.

## User-selected direction

- User-selectable colours: cyan default, ice blue, amber, emerald, violet, monochrome and custom HEX. Existing lime and amber preferences remain supported. Black is the device background; too-dark accents are lightened for readable text on black without changing the saved selection.
- Custom home: arrange or hide six independent modules — dot clock, now playing, EQ pulse, storage, listening history and system status. Defaults put clock and player first. Core navigation remains accessible even if all modules are hidden.
- Dot-matrix: original 5×7 numerical glyphs and 5×5 navigation symbols; fine/small/medium/large dot density, plain readable text elsewhere.
- Minimal, technical visual style: pure black screen, muted cool-gray lines, thin square instrument cards, restrained type and accent usage. Static shapes by default. No continuous animation, audio playback or polling required for the browser workbench.

## Screen architecture

| Screen | Design / behavior | Integration boundary |
|---|---|---|
| Home | Large dot clock, compact now-playing instrument, seek waveform, transport, 2-column technical modules | Clock, MediaSession and measured device state only; no fabricated telemetry |
| Music | Original circular dot artwork, track metadata, seek, transport, volume, queue/favourite and mode | Prefer stock FiiO Music and Android media interfaces until audited |
| Equalizer | Ten band frequency labels, dot matrix, signed gain controls, reset, EQ enable | Verify actual supported stock EQ API, safety and audio routes before connecting |
| Files | Internal/microSD navigation and original stock workflow | Stock permissions and SAF; no destructive host access in simulator |
| Apps | Dot icons for library, queue, studio, monitor, store, device, gallery and updater | Explicitly allowlisted native actions only |
| Design studio | Presets, full RGB custom color, dot density, order/visibility, restore defaults | Local validated preferences, export/import, safe fallback |
| Quick controls / Device | Wi-Fi, BT, PO/LO, brightness, volume, settings, support | Truthful OS state + privileged stock UI delegation |
| Monitor | Annotated simulated status panel | Actual device metrics only after availability/permission checks |
| Store / updater | Preserve existing sandboxed confirmation and rollback flow | Signed catalog and trusted stock recovery unchanged |

Home dock: Home · Music · EQ · Files · Apps. Music opens Now playing; pressing Music again opens the library. Apps and quick controls provide access to Device, with the original 266-entry workbench tree available for feedback.

## Implementation and retest

1. Approve visual proposal and export selected design plus node decisions.
2. Build the API24 Java launcher using native views and original drawn glyphs; no WebView requirement. Use native density and accessible touch targets (48dp goal), content descriptions, keyboard focus, readable text and safe preference validation.
3. Delegate audio, installer, updater and privileged controls to verified stock activities or APIs. Do not remove stock Home or FiiO Music. Avoid or gate unsupported DSP, telemetry, gain, widgets, animation and lock-screen modifications. Measure rendering cost rather than promise memory/FPS savings.
4. Retest navigation, palette contrast, focus, layout reordering/hiding, interrupted preference writes, Android process recreation, music/volume, screen sleep, charging, Wi-Fi/BT, microphone permissions if applicable, SD card, and stock rollback.
5. Approve a new TEST firmware only after the APK and dependency gates pass. Physical hardware and recovery acceptance remain pending.

The browser demo stores settings locally and exports `design` alongside the existing `m6-fw104-map-1` decisions. It uses no proprietary artwork or real firmware commands. It is not a native ROM UI and does not render real audio or measured system metrics.

## Visual design brief workflow

The workbench now includes 42 explicitly labelled proposed DOT design entries in addition to the 266 untouched stock/historical entries. Use the function category selector, readable control name, index or "On this screen" filter. Select a tree entry or tap a rendered UI element and the matching brief opens and highlights its stable ID. Design/select mode avoids executing simulated controls; the dock and back button retain navigation. Test mode executes mock controls while keeping the brief selection synchronized. Some composite surfaces are grouped at their nearest applicable function rather than inventing unsupported stock controls.

Each function can have one icon, one image/GIF and one style reference. Supported raster formats: PNG, JPEG, GIF, WebP; maximum 2 MiB per file, 12 MiB combined, 4096 px / 16 MP. Identified image files remain in browser-local IndexedDB; they are not uploaded to GitHub or a server. Images are attached by stable ID and shown in the simulator where applicable; style references remain in the brief, not applied as controls. SVG/HTML are rejected, and original control labels/functions remain intact. Export decisions includes the image bytes and design preferences, so the file can be sent for implementation. Export before clearing browser data or switching browsers. Old feedback exports still import into the new editor; older versions may not understand new proposal IDs/assets. Asset use in native firmware requires review of ownership, format, dimensions, memory, animation/power constraints and licence.
