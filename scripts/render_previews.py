# -*- coding: utf-8 -*-
"""
Render all 3D preview images for curcur40 into docs/assets/:
- Full Assembly (ISO, Top, Front, Bottom) via cadgen orthographic fixed-scale cameras + dimension overlays
- 25mm & 19mm Trackball Cups (solo & with ball) via identical orthographic fixed-scale cameras + dimension overlays
- Left & Right Main PCBs (Top, Bottom, ISO) via kicad-cli pcb render
- Left & Right Top Plates via kicad-cli pcb render
"""
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
ASSETS_DIR = WORKSPACE / "docs" / "assets"
KICAD_CLI = Path(os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad-cli.exe"))
UVX_EXE = Path(os.path.expandvars(r"%USERPROFILE%\.local\bin\uvx.exe"))

# Fixed orthographic camera presets so paired gallery images share 100% identical scale & framing
CAM_ASM_ISO = {
    "position": [220.0, -330.0, 210.0],
    "target": [0.0, -78.74, 15.0],
    "up": [0.0, 0.0, 1.0],
    "orthographicHalfHeight": 98.0,
}
CAM_ASM_TOP = {
    "position": [0.0, -78.74, 400.0],
    "target": [0.0, -78.74, 0.0],
    "up": [0.0, 1.0, 0.0],
    "orthographicHalfHeight": 106.0,
}
CAM_ASM_FRONT = {
    "position": [0.0, -480.0, 20.0],
    "target": [0.0, -78.74, 20.0],
    "up": [0.0, 0.0, 1.0],
    "orthographicHalfHeight": 64.0,
}
CAM_CUP_ISO = {
    "position": [68.0, -68.0, 48.0],
    "target": [0.0, 0.0, 14.5],
    "up": [0.0, 0.0, 1.0],
    "orthographicHalfHeight": 24.5,
}
DISPLAY_ORTHO = {"mode": "solid", "camera": {"projection": "orthographic"}}


def _project_ortho(pt, cam, width: int, height: int):
    """Exact 3D -> 2D pixel projection for cadgen orthographic camera."""
    px, py, pz = cam["position"]
    tx, ty, tz = cam["target"]
    ux, uy, uz = cam["up"]

    fx, fy, fz = tx - px, ty - py, tz - pz
    fn = math.sqrt(fx * fx + fy * fy + fz * fz)
    fx, fy, fz = fx / fn, fy / fn, fz / fn

    # right = normalize(forward x up)
    rx = fy * uz - fz * uy
    ry = fz * ux - fx * uz
    rz = fx * uy - fy * ux
    rn = math.sqrt(rx * rx + ry * ry + rz * rz)
    rx, ry, rz = rx / rn, ry / rn, rz / rn

    # true_up = right x forward
    vx = ry * fz - rz * fy
    vy = rz * fx - rx * fz
    vz = rx * fy - ry * fx

    dx, dy, dz = pt[0] - tx, pt[1] - ty, pt[2] - tz
    xc = dx * rx + dy * ry + dz * rz
    yc = dx * vx + dy * vy + dz * vz

    px_per_mm = (height / 2.0) / float(cam["orthographicHalfHeight"])
    u = width / 2.0 + xc * px_per_mm
    v = height / 2.0 - yc * px_per_mm
    return (u, v)


def _load_font(size: int):
    from PIL import ImageFont
    for fp in (
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\meiryob.ttc",
    ):
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _draw_arrow(draw, p1, p2, color, width=3, head_len=11, head_w=5):
    draw.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    for tip, sgn in ((p1, 1.0), (p2, -1.0)):
        bx, by = tip[0] + sgn * ux * head_len, tip[1] + sgn * uy * head_len
        poly = [
            tip,
            (bx + nx * head_w, by + ny * head_w),
            (bx - nx * head_w, by - ny * head_w),
        ]
        draw.polygon(poly, fill=color)


def _draw_label_box(draw, cx, cy, text, font, text_color, bg_color=(255, 255, 255, 230), border_color=None, pad_x=8, pad_y=4):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0, y0 = cx - tw / 2 - pad_x, cy - th / 2 - pad_y
    x1, y1 = cx + tw / 2 + pad_x, cy + th / 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=bg_color, outline=border_color, width=2 if border_color else 0)
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=text_color)


