# SnapPad player guide

The supported ROM, first launch, controls, settings, performance, known limits and diagnostics in detail. Start with the [README](../README.md) to get SnapPad.

## Supported game input

| Game | Revision | Normalized size | Normalized SHA-1 |
|---|---:|---:|---|
| **Pokémon Snap** | USA | 16 MiB | `edc7c49cc568c045fe48be0d18011c30f393cbaf` |
| Pokémon Snap | Japan, PAL, modified/randomized ROMs | — | Not supported |
| Other Nintendo 64 games | Any | — | Not supported; SnapPad is not a general emulator |

SnapPad accepts `.z64`, `.v64`, and `.n64` byte orders, normalizes an ignored local working copy to big-endian, and rejects every other fingerprint. This fingerprint verifies compatibility; it is not a download hint.

## First launch

SnapPad never downloads game data.

1. Launch the macOS, iPhone, iPad, or Simulator app.
2. Choose **Choose ROM**.
3. Select your own supported dump in Files.
4. Wait for exact-revision validation and private normalization.
5. Start with the on-screen Start button, keyboard, or connected controller.

Use **SnapPad Menu → Settings → Manage Game ROM** to replace or remove the private copy later. ROM and save contents are never included in shared diagnostics.

Cancelling Files now returns to the setup screen with a clear message and a
working **Choose ROM** button. It does not close SnapPad or strand the first-run
flow.

## Touch controls and settings

SnapPad retains PaperPad's complete native N64 overlay and interaction model. Phone and tablet layouts are independent, persist locally, and can be moved or reset from Settings.

- **Menu:** the persistent `•••` button opens settings, gyro enablement, diagnostics, and game setup.
- **Touch controls:** analog stick, D-pad, A, B, Z, C-buttons, L, R, and Start cover every Pokémon Snap camera, shutter, item, menu, and pause action.
- **Gyro camera:** choose **Enable Gyro Controls** from `•••` to reveal a movable, resizable **GYRO OFF/ON** button. Turning it on replaces the touch analog camera input with bias-corrected device motion; turning it off restores the analog stick. **Settings → Gyro** provides 50–250% sensitivity plus independent horizontal and vertical inversion. Preview 2 defaults to the physically accepted 190% sensitivity, horizontal inversion off, and vertical inversion on.
- **Layout editor:** move controls independently, link or unlink four-button clusters, adjust scale and opacity, or restore the current device-class defaults.
- **Resolution:** choose Auto or a fixed 1x–4x internal rendering scale.
- **Framing:** Original preserves the largest centered 4:3 image. Fill Screen center-crops that image. Wide (Experimental) asks RT64 to expand the rendered 3D field; Pokémon Snap's reticle, photo framebuffer, and scoring remain 4:3-authored, so Original is the accuracy default.
- **Volume:** adjust and persist master output volume.
- **Diagnostics:** create a reviewable text report through the system share sheet.
- **ROM management:** replace or remove the privately stored supported ROM.

Opening the menu, Settings, share sheet, or ROM picker clears held input, pauses gyro sampling, and hides gameplay targets. Dismissing the sheet restores them only when Touch Controls is enabled. A usable physical controller on Player 1 (left stick plus A, B and Start) pauses gyro sampling and hides gameplay touch targets while keeping the menu available, then restores the prior touch/gyro state after disconnect. Settings → **Auto-hide Touch Controls with Controller** controls this; it is on until you turn it off. While the targets are hidden, the menu offers **Show Touch Controls**, which restores working touch and gyro input with the controller still connected and turns auto-hide off.

### Keyboard and controller bindings

| N64 input | macOS keyboard | N64 input | macOS keyboard |
|---|---|---|---|
| A | `Z` | B | `X` |
| Start | Return | Z | Left Shift |
| L / R | `Q` / `E` | Analog stick | Arrow keys |
| D-pad | `W` `A` `S` `D` | C-buttons | `I` `J` `K` `L` |

SDL-compatible controllers use the left stick, D-pad, face buttons, shoulders, left trigger for Z, and right stick for the C-buttons. Deterministic tests cover assignment, held-input release, reconnect, slot preservation, and foreground reconciliation. Complete physical-device mapping and sleep/reconnect acceptance remain open.

See the [PaperPad parity contract](PAPERPAD-PARITY.md) for the exact source-derived boundary and each audited Pokémon Snap-specific divergence.

## What works

