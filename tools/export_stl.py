#!/usr/bin/env python3
"""Export every AgentLight part to STL (and optional PNG previews).

Usage:
    python tools/export_stl.py                    # all parts -> stl/
    python tools/export_stl.py head coupon        # selected parts
    python tools/export_stl.py --png              # also render docs/images/*.png
    python tools/export_stl.py -D board_l=52 -D board_w=21   # parameter overrides

OpenSCAD is located via the OPENSCAD environment variable, PATH, or the
default Windows install directory.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAD = ROOT / "cad" / "agentlight.scad"
STL_DIR = ROOT / "stl"
IMG_DIR = ROOT / "docs" / "images"

PARTS = ["head", "head_panel", "stem", "base", "base_cover", "lenses", "coupon"]
PREVIEWS = {
    "assembly": "--camera=185,-345,240,0,-3,65 --imgsize=900,1200",
    "exploded": "--camera=180,-330,240,0,0,80 --imgsize=900,1400",
    "section": "--camera=320,0,90,0,0,65 --imgsize=900,1200",
}


def find_openscad() -> str:
    candidates = [
        os.environ.get("OPENSCAD"),
        shutil.which("openscad.com"),
        shutil.which("openscad"),
        r"C:\Program Files\OpenSCAD\openscad.com",
        r"C:\Program Files\OpenSCAD\openscad.exe",
        "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    sys.exit("OpenSCAD not found. Install it or set the OPENSCAD environment variable.")


def run(openscad: str, out: Path, part: str, defines: list[str], extra: list[str]) -> None:
    cmd = [openscad, "-o", str(out), "-D", f'PART="{part}"']
    for d in defines:
        cmd += ["-D", d]
    cmd += extra + [str(SCAD)]
    print(f"-> {out.relative_to(ROOT)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    log = res.stdout + res.stderr
    if res.returncode != 0 or "ERROR" in log or "Assertion" in log:
        print(log)
        sys.exit(f"OpenSCAD failed for part '{part}'")
    for line in log.splitlines():
        if "WARNING" in line or "Volumes" in line or "Simple" in line:
            print("   ", line.strip())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts", nargs="*", default=PARTS, help=f"parts to export (default: all) {PARTS}")
    ap.add_argument("-D", dest="defines", action="append", default=[], help="OpenSCAD parameter override")
    ap.add_argument("--png", action="store_true", help="also render preview images")
    args = ap.parse_args()

    openscad = find_openscad()
    STL_DIR.mkdir(exist_ok=True)
    for part in args.parts:
        if part not in PARTS:
            sys.exit(f"Unknown part '{part}'. Choose from {PARTS}")
        run(openscad, STL_DIR / f"agentlight_{part}.stl", part, args.defines, [])

    if args.png:
        IMG_DIR.mkdir(parents=True, exist_ok=True)
        for name, opts in PREVIEWS.items():
            run(openscad, IMG_DIR / f"{name}.png", name, args.defines,
                opts.split() + ["--colorscheme=Tomorrow", "--projection=p"])


if __name__ == "__main__":
    main()