def _draw_dim_segment(draw, p_a, p_b, ext_a, ext_b, text, font, color, text_offset=(0, 0), dashed_guides=None):
    # Extension lines
    if ext_a is not None:
        draw.line([ext_a, p_a], fill=(*color[:3], 150) if len(color) == 4 else color, width=2)
    if ext_b is not None:
        draw.line([ext_b, p_b], fill=(*color[:3], 150) if len(color) == 4 else color, width=2)
    if dashed_guides:
        for g1, g2 in dashed_guides:
            dx, dy = g2[0] - g1[0], g2[1] - g1[1]
            L = math.hypot(dx, dy)
            step = 10.0
            n = max(1, int(L / step))
            for i in range(0, n, 2):
                t0 = i / n
                t1 = min(1.0, (i + 1) / n)
                draw.line(
                    [(g1[0] + dx * t0, g1[1] + dy * t0), (g1[0] + dx * t1, g1[1] + dy * t1)],
                    fill=color,
                    width=2,
                )
    _draw_arrow(draw, p_a, p_b, color, width=3)
    mx = 0.5 * (p_a[0] + p_b[0]) + text_offset[0]
    my = 0.5 * (p_a[1] + p_b[1]) + text_offset[1]
    _draw_label_box(draw, mx, my, text, font, text_color=color, border_color=color)


def _find_fg_bbox(img, x0=0, x1=None, y0=0, y1=None, tol=12):
    """Find bounding box (xmin, ymin, xmax, ymax) of non-background pixels inside a region."""
    w, h = img.size
    x1 = w if x1 is None else x1
    y1 = h if y1 is None else y1
    px = img.load()
    bg = px[4, 4]
    mnx, mny, mxx, mxy = x1, y1, x0, y0
    found = False
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = px[x, y]
            if abs(c[0] - bg[0]) + abs(c[1] - bg[1]) + abs(c[2] - bg[2]) > tol:
                if x < mnx:
                    mnx = x
                if x > mxx:
                    mxx = x
                if y < mny:
                    mny = y
                if y > mxy:
                    mxy = y
                found = True
    return (mnx, mny, mxx, mxy) if found else None


