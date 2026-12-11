#!/usr/bin/env python3
"""Protect the applicable PaperPad README experience in SnapPad's README and guides."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    player_guide = (ROOT / "docs/PLAYER-GUIDE.md").read_text(encoding="utf-8")
    building = (ROOT / "docs/BUILDING.md").read_text(encoding="utf-8")
    required = {
        "status boundary": (readme, "## Current status"),
        "install path": (readme, "## Get SnapPad"),
        "PadMint help anchor": (readme, '<a id="build-from-source"></a>'),
        "FAQ": (readme, "## Frequently asked questions"),
        "diagnostics": (readme, "## Report a problem"),
        "rights": (readme, "## License"),
        "supported input": (player_guide, "## Supported game input"),
        "first launch": (player_guide, "## First launch"),
        "touch/settings": (player_guide, "## Touch controls and settings"),
        "bindings": (player_guide, "### Keyboard and controller bindings"),
        "diagnostics detail": (player_guide, "## Diagnostics and bug reports"),
        "developer path": (building, "## Build from source"),
        "ROM-free graph": (building, "## Reproducible and private by construction"),
    }
    for label, (text, marker) in required.items():
        if marker not in text:
            raise SystemExit(f"README or its guides lost PaperPad-derived {label}: {marker}")
    for boundary in ("never downloads game data", "Releases publish no app"):
        if boundary not in readme:
            raise SystemExit(f"README lost honest boundary: {boundary}")
    if "one Simulator" not in building:
        raise SystemExit("Build guide lost honest boundary: one Simulator")
    for stale_claim in ("SnapPad Preview 3 release", "Preview 3 available",
                        "The GitHub release is an", "The first release is distributed"):
        if stale_claim in readme:
            raise SystemExit(f"README restored a retired download claim: {stale_claim}")
    guide = (ROOT / "docs/INSTALL_IPA.md").read_text(encoding="utf-8")
    for boundary in ("Public SnapPad binary downloads are paused",
                     "there is no current public SnapPad IPA", "existing PadMint recipe",
                     "Apple Silicon Mac with Xcode",
                     "Private source-build instructions",
                     "Do **not** delete SnapPad first."):
        if boundary not in guide:
            raise SystemExit(f"Install guide lost honest boundary: {boundary}")
    for stale_claim in ("SnapPad Preview 3 is published", "/releases/download/",
                        "Download the SnapPad IPA above", "Download the newer IPA"):
        if stale_claim in guide:
            raise SystemExit(f"Install guide restored a retired download claim: {stale_claim}")
    if "no current public SnapPad IPA or PadMint release recipe" in readme + guide:
        raise SystemExit("Documentation hides the existing personal Mac PadMint recipe")
    print("readme_paperpad_coverage_test: applicable PaperPad README structure retained")


if __name__ == "__main__":
    main()
