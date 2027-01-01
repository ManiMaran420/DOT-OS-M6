# DOT M6 · UI development roadmap (v0.8 design gate)

## 1. Evidence first

The retained FW1.0.4 UI map was generated from the original firmware inspection, manifest/resource index and M6 manual. Its recorded stock SHA-256 is `18aade002af1f2822c27fa3d55a76b980e628a864aceb0ada4c52b8977fece9c`. This iteration recovers the earlier map, not the original ZIP; no new extraction or live verification is claimed. The 266 entries break down into 189 manual/stock-map entries, 53 APK-only candidates requiring device confirmation, and 24 historical DOT v0.6 entries. The counts include groups, not 266 distinct screens. The 12-package index records compiled resources, not necessarily reachable screens. No stock graphics or proprietary packages are published.

## 2. Roadmap, in order

| Gate | Deliverable | Acceptance |
|---|---|---|
| A: inventory | Preserve stable original screen/control IDs and evidence; check APK-only candidates against actual M6 | User can identify every item and record keep/hide/move/redesign; no unsupported M9 features |
| B: design | Original DOT 480×800 shell, high contrast, 48px touch targets, Precision Void direction: near-black instrument panels, user-selectable accent, dot-matrix, editable home, static graphics by default | User reviews theme and navigation, marks changes by ID |
| C: virtual | Interactive browser prototype, mock controls, all 266 tree entries searchable/editable; feedback export/import | Navigation, back, playback, volume, ten-band EQ, settings, store and local update simulation; user edits palette, widget visibility/order and exports decisions |
| D: implementation | Port approved shell into Java/API24 launcher; delegate privileged actions to stock Android/FiiO activities | No rogue permissions; preserve fallback Home, updater, audio HAL and framework |
| E: staged integration | Only after stock diagnostics and APK test, design SystemUI/lock screen/settings replacements as separate changes | Verify dependencies and native API/permission boundaries; no blind APK re-signing or framework patching |
| F: TEST firmware | Use existing release gate and private signing workflow | Offline APK/catalog, ext4 diff, OTA signature/CRC; physical boot, audio, power, network and rollback pending |
| G: release | Hardware regression and user design sign-off | Every enabled function measured; no production claim before evidence |

## 3. Design proposal — Precision Void direction (review pending)

The user selected **user-selectable colours, custom home layout and dot-matrix icons** with their Precision Void prototype as the visual reference. The proposal is an independent implementation using original DOM elements, not a publication of the private Site's source. See [UI design specification](UI-DESIGN.md).

The new 480×800 shell uses a black background, thin cool-gray borders, cyan default accent, matrix clock, technical now-playing card, compact dashboard metrics, 10-band dot-matrix EQ, circular static dot artwork and five-tab dock (Home / Music / EQ / Files / Apps). Settings, library, store, recovery and update remain available through Apps, quick controls and the functional tree. The design studio provides preset and custom colours, dot density, per-widget visibility and ordering of the six home modules. Store those preferences with each decision export; older exports remain compatible.

Preview values, charts, playback and actions are synthetic. Unsupported commands are not exposed as native features. The design does not claim codec, gain, temperature, memory or storage readings until the real APIs and hardware are verified. No stock APK deletion or firmware modifications in this stage. Existing v0.7 fallback and signing/recovery policies stay intact.

## 4. Review

Open [interactive workbench](ui-workbench.html). Select any source ID from the tree. Use the original reference and retest notes, choose a decision, then type the new label, destination, behaviour and test expectation. Explore the independent virtual design using the device panel; choose Design studio to customize palette, dot size and home modules. Export the JSON and send it back; blank entries stay undecided. The preview does not install firmware or play audio. No destructive actions operate on the host.

Previous tree exports with schema `m6-fw104-map-1` may be imported. Feedback is local to the browser until explicitly exported. Do not include passwords or private firmware keys.

### Visual asset review gate

Before porting to native Android, use Design/select mode in the workbench to tap any rendered control or surface, open its linked Design brief, and attach your own raster icon, image/GIF or style reference. The original 266 entries remain intact; 42 separate proposed DOT entries describe new visual modules, dock, studio and monitor. Browse by readable category, name, index or current screen. Test mode retains simulated behavior. Export the JSON including the local attachments and send it back; no assets are published automatically. Confirm each imported asset's permissions and native memory/animation budget before including it in firmware.
