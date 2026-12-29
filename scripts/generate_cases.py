# -*- coding: utf-8 -*-
"""
Generate curcur40 v3 3D-printed Flat Compact Sealed-Bottom Tray Cases
(cases/left.step, right.step, left-desk.step, right-desk.step).
Strictly adheres to docs/case_spec.md (v3 Flat Compact Architecture):
- Uniform Flat Compact Envelope (Left & Right identical 23.00 mm height, zero built-in tilt,
  zero recessed stand pockets; external stick-on tenting stands supported):
    - Outer Top Rim:    Z = 0.0000 mm (R = 0.95 mm outer top fillet)
    - Outer Bottom:     Z = -23.0000 mm (100% flat, sealed, hole-free bottom; -16.02 mm lower than v2 thumb edge)
    - Interior Floor:   Z = -21.5000 mm (uniform 1.50 mm solid bottom wall >= 0.80 mm JLC3DP limit;
      >= 1.00 mm clearance under trimmed LM19-LSI lens guide pins at Z = -20.50 mm,
      >= 0.85 mm under Sensor PCB J1 SHR-06V plug at Z = -20.65 mm)
- Fastening & Hidden Support Specifications (Switch-Retained Top Plate + 16x Unified M2 x 6.0 mm Screws):
    - 12x Compact Flat-Topped Key-Valley PCB Bosses (L1..L6 on Left, R1..R6 on Right):
        Ø 5.20 mm (R = 2.60 mm) flat boss top at Z = -5.80 mm (Main PCB B.Cu),
        blind pilot bores Ø 2.85 mm (R = 1.425 mm) to Z = -11.80 mm (6.00 mm deep, h/Φ = 2.11 <= 3.0)
    - 4x Trackball Bosses (TB1..TB4, cup rim raised +3.00 mm flush with Top Plate Z = -2.00 mm):
        Ø 6.00 mm (R = 3.00 mm) boss top at Z = -17.60 mm (Sensor PCB B.Cu),
        blind pilot bores Ø 2.85 mm to Z = -21.40 mm (3.80 mm deep, 3.10 mm solid floor below)
    - 2x Hidden Inner-Wall PCB Support Shelves per case (`HostUSB_Shelf`, `SplitTRRS_Shelf`):
        Full-height vertical pilasters from Z = -23.00 mm to Z = -5.80 mm (1.50 mm overlap under Main PCB B.Cu).
- Cutouts & Ports:
    - Host USB-C opening (North wall `Y = -30.8375 mm`, `J1 / rJ1` at `X = ∓26.5750 mm`):
        Minimal aperture `10.20 x 4.40 mm, R = 1.20 mm`, center `Z = -5.8500 mm` (hides 100% of Top Plate)
    - Split TRRS opening (Inner vertical wall `|X| = 17.0500 mm`, `J2 / rJ2` `PJ-399B-6A` at `Y = -89.1500 mm`):
        Circular aperture `Ø 6.80 mm (R = 3.40 mm)`, center `Z = -5.8500 mm` (concentric with barrel, top edge Z = -2.45 mm)
"""
import math
import sys
import time
from pathlib import Path
from cadgen import build123d as bd
from cadgen.geometry import is_sound
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_REVERSED

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE = Path(__file__).resolve().parent.parent
OUT_DIR = WORKSPACE / "cases"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_RUNTIME_SEC = 180.0
T0_RUN = time.monotonic()


def _check_timeout(phase: str):
    el = time.monotonic() - T0_RUN
    if el > MAX_RUNTIME_SEC:
        raise TimeoutError(f"[{phase}] Exceeded hard timeout {MAX_RUNTIME_SEC:.0f}s (elapsed={el:.1f}s)!")


# v3 Uniform Flat Compact Case Constants (Left & Right identical flat height)
THETA_TENT_DEG = 0.0
X_THUMB_OUTER = 17.0500
X_PINKY_OUTER = 135.3500
Z_BOTTOM = -23.0000            # Uniform flat sealed outer bottom (23.00 mm total height, trimmed LM19 pins)
Z_PINKY_BOTTOM = Z_BOTTOM
Z_THUMB_BOTTOM = Z_BOTTOM
FLOOR_THICKNESS = 1.5000       # 1.50 mm solid flat bottom wall -> interior floor at Z = -21.5000 mm
Z_FLOOR = Z_BOTTOM + FLOOR_THICKNESS  # -21.5000 mm

