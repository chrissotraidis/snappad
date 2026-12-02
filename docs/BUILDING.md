# Building SnapPad

Players don't need these steps: [PadMint](https://github.com/chrissotraidis/padmint) runs the build for you (see [Get SnapPad](../README.md#get-snappad)). This guide is for developers who build and test SnapPad from source on their own Mac.

## Build from source

### What you need

- Apple Silicon Mac
- Xcode 26.x with the macOS and iOS SDKs and downloadable Metal Toolchain
- Homebrew, CMake, Ninja, Git, jq, ripgrep, `uv`, Python 3, and Rust/Cargo
- GNU `cpp-16` (`brew install gcc`)
- Approximately 25 GiB of free build space for the existing incremental trees
- Your own legally obtained, unmodified Pokémon Snap (USA) ROM

Verify the host and fetch the pinned ROM-free source inputs:

```sh
git clone https://github.com/chrissotraidis/snappad.git
cd snappad

scripts/check-prerequisites.sh
scripts/clone-sources.sh
scripts/verify-sources.sh
```

Prepare the ignored local ROM, reproduce the exact ROM/ELF, and generate the ahead-of-time core:

```sh
scripts/build-decomp.sh --rom /absolute/path/to/your/pokemon-snap-rom
scripts/generate-game.sh
```

### macOS

```sh
scripts/build-macos-app.sh
open build-macos-app/SnapPad.app
```

The app bundle is ARM64 and ROM-free. The macOS runtime reads the normalized ROM from SnapPad's private Application Support directory; it is never copied into `SnapPad.app`.

### iPhone or iPad Simulator

Build the app, boot **one Simulator at a time**, then install and launch it:

```sh
scripts/build-ios-simulator.sh
xcrun simctl list devices available
xcrun simctl boot "iPhone 17 Pro"
open -a Simulator
xcrun simctl install booted build-ios-simulator/Release-iphonesimulator/SnapPad.app
xcrun simctl launch booted com.chrissotraidis.snappad
```

On first launch, select the ROM through the native Files picker. SnapPad validates the exact revision, normalizes its byte order, and stores the private copy inside that app container. The installed `.app` remains ROM-free.

SnapPad supports landscape only. If iOS 26 Simulator initially leaves its
device frame in portrait, use Simulator's Rotate control once; this is a host
presentation quirk rather than a portrait gameplay mode.

Shut down the active Simulator before changing device classes:

```sh
xcrun simctl terminate booted com.chrissotraidis.snappad || true
xcrun simctl shutdown booted
```

### Physical iPhone or iPad

An unsigned device bundle can be built and audited without credentials:

```sh
scripts/build-ios-device.sh --unsigned
```

To create an installable private development build, connect the device, install an Apple Development identity and provisioning profile, then provide the development team:

```sh
export SNAPPAD_APPLE_TEAM_ID=YOUR_TEAM_ID
scripts/build-ios-device.sh --signed
```

The signed path preserves the same ARM64-only, iOS 15+, ROM-free package boundary. Never uninstall an existing device copy merely to update it when its private ROM, saves, and settings must be preserved.

## Crash capture

After a macOS or Simulator crash, run `scripts/capture-crashes.sh` to collect only new local SnapPad crash evidence.

## Reproducible and private by construction

```mermaid
flowchart LR
    A["SnapPad scripts"] --> B["Pinned ROM-free source"]
    B --> C["Maintained Apple/runtime patches"]
    D["Your supported ROM"] --> E["Ignored exact ROM + ELF + AOT generation"]
    C --> E
    E --> F["ROM-free native app"]
    D --> G["Private first-run import"]
    F --> H["Local gameplay"]
    G --> H
```

`dependencies.lock.json` records exact source revisions and the supported ROM fingerprint. Reference checkouts live under ignored `ref/`; ROM-derived/AOT input lives under ignored `generated/`. Fetch scripts disable upstream push URLs, and maintained patches replay through the local patch driver.

Before publishing or reviewing source, run:

```sh
scripts/check-repo-safety.sh
git diff --check
```

The safety audit rejects game data, generated packages, signing material, likely credentials, tracked reference checkouts, personal paths, and oversized files from the publishable tree and history.

## Project map

| Path | Purpose |
|---|---|
| [`port/apple/`](../port/apple/) | UIKit lifecycle, setup, settings, diagnostics, touch UI, privacy manifest, and app metadata |
| [`port/runtime/`](../port/runtime/) | Native runner, input, renderer bridge, game hooks, paths, saves, and generated-code integration |
| [`config/`](../config/) | Pokémon Snap-specific N64Recomp configuration |
| [`port/patches/`](../port/patches/) | Ordered fixes for pinned N64ModernRuntime, N64Recomp, and RT64 source |
| [`scripts/`](../scripts/) | Fetch, validate, generate, build, test-support, and repository-audit automation |
| [`tests/`](../tests/) | Deterministic input, generation, runtime, packaging, and safety regressions |
| [`docs/`]() | Requirements, architecture evidence, status, performance, safety, and release documentation |
| `ref/` | Ignored pinned source and local reference inputs; never published |
| `generated/` | Ignored ROM-derived and AOT build input; never published |

## Documentation

- [Product requirements and architecture](PRD.md)
- [Current status](STATUS.md)
- [Performance evidence](PERF.md)
- [PaperPad parity contract](PAPERPAD-PARITY.md)
- [Save and accessory behavior](SAVE-AND-ACCESSORIES.md)
- [RSP inventory](RSP.md)
- [Overlay model](OVERLAYS.md)
- [Maintained runtime patches](PATCHES.md)
- [Release readiness](RELEASE-READINESS.md)
- [Rights status](RIGHTS-STATUS.md)
