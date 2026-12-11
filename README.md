# SnapPad

<p align="center">
  <img src="port/apple/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png" width="128" height="128" alt="SnapPad app icon">
</p>

<p align="center">
  <img alt="iOS and iPadOS 15+" src="https://img.shields.io/badge/iOS%20%2F%20iPadOS-15%2B-0A84FF?logo=apple">
  <img alt="Apple Silicon macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon-0A84FF?logo=apple">
  <img alt="RT64 on Metal" src="https://img.shields.io/badge/renderer-RT64%20on%20Metal-5E5CE6">
  <img alt="Statically recompiled game code" src="https://img.shields.io/badge/game%20code-static%20recompilation-FF9F0A">
  <img alt="Experimental" src="https://img.shields.io/badge/status-experimental-FFD60A">
  <img alt="Game data not included" src="https://img.shields.io/badge/game%20data-not%20included-FF453A">
  <a href="https://github.com/chrissotraidis/padmint"><img alt="Build SnapPad with PadMint" src="https://img.shields.io/badge/PadMint-build%20your%20own-3EB489"></a>
  <a href="https://discord.gg/xwHfUD2bxW"><img alt="Join the SnapPad Discord" src="https://img.shields.io/badge/Discord-Join%20the%20community-5865F2?logo=discord&amp;logoColor=white"></a>
</p>

**Pokémon Snap on iPhone, iPad and Apple Silicon Mac, statically recompiled to native ARM64 code.**
SnapPad brings touch controls, an optional gyro camera, controller support,
Metal rendering, saves and private ROM setup to Pokémon Snap. You build it from
your own legally obtained, unmodified Pokémon Snap (USA) ROM.