BOSS_OUTER_RADIUS = 3.0000     # Ø 6.00 mm boss pillar for Trackball bosses (TB1..TB4; 1.575 mm radial wall)
PERIM_BOSS_RADIUS = 2.6000     # Ø 5.20 mm compact flat-topped boss for all 12 key-valley PCB holes (1.175 mm radial wall)
PILOT_BORE_RADIUS = 1.4250     # Ø 2.85 mm pilot bore for M2 x L=3.0 x OD=3.2 mm brass heat-set insert


def z_bottom_at_x(x_abs: float) -> float:
    """Uniform flat outer bottom Z height (`-24.5000 mm`) across all X."""
    return Z_BOTTOM


def get_outer_pts(is_right=True):
    """Outer case perimeter in Global STEP coords (0.30 mm plate gap + 1.50 mm wall around v3 Top Plate)."""
    sgn = 1.0 if is_right else -1.0
    return [
        (sgn *  17.0500,  -30.83750, 2.0),
        (sgn * 135.3500,  -30.83750, 2.0),
        (sgn * 135.3500, -100.13125, 2.0),
        (sgn *  98.7500, -100.13125, 1.5),
        (sgn *  98.7500, -126.65000, 2.0),
        (sgn *  17.0500, -126.65000, 2.0),
    ]


def get_inner_pts(is_right=True):
    """Inner cavity perimeter in Global STEP coords (0.30 mm uniform clearance around v3 Top Plate)."""
    sgn = 1.0 if is_right else -1.0
    return [
        (sgn *  18.5500,  -32.33750, 1.0),
        (sgn * 133.8500,  -32.33750, 1.0),
        (sgn * 133.8500,  -98.63125, 1.0),
        (sgn *  97.2500,  -98.63125, 1.0),
        (sgn *  97.2500, -125.15000, 1.0),
        (sgn *  18.5500, -125.15000, 1.0),
    ]


def make_filleted_sketch(pts_and_radii):
    with bd.BuildSketch() as sk:
        pts = [(p[0], p[1]) for p in pts_and_radii]
        bd.Polygon(pts, align=None)
        for x, y, r in pts_and_radii:
            if r > 0.05:
                v_target = sk.vertices().filter_by(
                    lambda v, tx=x, ty=y: abs(v.X - tx) < 0.2 and abs(v.Y - ty) < 0.2
                )
                if len(v_target) > 0:
                    try:
                        bd.fillet(v_target, radius=r)
                    except Exception as e:
                        print(f"Warning: fillet failed at ({x}, {y}) r={r}: {e}")
    return sk.sketch


# Variant-specific Z / boss parameters (both share identical 118.30 x 95.81 x 23.00 mm outer envelope)
VARIANTS = {
    "choc": {
        "pcb_bcu_z": -5.8000,   # Plate top -2.00 -> Choc V2 2.20 mm -> PCB F.Cu -4.20 / B.Cu -5.80
        "port_z": -5.8500,
        "r1_boss_r": 2.6000,    # Standard Ø 5.20 mm
    },
    "mx": {
        "pcb_bcu_z": -8.6000,   # Plate top -2.00 -> Cherry MX 5.00 mm -> PCB F.Cu -7.00 / B.Cu -8.60
        "port_z": -8.6500,
        "r1_boss_r": 2.2500,    # Ø 4.50 mm (0.825 mm wall >= 0.80 mm) clears MX rY1 >= 0.35 mm
    },
}


# Trackball ball-size options for Right case (25 mm standard at X=58.00 mm; 19 mm shifted -3.00 mm west to X=55.00 mm)
BALL_CASE_CONFIGS = {
    25: {"tb_dx": 0.0000, "suffix": "-25mm"},
    19: {"tb_dx": -3.0000, "suffix": "-19mm"},
}


