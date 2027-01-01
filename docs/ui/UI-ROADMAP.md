# DOT M6 · UI development roadmap (v0.8 design gate)

## 1. Evidence first

The retained FW1.0.4 UI map was generated from the original firmware inspection, manifest/resource index and M6 manual. Its recorded stock SHA-256 is `18aade002af1f2822c27fa3d55a76b980e628a864aceb0ada4c52b8977fece9c`. This iteration recovers the earlier map, not the original ZIP; no new extraction or live verification is claimed. The 266 entries break down into 189 manual/stock-map entries, 53 APK-only candidates requiring device confirmation, and 24 historical DOT v0.6 entries. The counts include groups, not 266 distinct screens. The 12-package index records compiled resources, not necessarily reachable screens. No stock graphics or proprietary packages are published.

## 2. Roadmap, in order

| Gate | Deliverable | Acceptance |
|---|---|---|
| A: inventory | Preserve stable original screen/control IDs and evidence; check APK-only candidates against actual M6 | User can identify every item and record keep/hide/move/redesign; no unsupported M9 features |
| B: design | Original DOT 480×800 shell, high contrast, 48px touch targets, black/dot style, low motion; music first | User reviews theme and navigation, marks changes by ID |
| C: virtual | Interactive browser prototype, mock controls, all 266 tree entries searchable/editable; feedback export/import | Navigation, back, playback, volume, EQ, settings, store and local update simulation; user exports decisions |
| D: implementation | Port approved shell into Java/API24 launcher; delegate privileged actions to stock Android/FiiO activities | No rogue permissions; preserve fallback Home, updater, audio HAL and framework |
| E: staged integration | Only after stock diagnostics and APK test, design SystemUI/lock screen/settings replacements as separate changes | Verify dependencies and native API/permission boundaries; no blind APK re-signing or framework patching |
| F: TEST firmware | Use existing release gate and private signing workflow | Offline APK/catalog, ext4 diff, OTA signature/CRC; physical boot, audio, power, network and rollback pending |
| G: release | Hardware regression and user design sign-off | Every enabled function measured; no production claim before evidence |

## 3. Design proposal (not approved yet)

Navigation: Home → Music/Library, Now playing, Apps, Device → Audio/Connectivity/Display/Storage; Store and firmware tools are separate. A compact status strip and limited quick controls replace decorative visual clutter in the proposed design. Maintain readable text and regular tap areas. Keep FiiO Music and Android settings/installer as fallback. No fake live codec, battery or gain status in native code. Preview values are synthetic. Unsupported commands are not exposed as functional controls.

Proposed access changes (not package removals): hide streaming shortcuts by default, keep installable apps accessible, move Gallery under Apps, move firmware update into Device > Support, keep recovery reachable. Every decision is editable. No OS changes in this design phase. The actual v0.7 launcher has Player / Apps / Store / Device, and delegates to stock FiiO Music and settings. New screens are proposals, not already implemented.

## 4. Review

Open [interactive workbench](ui-workbench.html). Select any source ID from the tree. Use the original reference and retest notes, choose a decision, then type the new label, destination, behaviour and test expectation. Explore the independent virtual design using the device panel. Export the JSON and send it back; blank entries stay undecided. The preview does not install firmware or play audio. No destructive actions operate on the host.

Previous tree exports with schema `m6-fw104-map-1` may be imported. Feedback is local to the browser until explicitly exported. Do not include passwords or private firmware keys.