def annotate_front_view(img_path: Path, key_top_mm: float, ball_top_mm: float, ball_diam_mm: float, variant_label: str):
    from PIL import Image, ImageDraw
    img = Image.open(img_path).convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = img.size
    font = _load_font(22)
    font_sm = _load_font(20)

    # Detect exact pixel bounds of Left & Right halves directly from rendered foreground
    lb = _find_fg_bbox(img, 0, w // 2, 0, h)
    rb = _find_fg_bbox(img, w // 2, w, 0, h)
    y_bot = max(lb[3], rb[3])
    y_key = lb[1]
    y_ball = rb[1]
    px_per_mm = (y_bot - y_key) / key_top_mm
    y_case = y_bot - 23.0 * px_per_mm

    c_case = (51, 65, 85, 255)      # slate
    c_key = (37, 99, 235, 255)      # blue
    c_ball = (5, 150, 105, 255)     # emerald

    # 1. Case height 23.0 mm (left outside; label neatly placed just above arrow top so it never clips)
    x_c = lb[0] - 24
    _draw_dim_segment(
        draw, (x_c, y_bot), (x_c, y_case),
        (lb[0], y_bot), (lb[0], y_case),
        "Case 23.0 mm", font_sm, c_case, text_offset=(54, -(y_bot - y_case) * 0.5 - 32),
    )

    # 2. Keycap top height (center gap)
    x_k = (lb[2] + rb[0]) * 0.5
    _draw_dim_segment(
        draw, (x_k, y_bot), (x_k, y_key),
        (lb[2], y_bot), (lb[2], y_key),
        f"Key {key_top_mm:.1f} mm", font_sm, c_key, text_offset=(0, 0),
    )

    # 3. Ball apex height (right outside; label placed above-left of arrow top so it never clips)
    x_b = rb[2] + 24
    ball_top_bb = _find_fg_bbox(img, rb[0] + int(0.30 * (rb[2] - rb[0])), rb[0] + int(0.65 * (rb[2] - rb[0])), max(0, y_ball - 2), y_ball + 6)
    x_ball_cx = 0.5 * (ball_top_bb[0] + ball_top_bb[2]) if ball_top_bb else (rb[0] + 60)
    _draw_dim_segment(
        draw, (x_b, y_bot), (x_b, y_ball),
        (rb[2], y_bot), (x_ball_cx, y_ball),
        f"Ball {ball_top_mm:.1f} mm", font_sm, c_ball, text_offset=(-64, -(y_bot - y_ball) * 0.5 - 26),
        dashed_guides=[((x_ball_cx, y_ball), (x_b, y_ball))],
    )

    # 4. Delta (Ball apex - Keycap top) right next to ball
    delta = ball_top_mm - key_top_mm
    x_d = x_ball_cx + int(ball_diam_mm * 0.5 * px_per_mm) + 22
    _draw_dim_segment(
        draw, (x_d, y_key), (x_d, y_ball),
        None, None,
        f"+{delta:.1f} mm", font, c_ball, text_offset=(62, -24),
        dashed_guides=[
            ((rb[0] - 8, y_key), (x_d + 16, y_key)),
            ((rb[0] - 8, y_ball), (x_d + 16, y_ball)),
        ],
    )

    # Title badge top-left
    _draw_label_box(draw, 210, 38, f"{variant_label}  (Ball Ø{ball_diam_mm:.0f} mm)", font, (15, 23, 42, 255), border_color=(148, 163, 184, 255))

    Image.alpha_composite(img, overlay).convert("RGB").save(img_path)


def annotate_top_view(img_path: Path, ball_diam_mm: float, variant_label: str, tb_dx: float = 0.0):
    from PIL import Image, ImageDraw
    img = Image.open(img_path).convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = img.size
    font = _load_font(24)
    font_sm = _load_font(22)

    lb = _find_fg_bbox(img, 0, w // 2, 0, h)
    rb = _find_fg_bbox(img, w // 2, w, 0, h)
    px_per_mm = (lb[2] - lb[0]) / 118.30

    c_case = (51, 65, 85, 255)
    c_ball = (5, 150, 105, 255)

    # Left half width 118.3 mm
    y_w = lb[1] - 34
    _draw_dim_segment(
        draw, (lb[0], y_w), (lb[2], y_w),
        (lb[0], lb[1]), (lb[2], lb[1]),
        "118.3 mm", font_sm, c_case, text_offset=(0, -24),
    )

    # Right half depth 95.8 mm (label placed cleanly above arrow top so it never clips right edge)
    x_d = rb[2] + 24
    _draw_dim_segment(
        draw, (x_d, rb[1]), (x_d, rb[3]),
        (rb[2], rb[1]), (rb[2] - int(36.6 * px_per_mm), rb[3]),
        "95.8 mm", font_sm, c_case, text_offset=(-42, -(rb[3] - rb[1]) * 0.5 - 26),
    )

    # Ball diameter callout below ball (ball center is 55.2375 + tb_dx mm right of right-case left edge X=17.05)
    cx_b = rb[0] + (55.2375 + tb_dx) * px_per_mm
    r_px = (ball_diam_mm / 2.0) * px_per_mm
    y_b = rb[3] + 34
    _draw_dim_segment(
        draw, (cx_b - r_px, y_b), (cx_b + r_px, y_b),
        (cx_b - r_px, rb[3] - 17.1 * px_per_mm), (cx_b + r_px, rb[3] - 17.1 * px_per_mm),
        f"Ø{ball_diam_mm:.0f} mm", font_sm, c_ball, text_offset=(0, 26),
    )

    _draw_label_box(draw, 195, 42, variant_label, font, (15, 23, 42, 255), border_color=(148, 163, 184, 255))
    Image.alpha_composite(img, overlay).convert("RGB").save(img_path)


def annotate_cup_view(img_path: Path, total_h_mm: float, rim_h_mm: float, ball_diam_mm: float | None, title_label: str):
    from PIL import Image, ImageDraw
    img = Image.open(img_path).convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = img.size
    font = _load_font(24)
    font_sm = _load_font(22)

    bb = _find_fg_bbox(img, 0, w, 0, h)
    c_main = (5, 150, 105, 255)
    c_diam = (37, 99, 235, 255)

    # Total height bar aligned strictly to actual top & bottom silhouette of the fixed-scale orthographic render
    x_h = min(w - 22, bb[2] + 24)
    _draw_dim_segment(
        draw, (x_h, bb[3]), (x_h, bb[1]),
        (bb[2] - 40, bb[3]), (0.5 * (bb[0] + bb[2]), bb[1]),
        f"H {total_h_mm:.1f} mm", font_sm, c_main, text_offset=(-76, -(bb[3] - bb[1]) * 0.5 - 26),
        dashed_guides=[((0.5 * (bb[0] + bb[2]), bb[1]), (x_h, bb[1]))],
    )

    # Bottom clean spec pill (Outer skirt Ø28.0 mm, Rim 14.0 mm, Ball Ø if present)
    spec_text = (
        f"Outer Ø28.0 mm  |  Rim {rim_h_mm:.1f} mm  |  Ball Ø{ball_diam_mm:.0f} mm"
        if ball_diam_mm
        else f"Outer Ø28.0 mm  |  Rim {rim_h_mm:.1f} mm  |  Total H {total_h_mm:.1f} mm"
    )
    _draw_label_box(draw, w * 0.5, h - 42, spec_text, font_sm, c_diam, border_color=c_diam, pad_x=14, pad_y=7)

    # Title badge top-left
    _draw_label_box(draw, 190, 44, title_label, font, (15, 23, 42, 255), border_color=(148, 163, 184, 255))
    Image.alpha_composite(img, overlay).convert("RGB").save(img_path)


def _run_cadgen_batch(jobs: list[dict]):
    """Run cadgen step snapshot jobs with exact orthographic camera & display JSON."""
    for j in jobs:
        out_p = Path(j["out"])
        print(f"Rendering {out_p.name} from {Path(j['target']).name}...", flush=True)
        cmd = [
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
            str(j["target"]),
            str(out_p),
            "--camera",
            json.dumps(j["camera"]) if isinstance(j["camera"], dict) else str(j["camera"]),
            "--width",
            str(j["width"]),
            "--height",
            str(j["height"]),
        ]
        if "display" in j:
            cmd.extend(["--display", json.dumps(j["display"]) if isinstance(j["display"], dict) else str(j["display"])])
        subprocess.run(cmd, check=True)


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


def render_assembly_step(variant="choc"):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / f"assembly-full-{variant}-25mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_iso.png"),
            "camera": CAM_ASM_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / f"assembly-full-{variant}-25mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_top.png"),
            "camera": CAM_ASM_TOP,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / f"assembly-full-{variant}-25mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_bottom.png"),
            "camera": "bottom",
            "width": 1600,
            "height": 1000,
        },
    ]
    _run_cadgen_batch(jobs)
    annotate_top_view(ASSETS_DIR / "render_full_assembly_top.png", 25.0, "Choc V2 x 25mm")