def get_case_hole_specs(is_right=True, variant="choc", tb_dx: float = 0.0):
    """
    Returns list of (tag, cx, cy, z_boss_top, z_bore_bottom, z_insert_top, r_boss) in internal STEP coordinates:
    - 12x Compact Flat-Topped Key-Valley PCB Bosses L1..L6, R1..R6:
        flat boss to z_boss_top = pcb_bcu_z (-5.80 choc / -8.60 mx), blind bores 6.00 mm deep
    - 4x Trackball Bosses TB1..TB4 (shared, cup rim flush with Top Plate Z = -2.00 mm):
        Ø 6.00 mm (R = 3.00 mm) boss to z_boss_top = -17.60 mm (Sensor PCB B.Cu), blind bores to -21.40 mm
        (shifted by tb_dx = -3.00 mm on dedicated 19 mm right case so 19 mm ball & sensor align at X = 55.00 mm)
    """
    cfg = VARIANTS[variant]
    zb = cfg["pcb_bcu_z"]
    zb_bot = zb - 6.0000
    r1_r = cfg["r1_boss_r"]
    if is_right:
        perim_pcb = [
            ("R1",  42.1500,  0.0000, zb, zb_bot, zb, r1_r),
            ("R2", 100.7500,  2.3500, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("R3", 100.7500, 21.4000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("R4",  42.1500, 19.0500, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("R5",  27.0000, 62.2000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("R6",  81.5000, 36.0000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
        ]
        # Trackball center in Right PCB coords: (58.0000 + tb_dx, 52.3875), mounting ears at (+/-12.00, +/-11.30)
        tb_pcb = [
            ("TB1", 46.0000 + tb_dx, 41.0875, -17.60, -21.40, -17.60, BOSS_OUTER_RADIUS),
            ("TB2", 70.0000 + tb_dx, 41.0875, -17.60, -21.40, -17.60, BOSS_OUTER_RADIUS),
            ("TB3", 46.0000 + tb_dx, 63.6875, -17.60, -21.40, -17.60, BOSS_OUTER_RADIUS),
            ("TB4", 70.0000 + tb_dx, 63.6875, -17.60, -21.40, -17.60, BOSS_OUTER_RADIUS),
        ]
        return [
            (tag, x + 14.2875, -(y + 57.1500), z_top, z_bot, z_ins, r_b)
            for tag, x, y, z_top, z_bot, z_ins, r_b in (perim_pcb + tb_pcb)
        ]
    else:
        perim_pcb = [
            ("L1",  -42.1500,  0.0000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("L2", -100.7500,  2.3500, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("L3", -100.7500, 21.4000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("L4",  -42.1500, 19.0500, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("L5",  -27.0000, 62.2000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
            ("L6",  -60.4500, 39.5000, zb, zb_bot, zb, PERIM_BOSS_RADIUS),
        ]
        return [
            (tag, x - 14.2875, -(y + 57.1500), z_top, z_bot, z_ins, r_b)
            for tag, x, y, z_top, z_bot, z_ins, r_b in perim_pcb
        ]


def build_port_support_pilasters(is_right: bool, z_ext_bottom: float, variant: str = "choc") -> list[bd.Solid]:
    """Build 2 hidden inner-wall PCB support shelves (top face = Main PCB B.Cu)."""
    z_shelf_top = VARIANTS[variant]["pcb_bcu_z"]
    h = z_shelf_top - z_ext_bottom
    if is_right:
        specs = [
            (34.0000, 44.0000, -34.3375, -31.5000, [(34.0000, -34.3375), (44.0000, -34.3375)]),
            (17.8000, 20.5500, -70.5000, -63.0000, [(20.5500, -70.5000), (20.5500, -63.0000)]),
        ]
    else:
        specs = [
            (-44.0000, -34.0000, -34.3375, -31.5000, [(-44.0000, -34.3375), (-34.0000, -34.3375)]),
            (-20.5500, -17.8000, -70.5000, -63.0000, [(-20.5500, -70.5000), (-20.5500, -63.0000)]),
        ]
    pilasters = []
    for xmin, xmax, ymin, ymax, target_corners in specs:
        cx = 0.5 * (xmin + xmax)
        cy = 0.5 * (ymin + ymax)
        box = bd.Box(
            xmax - xmin,
            ymax - ymin,
            h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((cx, cy, z_ext_bottom)))
        vedges = box.edges().filter_by(
            lambda e, tcs=target_corners: abs(e.bounding_box().size.Z - h) < 0.05
            and any(
                abs(e.bounding_box().center().X - tx) < 0.05
                and abs(e.bounding_box().center().Y - ty) < 0.05
                for tx, ty in tcs
            )
        )
        if len(vedges) > 0:
            box = bd.fillet(vedges, radius=0.85)
        pilasters.append(box)
    return pilasters


def verify_case_wall_thickness_and_gaps(solid: bd.Solid, is_right: bool):
    """
    Automated JLC3DP (SLA / MJF / SLS) pre-order DFM & B-rep check on the flat v3 case solid:
      1) Watertight manifold single solid (`is_valid`, `is_sound`, `len(solids) == 1`, `volume > 0`)
      2) JLC3DP build envelope (<= 350 x 276 x 360 mm) & min part size (>= 5 x 5 x 5 mm)
      3) Minimum concave hole/bore diameter >= Ø 1.50 mm & h/Φ <= 3.0
      4) Minimum wall thickness >= 0.80 mm & zero micro-gaps outside documented intentional exclusions:
         - Case top rim (Z ~ 0.00 mm): 1.50 mm wall minus R=0.95 mm outer fillet = 0.550..0.743 mm
    """
    side_str = "right" if is_right else "left"

    assert solid.is_valid and is_sound(solid), f"[{side_str}] Solid is not watertight/manifold!"
    assert len(solid.solids()) == 1 and solid.volume > 0, f"[{side_str}] Must be a single positive-volume solid!"

    bb = solid.bounding_box()
    sx, sy, sz = bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z
    dims = sorted([sx, sy, sz])
    assert dims[0] >= 5.0 and dims[0] <= 276.0 and dims[1] <= 350.0 and dims[2] <= 360.0, (
        f"[{side_str}] Bounding box {sx:.2f}x{sy:.2f}x{sz:.2f} mm outside official JLC3DP [5x5x5, 350x276x360] mm limits!"
    )

    faces = solid.faces()
    min_concave_diam = float("inf")
    for f in faces:
        surf = BRepAdaptor_Surface(f.wrapped)
        if surf.GetType() == GeomAbs_Cylinder and f.wrapped.Orientation() == TopAbs_REVERSED:
            diam = round(2.0 * surf.Cylinder().Radius(), 4)
            if diam < min_concave_diam:
                min_concave_diam = diam
            u_span = abs(surf.LastUParameter() - surf.FirstUParameter())
            v_span = abs(surf.LastVParameter() - surf.FirstVParameter())
            if u_span > math.radians(250.0):
                assert v_span / diam <= 3.0 + 1e-3, (
                    f"[{side_str}] Hole Φ={diam:.2f}mm depth={v_span:.2f}mm exceeds JLC3DP h/Φ <= 3.0 limit!"
                )
    assert min_concave_diam >= 1.50, (
        f"[{side_str}] Concave hole/bore diameter {min_concave_diam:.3f} mm < JLC3DP 1.50 mm limit!"
    )

    bbs = [f.bounding_box() for f in faces]
    unexpected = []
    excluded_count = 0

    for i in range(len(faces)):
        b1 = bbs[i]
        for j in range(i + 1, len(faces)):
            b2 = bbs[j]
            dx = max(0.0, b1.min.X - b2.max.X, b2.min.X - b1.max.X)
            dy = max(0.0, b1.min.Y - b2.max.Y, b2.min.Y - b1.max.Y)
            dz = max(0.0, b1.min.Z - b2.max.Z, b2.min.Z - b1.max.Z)
            if math.sqrt(dx * dx + dy * dy + dz * dz) > 0.85:
                continue
            dss = BRepExtrema_DistShapeShape(faces[i].wrapped, faces[j].wrapped)
            if dss.IsDone() and dss.NbSolution() > 0:
                d = dss.Value()
                if 0.001 < d < 0.800:
                    p1 = dss.PointOnShape1(1)
                    p2 = dss.PointOnShape2(1)
                    mx = 0.5 * (p1.X() + p2.X())
                    my = 0.5 * (p1.Y() + p2.Y())
                    mz = 0.5 * (p1.Z() + p2.Z())

                    is_top_rim = abs(mz - 0.00) < 0.15 and 0.540 <= d <= 0.760

                    if is_top_rim:
                        excluded_count += 1
                    else:
                        unexpected.append((d, (mx, my, mz), i, j))

    _check_timeout(f"verify_case:{side_str}")
    print(
        f"[{time.monotonic()-T0_RUN:5.1f}s] [{side_str}] JLC3DP preflight & <0.80mm check: "
        f"bbox={sx:.2f}x{sy:.2f}x{sz:.2f}mm, min_hole_diam={min_concave_diam:.2f}mm (>=1.50mm), "
        f"{len(unexpected)} unexpected violations ({excluded_count} known excluded pairs)",
        flush=True,
    )
    if unexpected:
        for d, (mx, my, mz), i, j in unexpected:
            print(f"  UNEXPECTED: d={d:.4f} mm at ({mx:.2f}, {my:.2f}, {mz:.2f}) [F{i}-F{j}]", flush=True)
    assert len(unexpected) == 0, f"{side_str} case has {len(unexpected)} unexpected <0.80mm wall/gap violations!"


def build_case(is_right=True, variant="choc", ball_mm: int = 25) -> bd.Solid:
    cfg = VARIANTS[variant]
    bcfg = BALL_CASE_CONFIGS[ball_mm] if is_right else {"tb_dx": 0.0000, "suffix": ""}
    tb_dx = bcfg["tb_dx"]
    suffix = bcfg["suffix"]
    side_str = "right" if is_right else "left"
    _check_timeout(f"build_case:{side_str}-{variant}{suffix}:start")
    print(
        f"[{time.monotonic()-T0_RUN:5.1f}s] --- Building {side_str}-{variant}{suffix} v3 flat compact case "
        f"(H={-Z_BOTTOM:.2f} mm, PCB B.Cu={cfg['pcb_bcu_z']:.2f} mm, TB_dx={tb_dx:+.2f} mm) ---",
        flush=True,
    )

    z_top = 0.0000

    # 1. Outer solid from flat bottom Z = -24.50 mm to top rim Z = 0.00 mm
    outer_pts = get_outer_pts(is_right)
    sk_outer = make_filleted_sketch(outer_pts)
    outer_solid = bd.extrude(sk_outer, amount=z_top - Z_BOTTOM).moved(
        bd.Location((0, 0, Z_BOTTOM))
    )

    # Fillet outer top (Z = 0.00) horizontal boundary edges (R = 0.95 mm)
    top_edges = outer_solid.edges().filter_by(
        lambda e: abs(e.bounding_box().min.Z - z_top) < 0.05
        and abs(e.bounding_box().max.Z - z_top) < 0.05
    )
    try:
        outer_solid = bd.fillet(top_edges, radius=0.95)
    except Exception as e:
        print(f"Warning: fillet top: {e}")

    # 2. Cut flat interior cavity from Z_FLOOR (-23.00 mm) upward
    inner_pts = get_inner_pts(is_right)
    sk_inner = make_filleted_sketch(inner_pts)
    cavity_volume = bd.extrude(sk_inner, amount=(z_top + 2.0) - Z_FLOOR).moved(
        bd.Location((0, 0, Z_FLOOR))
    )
    body = outer_solid - cavity_volume

    # 3. Add Compact Flat-Topped Cylindrical Heat-Set Insert Boss Pillars + Hidden Inner-Wall Support Shelves
    hole_specs = get_case_hole_specs(is_right, variant=variant, tb_dx=tb_dx)
    for tag, cx, cy, z_boss_top, _z_bore_bot, _z_ins_top, r_boss in hole_specs:
        boss_cyl = bd.Cylinder(
            radius=r_boss,
            height=z_boss_top - Z_BOTTOM,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((cx, cy, Z_BOTTOM)))
        body = body + (boss_cyl & outer_solid)

    for pilaster in build_port_support_pilasters(is_right, Z_BOTTOM, variant=variant):
        body = body + (pilaster & outer_solid)

    # 4. Cut top-down blind pilot bores (Ø 2.85 mm, R = 1.425 mm) for M2 brass heat-set inserts
    for tag, cx, cy, z_boss_top, z_bore_bottom, _z_ins_top, _r_boss in hole_specs:
        floor_margin = z_bore_bottom - Z_BOTTOM
        assert floor_margin >= 1.40, (
            f"[{side_str}:{tag}] Blind bore bottom {z_bore_bottom:.2f} too close to outer bottom {Z_BOTTOM:.2f}!"
        )
        body = body - bd.Cylinder(
            radius=PILOT_BORE_RADIUS,
            height=(z_boss_top + 1.00) - z_bore_bottom,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((cx, cy, z_bore_bottom)))

    # 5a. North-Wall Host USB-C Minimal Cutout (10.20 x 4.40 mm, R = 1.20 mm)
    port_z = cfg["port_z"]
    north_usb_cx = 26.5750 if is_right else -26.5750
    host_usb_cutter = bd.Box(10.20, 12.00, 4.40).moved(
        bd.Location((north_usb_cx, -30.8375, port_z))
    )
    edges_y = host_usb_cutter.edges().filter_by(
        lambda e: abs(e.bounding_box().size.Y - 12.00) < 0.1
        and abs(e.bounding_box().size.Z - 0.0) < 0.1
    )
    assert len(edges_y) == 4, f"Expected 4 Y-parallel edges on host_usb_cutter at {north_usb_cx}, got {len(edges_y)}"
    host_usb_cutter = bd.fillet(edges_y, radius=1.20)
    body = body - host_usb_cutter

    # 5b. Inner-Vertical-Wall Split TRRS Circular Cutout (Ø 6.80 mm -> R = 3.40 mm, Y = -89.15 mm)
    inner_trrs_cx = X_THUMB_OUTER if is_right else -X_THUMB_OUTER
    trrs_cutter = (
        bd.Cylinder(radius=3.40, height=16.00)
        .rotate(bd.Axis.Y, 90.0)
        .moved(bd.Location((inner_trrs_cx, -89.1500, port_z)))
    )
    body = body - trrs_cutter

    solid = body.solids()[0]
    assert is_sound(solid), f"{side_str}-{variant} case solid is not sound!"
    verify_case_wall_thickness_and_gaps(solid, is_right)

    # 6. Export flat bottom-grounded STEP directly (outer bottom flat on Z = 0.0000 mm; no duplicate -desk.step)
    grounded_solid = solid.moved(bd.Location((0.0, 0.0, -Z_BOTTOM))).solids()[0]
    grounded_solid.label = f"curcur40_case_{side_str}_{variant}{suffix.replace('-', '_')}"
    step_path = OUT_DIR / f"{side_str}-{variant}{suffix}.step"
    bd.export_step(grounded_solid, str(step_path))
    bb = grounded_solid.bounding_box()
    assert abs(bb.min.Z - 0.0) < 1e-4, f"[{step_path.name}] Bottom Z={bb.min.Z:.4f} mm is not flat on Z=0.0000 mm!"
    print(
        f"[{time.monotonic()-T0_RUN:5.1f}s] Exported {step_path.name}: "
        f"bbox X=[{bb.min.X:.2f},{bb.max.X:.2f}] Y=[{bb.min.Y:.2f},{bb.max.Y:.2f}] Z=[{bb.min.Z:.4f},{bb.max.Z:.4f}], "
        f"volume={grounded_solid.volume:.2f} mm^3",
        flush=True,
    )
    return grounded_solid


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate curcur40 v3 flat compact tray cases.")
    parser.add_argument(
        "--variant",
        choices=("choc", "mx", "all"),
        default="all",
        help="Switch variant to build (default: all).",
    )
    parser.add_argument(
        "--ball",
        choices=("25", "19", "all"),
        default="all",
        help="Right-case trackball option: 25 (standard), 19 (TB -3.00mm west), or all (default: all).",
    )
    args = parser.parse_args()
    target_variants = ("choc", "mx") if args.variant == "all" else (args.variant,)
    target_balls = (25, 19) if args.ball == "all" else (int(args.ball),)

    for v in target_variants:
        if 25 in target_balls:
            build_case(is_right=False, variant=v, ball_mm=25)
        for b in target_balls:
            build_case(is_right=True, variant=v, ball_mm=b)
    print(f"[{time.monotonic()-T0_RUN:5.1f}s] All requested v3 flat cases generated successfully!", flush=True)