| Area | Current implementation |
|---|---|
| Native code | Static ARM64 game code on Apple targets; no JIT or downloaded executable code |
| Rendering | RT64 presentation through Metal with Retina drawable sizing |
| Audio | Verified recompiled `aspMain` path, native output conversion, bounded queue, and mobile background suspension |
| Game setup | Native ROM selection, three-byte-order normalization, exact revision validation, and private storage |
| Touch | Full N64 overlay, multi-touch, fixed/clamped analog stick, independent phone/tablet layouts, editing, opacity, and reset |
| Display | Auto and fixed 1x–4x internal scales; original 4:3, center-cropped Fill Screen, and default-off experimental expanded projection |
| Input | macOS keyboard/controller support and iOS SDL controller mappings |
| Saves | 128 KiB FlashRAM persistence and cross-device-compatible save files |
| Support | Bounded current/previous logs, session marker, package audits, and privacy-conscious system share sheet |
| Repository safety | Pinned dependencies, maintained patch replay, and ROM/signing/private-data publication checks |

Higher internal resolution improves geometry edges and sampling. It cannot reconstruct detail absent from the original low-resolution text, sprites, or textures.

## Performance

Pokémon Snap's baseline gameplay presentation is approximately 30 fps while the native input and screen-update bridge runs near 60 Hz. SnapPad does not enable an enhanced-framerate patch by default.

On an iPhone 17 Pro Simulator running iOS 26.5, an unattended 45-second live Beach sample measured:

| Signal | Mean | Observed range |
|---|---:|---:|
| Input polling | 59.918 Hz | 55.888–60.878 Hz |
| Screen updates | 59.918 Hz | 55.888–60.878 Hz |
| Presented gameplay frames | 29.937 fps | 27.944–31.000 fps |

The sample contained two one-second intervals below 29 presented fps and one interval below 58 input polls/s, followed by immediate recovery. Because input, screen updates, and presentation dipped together, the current evidence points to a short whole-process/Simulator scheduling stall rather than a sustained renderer-only slowdown. Physical-device profiling remains required before treating Simulator stutter as device behavior.

A matched successful-present interval comparison also found no benefit from
forcing 2x instead of Auto's renderer-confirmed 6x on the iPhone Simulator;
Auto was slightly faster over the same Beach band. SnapPad therefore retains
PaperPad's Auto default while physical-device profiling remains open.

See [Performance evidence](PERF.md) and [Current status](STATUS.md) for longer samples and measurement limits.

## Known limits

- Full progression through River, Cave, Valley, Rainbow Cloud, credits, and every report/album/gallery path is not yet accepted.
- Scene ambience, every cry/UI/shutter effect, pitch, interruption behavior, and long-run audio quality are not comprehensively verified.
- A visible opening terrain seam remains a renderer-correctness issue.
- Controller handoff, system-audio interruption, exact phone grip feel, and physical-device simultaneous touch still need hands-on acceptance. Native iPad two-finger shutter input, phone per-control input, phone settings, diagnostics export, installed-ROM management, same-ROM replacement, and cold relaunch are accepted at Simulator scope.
- A 60-minute mobile soak with mobile memory-growth measurement and broader
  transition stress remain open. A native macOS hour-long transition soak and
  a signed physical-iPad run are complete.
- The Pokémon Snap decompilation and translated-code rights boundary remains
  legally unresolved; the maintainer has authorized this free source snapshot
  and unsigned ROM-free community release, not commercial or official-store
  distribution.

## Diagnostics and bug reports

Open **SnapPad Menu → Diagnostics & Support…** after reproducing a problem.
Choose **Export Diagnostics & Logs…** to create a reviewable report, or
**Open GitHub Issues** to visit SnapPad's issue tracker directly. The report includes:

- app/build, system, screen, settings, and renderer-confirmed resolution metadata;
- only whether a supported-size ROM is present, never ROM or save contents;
- at most the last 512 KiB of current and previous runtime logs; and
- a possible-unclean-session label when the previous run did not remove its private session marker.

Known app-container, home, and temporary paths are sanitized, but arbitrary runtime text is **not guaranteed to be anonymous**. Review and redact the report before sharing it.

Include the SnapPad revision, device and OS, exact reproduction steps, expected and actual behavior, and a screenshot for visual defects. Never attach or request ROMs, extracted assets, generated game code, saves, in-game photographs, signing files, credentials, or private device data.

Developers can collect crash evidence as described in [Building SnapPad](BUILDING.md#crash-capture).