def render_option_gallery():
    """Render matched-scale orthographic gallery images with dimension annotations."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        # ISO pair (identical orthographic scale)
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "assembly-full-choc-19mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_choc_19mm_iso.png"),
            "camera": CAM_ASM_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "assembly-full-mx-25mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_mx_25mm_iso.png"),
            "camera": CAM_ASM_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 1000,
        },
        # Top pair (identical orthographic scale)
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "assembly-full-choc-19mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_choc_19mm_top.png"),
            "camera": CAM_ASM_TOP,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "assembly-full-mx-25mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_mx_25mm_top.png"),
            "camera": CAM_ASM_TOP,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 1000,
        },
        # Front horizontal elevation pair (identical orthographic scale & Z=0 datum!)
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "assembly-full-choc-19mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_choc_19mm_front.png"),
            "camera": CAM_ASM_FRONT,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 560,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "assembly-full-mx-25mm.step"),
            "out": str(ASSETS_DIR / "render_full_assembly_mx_25mm_front.png"),
            "camera": CAM_ASM_FRONT,
            "display": DISPLAY_ORTHO,
            "width": 1600,
            "height": 560,
        },
        # Trackball cups (all 4 share identical orthographic scale!)
        {
            "target": str(WORKSPACE / "cases" / "trackball-cup-19mm.step"),
            "out": str(ASSETS_DIR / "trackball_cup_19mm_render.png"),
            "camera": CAM_CUP_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1200,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "trackball-cup-25mm.step"),
            "out": str(ASSETS_DIR / "trackball_cup_25mm_render.png"),
            "camera": CAM_CUP_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1200,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "trackball-cup-19mm-with-ball.step"),
            "out": str(ASSETS_DIR / "trackball_cup_19mm_with_ball_render.png"),
            "camera": CAM_CUP_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1200,
            "height": 1000,
        },
        {
            "target": str(WORKSPACE / "cases" / "assemblies" / "trackball-cup-25mm-with-ball.step"),
            "out": str(ASSETS_DIR / "trackball_cup_25mm_with_ball_render.png"),
            "camera": CAM_CUP_ISO,
            "display": DISPLAY_ORTHO,
            "width": 1200,
            "height": 1000,
        },
    ]
    _run_cadgen_batch(jobs)

    # Overlay exact mm dimension lines & callouts
    annotate_top_view(ASSETS_DIR / "render_full_assembly_choc_19mm_top.png", 19.0, "Choc V2 x 19mm", tb_dx=-3.0)
    annotate_top_view(ASSETS_DIR / "render_full_assembly_mx_25mm_top.png", 25.0, "Cherry MX x 25mm")
    annotate_front_view(ASSETS_DIR / "render_full_assembly_choc_19mm_front.png", 26.6, 31.8, 19.0, "Choc V2 x 19mm")
    annotate_front_view(ASSETS_DIR / "render_full_assembly_mx_25mm_front.png", 33.2, 37.8, 25.0, "Cherry MX x 25mm")
    annotate_cup_view(ASSETS_DIR / "trackball_cup_19mm_render.png", 19.3, 14.0, None, "19mm Cup")
    annotate_cup_view(ASSETS_DIR / "trackball_cup_25mm_render.png", 22.8, 14.0, None, "25mm Cup")
    annotate_cup_view(ASSETS_DIR / "trackball_cup_19mm_with_ball_render.png", 24.8, 14.0, 19.0, "19mm Cup + Ball")
    annotate_cup_view(ASSETS_DIR / "trackball_cup_25mm_with_ball_render.png", 30.8, 14.0, 25.0, "25mm Cup + Ball")
    print("All matched-scale gallery renders & dimension overlays completed!", flush=True)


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
