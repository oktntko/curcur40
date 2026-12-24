# -*- coding: utf-8 -*-
"""
Render all 3D preview images for curcur40 into docs/assets/:
- Full Assembly (ISO, Top, Bottom) from cases/assemblies/assembly-full-desk.step via cadgen
- Carrying Box & Snap Lid Assemblies (ISO, Mouth) via cadgen
- Left & Right Main PCBs (Top, Bottom, ISO) via kicad-cli pcb render
- Left & Right Top Plates via kicad-cli pcb render
"""
import os
import subprocess
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
ASSETS_DIR = WORKSPACE / "docs" / "assets"
KICAD_CLI = Path(os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad-cli.exe"))
UVX_EXE = Path(os.path.expandvars(r"%USERPROFILE%\.local\bin\uvx.exe"))


def render_kicad_pcb(pcb_path: Path, out_path: Path, side="top", rotate=None, width=1600, height=1200):
    cmd = [
        str(KICAD_CLI),
        "pcb",
        "render",
        "--quality",
        "high",
        "--preset",
        "follow_pcb_editor",
        "--side",
        side,
        "--width",
        str(width),
        "--height",
        str(height),
        "-o",
        str(out_path),
    ]
    if rotate:
        cmd.extend(["--rotate", rotate])
    cmd.append(str(pcb_path))
    print(f"Rendering {out_path.name} from {pcb_path.name} ({side})...")
    subprocess.run(cmd, check=True)


def _run_cadgen_snapshot(step_path: Path, view_name: str, out_path: Path, w: int, h: int):
    print(f"Rendering {out_path.name} from {step_path.name} ({view_name})...", flush=True)
    subprocess.run(
        [
            str(UVX_EXE),
            "--no-config",
            "--managed-python",
            "--python",
            "3.13",
            "--from",
            "cadgen==0.7.26",
            "cadgen",
            "step",
            "snapshot",
            str(step_path),
            str(out_path),
            "--camera",
            view_name,
            "--width",
            str(w),
            "--height",
            str(h),
        ],
        check=True,
    )


def render_assembly_step(variant="choc"):
    step_jobs = [
        (WORKSPACE / "cases" / "assemblies" / f"assembly-full-{variant}.step", "iso", ASSETS_DIR / "render_full_assembly_iso.png", 1600, 1000),
        (WORKSPACE / "cases" / "assemblies" / f"assembly-full-{variant}.step", "top", ASSETS_DIR / "render_full_assembly_top.png", 1600, 1000),
        (WORKSPACE / "cases" / "assemblies" / f"assembly-full-{variant}.step", "bottom", ASSETS_DIR / "render_full_assembly_bottom.png", 1600, 1000),
        (WORKSPACE / "cases" / "trackball-cup.step", "iso", ASSETS_DIR / "trackball_cup_render.png", 1200, 1000),
        (WORKSPACE / "cases" / "assemblies" / "trackball-cup-with-ball.step", "iso", ASSETS_DIR / "trackball_cup_with_ball_render.png", 1200, 1000),
    ]
    for step_path, view_name, out_path, w, h in step_jobs:
        _run_cadgen_snapshot(step_path, view_name, out_path, w, h)


def render_option_gallery():
    """Render gallery images for Choc x 19mm, MX x 25mm (ISO / Top / Front), and 19mm cup."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    option_jobs = [
        # Variant & ball option isometric views
        (WORKSPACE / "cases" / "assemblies" / "assembly-full-choc-19mm.step", "iso", ASSETS_DIR / "render_full_assembly_choc_19mm_iso.png", 1600, 1000),
        (WORKSPACE / "cases" / "assemblies" / "assembly-full-mx.step", "iso", ASSETS_DIR / "render_full_assembly_mx_iso.png", 1600, 1000),
        # Variant & ball option top views
        (WORKSPACE / "cases" / "assemblies" / "assembly-full-choc-19mm.step", "top", ASSETS_DIR / "render_full_assembly_choc_19mm_top.png", 1600, 1000),
        (WORKSPACE / "cases" / "assemblies" / "assembly-full-mx.step", "top", ASSETS_DIR / "render_full_assembly_mx_top.png", 1600, 1000),
        # Horizontal front-elevation views (shows keycap top vs trackball apex heights clearly)
        (WORKSPACE / "cases" / "assemblies" / "assembly-full-choc-19mm.step", "front", ASSETS_DIR / "render_full_assembly_choc_19mm_front.png", 1600, 600),
        (WORKSPACE / "cases" / "assemblies" / "assembly-full-mx.step", "front", ASSETS_DIR / "render_full_assembly_mx_front.png", 1600, 600),
        # 19mm drop-in trackball cup renders
        (WORKSPACE / "cases" / "trackball-cup-19mm.step", "iso", ASSETS_DIR / "trackball_cup_19mm_render.png", 1200, 1000),
        (WORKSPACE / "cases" / "assemblies" / "trackball-cup-19mm-with-ball.step", "iso", ASSETS_DIR / "trackball_cup_19mm_with_ball_render.png", 1200, 1000),
    ]
    for step_path, view_name, out_path, w, h in option_jobs:
        _run_cadgen_snapshot(step_path, view_name, out_path, w, h)


def main(variant="choc"):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Full Assembly STEP Renders
    render_assembly_step(variant=variant)

    # 2. Left Main PCB Renders
    left_pcb = WORKSPACE / "pcbs" / "left" / f"curcur40-left-{variant}.kicad_pcb"
    render_kicad_pcb(left_pcb, ASSETS_DIR / "render_left_top.png", side="top", width=1600, height=1000)
    render_kicad_pcb(left_pcb, ASSETS_DIR / "render_left_bottom.png", side="bottom", width=1600, height=1000)
    render_kicad_pcb(
        left_pcb, ASSETS_DIR / "render_left_iso.png", side="top", rotate="-35,0,25", width=1600, height=1100
    )

    # 3. Right Main PCB Renders
    right_pcb = WORKSPACE / "pcbs" / "right" / f"curcur40-right-{variant}.kicad_pcb"
    render_kicad_pcb(right_pcb, ASSETS_DIR / "render_right_top.png", side="top", width=1600, height=1200)
    render_kicad_pcb(right_pcb, ASSETS_DIR / "render_right_bottom.png", side="bottom", width=1600, height=1200)
    render_kicad_pcb(
        right_pcb, ASSETS_DIR / "render_right_iso.png", side="top", rotate="-35,0,-25", width=1600, height=1200
    )

    # 3b. PMW3360 Sensor Sub-PCB Renders
    pmw_pcb = WORKSPACE / "pcbs" / "pmw3360" / "curcur40-pmw3360.kicad_pcb"
    render_kicad_pcb(pmw_pcb, ASSETS_DIR / "render_pmw3360_top.png", side="top", width=1000, height=1000)
    render_kicad_pcb(pmw_pcb, ASSETS_DIR / "render_pmw3360_bottom.png", side="bottom", width=1000, height=1000)

    # 4. Top Plate Renders
    left_plate = WORKSPACE / "plates" / "pcb" / "plate-top-left.kicad_pcb"
    right_plate = WORKSPACE / "plates" / "pcb" / "plate-top-right.kicad_pcb"
    render_kicad_pcb(left_plate, ASSETS_DIR / "render_plate_left.png", side="top", width=1400, height=1000)
    render_kicad_pcb(right_plate, ASSETS_DIR / "render_plate_right.png", side="top", width=1600, height=1200)

    print(f"All preview images for variant '{variant}' rendered into docs/assets/ successfully!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Render curcur40 3D preview images.")
    parser.add_argument("--variant", choices=("choc", "mx"), default="choc")
    parser.add_argument("--options-only", action="store_true", help="Render only option gallery images (Choc 19mm, MX 25mm, front profiles, 19mm cup).")
    args = parser.parse_args()
    if args.options_only:
        render_option_gallery()
    else:
        main(variant=args.variant)
        render_option_gallery()