SnapPad combines the matching [Pokémon Snap decompilation](https://github.com/ethteck/pokemonsnap)
with [N64Recomp](https://github.com/N64Recomp/N64Recomp) and RSPRecomp,
[N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime) and the
[RT64](https://github.com/rt64/rt64) renderer. It is a static recompile of this
one game and plays no other Nintendo 64 games. Its Apple shell and touch layout
are adapted from [PaperPad](https://github.com/chrissotraidis/paperpad). This
repository holds integration source, patches, scripts and documentation. It
contains no ROM, extracted Nintendo assets, generated game code, saves or
in-game photographs.

> [!NOTE]
> **AI disclosure:** SnapPad uses substantial AI assistance for code, tests,
> documentation, debugging and maintenance. Some support replies and maintenance
> tasks are automated. There is no audited percentage of AI-generated code.
> Build, test and device records describe what was checked. This disclosure
> concerns SnapPad's workflow, not the authorship of its upstream projects.

<a id="build-from-source"></a>
## Get SnapPad

Releases publish no app, because every copy contains code made from your ROM.
[PadMint](https://github.com/chrissotraidis/padmint) builds your own copy on
your Mac, and your ROM never leaves it.

You need an Apple Silicon Mac with Xcode 26 or newer (with its iOS platform),
[Homebrew](https://brew.sh), and your own Pokémon Snap (USA) ROM as `.z64`,
`.v64` or `.n64`. Once, in Terminal:

```sh
brew install cmake ninja jq ripgrep uv rust gcc
xcodebuild -downloadComponent MetalToolchain
```

1. Download [PadMint](https://github.com/chrissotraidis/padmint/releases/latest)
   (0.5.5 or newer), unzip it and double-click `PadMint.command`.
2. Choose **Pokémon Snap**, then **iPhone or iPad** or **This Mac**, and give
   PadMint your ROM. PadMint checks and decompiles it privately on your Mac. For
   iPhone and iPad it saves an IPA, and on a Mac it saves `SnapPad.app`.
3. Install the IPA with AltStore Classic or another tool that re-signs an
   unsigned IPA (see the [installation guide](docs/INSTALL_IPA.md)). On a Mac,
   move `SnapPad.app` to Applications.
4. Open SnapPad, choose **Choose ROM** and select the same ROM in Files.
   SnapPad checks the exact revision and keeps a private copy.

SnapPad needs no JIT and never downloads game data. Your copy contains code
made from your ROM, so keep it for yourself.

**Updating:** install the new copy over SnapPad with the same tool and Apple ID,
and your saves stay. Don't delete SnapPad first. With a free Apple ID, apps need
a refresh every seven days and count toward Apple's three-active-app limit.

**No Mac?** Building SnapPad for iPhone or iPad needs an Apple Silicon Mac
today. SnapPad reads your own ROM while it builds, so it can't use [GitHub's
Mac](https://github.com/chrissotraidis/padmint#no-mac-build-on-githubs-mac) the
way some other ports do, because that would mean uploading your game file. A
Windows build is in progress, and [PadMint's Windows
list](https://github.com/chrissotraidis/padmint/blob/main/docs/WINDOWS.md) shows
where it stands.

The supported ROM, first launch, controls and settings are covered in the
[player guide](docs/PLAYER-GUIDE.md).

## Current status

SnapPad 0.2.5 is the current release. It adds retry and resume handling for
interrupted or partial MIPS binutils downloads ([#22](https://github.com/chrissotraidis/snappad/pull/22))
and the private Windows ROM-to-module backend ([#12](https://github.com/chrissotraidis/snappad/pull/12)).
The iPhone, iPad and Mac game code is unchanged from 0.2.4 (and 0.2.3 on iOS,
which was installed over the previous build on an iPad Pro connected to a
1280×720 TV in November 2026, with saves kept, and played with a controller).

- **iPad:** on 31 August 2026 a signed build on a 12.9-inch iPad Pro (iPadOS
  26.6) completed Beach photo selection, Professor Oak's scoring and progression
  to the next course.
- **Mac:** the first-play photograph and scoring loop, FlashRAM save and reload,
  clean exit and a 60-minute transition soak passed.
- **iPhone:** the ARM64 build and shared mobile input path work, and the phone
  layout passed in the iPhone Simulator. Hands-on iPhone testing is limited.
- **iOS 27:** 0.2.1 added the UIKit scene startup that apps built with Xcode 27
  need. It has not been checked on an iOS 27 device yet.

Still open: full progression through River, Cave, Valley, Rainbow Cloud and the
credits, broad audio verification, a visible opening terrain seam, complete
physical controller mapping and reconnect, and a 60-minute mobile soak. There is
no App Store or TestFlight build.

See [known limits and performance](docs/PLAYER-GUIDE.md#known-limits),
[project status](docs/STATUS.md), [performance evidence](docs/PERF.md) and
[release readiness](docs/RELEASE-READINESS.md).

## Frequently asked questions

<details>
<summary><strong>Does SnapPad include Pokémon Snap?</strong></summary>

No. You must provide your own legally obtained, unmodified Pokémon Snap (USA)
ROM. Do not request game data or download links.

</details>

<details>
<summary><strong>Which ROM do I need?</strong></summary>

Pokémon Snap (USA), 16 MiB. SnapPad accepts `.z64`, `.v64` and `.n64` byte
orders, normalizes a private working copy to big-endian and accepts only the
normalized SHA-1 `edc7c49cc568c045fe48be0d18011c30f393cbaf`. Japan, PAL,
modified and randomized ROMs are not supported. See the
[player guide](docs/PLAYER-GUIDE.md#supported-game-input).

</details>

<details>
<summary><strong>Is there an IPA, TestFlight, or App Store build?</strong></summary>

No. PadMint builds your own copy from your ROM, as described in
[Get SnapPad](#get-snappad). Earlier public preview IPAs are retired. There is
no TestFlight or App Store build.

</details>

<details>
<summary><strong>Is the game playable?</strong></summary>

Yes. The same core completes the macOS first-play loop, runs the accepted mobile
gameplay flow and has been played on a physical iPad Pro. Full-game progression,
long mobile soaks and dedicated physical-iPhone coverage are still ongoing.

</details>

<details>
<summary><strong>Why does gameplay report about 30 fps?</strong></summary>

That is the game's original presentation cadence. Input and screen updates run
near 60 Hz. SnapPad doesn't enable a higher-frame-rate patch. See
[performance](docs/PLAYER-GUIDE.md#performance).

</details>

<details>
<summary><strong>Does it support physical controllers?</strong></summary>

Yes, through SDL2. A controller on Player 1 with a left stick plus A, B and
Start hides the touch controls, and **Show Touch Controls** in the menu brings
them back. **Settings → Auto-hide Touch Controls with Controller** turns hiding
off. Complete physical iPhone and iPad mapping, wired and Bluetooth reconnect
and sleep behavior are still being checked. See the
[controller bindings](docs/PLAYER-GUIDE.md#keyboard-and-controller-bindings).

</details>

<details>
<summary><strong>Is the entire game verified?</strong></summary>

No. Testing covers the first-play loop, early courses, targeted progression
paths, save persistence and mobile bring-up. A full-game regression and longer
device soak remain open.

</details>

## Report a problem

After reproducing a problem, open **SnapPad Menu → Diagnostics & Support…**.
Choose **Export Diagnostics & Logs…** to create a report, or **Open GitHub
Issues** to visit the [issue tracker](https://github.com/chrissotraidis/snappad/issues).
The report never contains ROM or save contents, but runtime text isn't
guaranteed to be anonymous, so review and redact it before sharing. See
[what the report includes](docs/PLAYER-GUIDE.md#diagnostics-and-bug-reports).

Include the SnapPad version, device and OS, exact steps, expected and actual
behavior, and a screenshot for visual problems. Never attach ROMs, extracted
assets, generated game code, saves, in-game photographs, signing files,
credentials or private device data.

## Build and contribute

Development uses an Apple Silicon Mac, Xcode 26.x with the Metal Toolchain, and
CMake, Ninja, Git, jq, ripgrep, `uv`, Python 3, Rust and GNU `cpp-16`. In a clean
checkout:

```sh
scripts/check-prerequisites.sh
scripts/clone-sources.sh
scripts/verify-sources.sh
```

ROMs, generated game code, saves and signing material stay in ignored folders.
Run `scripts/check-repo-safety.sh` before publishing.

[Build instructions](docs/BUILDING.md) · [Product requirements](docs/PRD.md) ·
[Maintained patches](docs/PATCHES.md) · [PaperPad parity](docs/PAPERPAD-PARITY.md) ·
[Release checklist](docs/RELEASE_CHECKLIST.md)

## Community and support

[Join the Discord](https://discord.gg/xwHfUD2bxW) for help and news. It is one
community for SnapPad and its sibling projects, such as KartPad, BlueWake and
MeleePad. Ask about setup, building with PadMint and installing, share how it
runs on your device, and hear about new releases first.

Found a bug? [Open an issue](https://github.com/chrissotraidis/snappad/issues)
with your device, its OS version and the steps that led to it.

<a id="legal-and-rights-boundary"></a>
## License

SnapPad builds on the Pokémon Snap decompilation, PaperPad, Paper-Mario-ReCut,
N64Recomp, N64ModernRuntime, RSPRecomp, RT64, mupen64plus-rsp-hle, SDL2, zstd,
and their contributors. Each project keeps its own copyright and license terms.

The pinned Pokémon Snap decompilation has no general root license. A ROM-free
package does not by itself establish redistribution permission, and static
recompilation may still embody translated game logic. SnapPad's own code is
released under the [GNU GPL v3](LICENSE). The maintainer explicitly authorized the
free v0.1.0 source snapshot and unsigned ROM-free IPA on 28 August 2026 and
Preview 2 on 31 August 2026. Those decisions do not grant rights in upstream code
or Nintendo material and are not legal advice. See
[Rights and licenses](RIGHTS_AND_LICENSES.md), [rights status](docs/RIGHTS-STATUS.md)
and [release readiness](docs/RELEASE-READINESS.md).

## Legal

SnapPad is an unofficial, fan-made project. It is not affiliated with, endorsed
by, or sponsored by Nintendo. Pokémon and related names are trademarks of
Nintendo, Creatures Inc. and GAME FREAK inc. This repository contains no game
data, ROMs, or extracted assets. To use it, you need your own legally obtained
copy of the game, and you build it yourself on your own machine. Please don't
share game files or builds made from them.
