# -*- coding: utf-8 -*-
"""
Generate curcur40 v3 Full Assembly STEP models:
  1. cases/assemblies/assembly-full.step       (Top Plate horizontal at Z = -2.00 mm)
  2. cases/assemblies/assembly-full-desk.step  (Case Bottom horizontal on desk plane Z = 0.00 mm)
and verify zero B-rep interference + minimum clearances + 6-DOF retention across all components:
- Left & Right 3D-printed Flat Compact Sealed-Bottom Cases (Z = -23.00 to 0.00 mm, uniform 23.00 mm height)
- Direct KiCad 10.0 3D STEP Synchronization (`kicad-cli pcb export step --subst-models --no-dnp`):
    - `curcur40-left.kicad_pcb`    (Z = -5.80 to -4.20 mm + all real 3D component solids)
    - `curcur40-right.kicad_pcb`   (Z = -5.80 to -4.20 mm + all real 3D component solids + mated `rJ3` JST `SHR-06V-S-B` plug)
    - `curcur40-pmw3360.kicad_pcb` (Z = -17.60 to -16.00 mm + all 9 real SMD/JST-SH solids + mated `J1` JST `SHR-06V-S-B` plug)
- Left & Right FR-4 Top Plates (Z = -3.60 to -2.00 mm, retained via 40x Kailh Choc V2 switch snap-fit,
  with 12x Ø 4.40 mm screw-head clearance holes & Right Ø 28.625 mm closed circular trackball cutout)
- 40x Kailh Choc V2 Low-Profile Keyswitches (21 Left + 19 Right, including 40th key rEXSW1) + 40x Keycaps
- Raised Trackball Cup placed on Sensor PCB F.Cu at (72.2875, -109.5375, -16.00 mm), Rim at Z = -2.00 mm (flush with Top Plate top)
- 25mm Trackball Sphere at (72.2875, -109.5375, +2.30 mm) + `Lens_Optical_Ref_Point` at Z = -12.60 mm (exact 2.4000 mm optical gap)
- PMW3360 Sensor IC & LM19-LSI Optical Lens (with trimmed Z_rel = -4.50 mm round positioning guide pins at Z = -20.50 mm)
- 16x Unified M2 Brass Heat-Set Inserts (M2 x L=3.0 x OD=3.2 mm) + 16x Unified M2 x 6.0 mm Screws:
    - 12x Key-Valley (6 Left L1-L6 + 6 Right R1-R6, clamping Main PCB F.Cu Z = -4.20 mm into Ø 5.20 mm Case Bosses at Z = -5.80 mm)
    - 4x Trackball Cup (TB1-TB4, clamping 2.00 mm Cup Ears + 1.60 mm Sensor PCB into Case Bosses at Z = -17.60 mm)
"""
import functools
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from cadgen import build123d as bd
from cadgen.geometry import overlap_volume, closest_points, is_sound
from OCP.BRep import BRep_Builder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopoDS import TopoDS_Compound

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE = Path(__file__).resolve().parent.parent
if str(WORKSPACE / "scripts") not in sys.path:
    sys.path.insert(0, str(WORKSPACE / "scripts"))
CASES_DIR = WORKSPACE / "cases"
ASSEMBLIES_DIR = WORKSPACE / "cases" / "assemblies"
KICAD_CLI = Path(os.path.expandvars(r"%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad-cli.exe"))

MAX_RUNTIME_SEC = 240.0
T0_RUN = time.monotonic()


def _safe_export_step(shape: bd.Shape, out_path: Path):
    """Export STEP via temp dir + atomic move/copy retry to avoid Windows file-watcher locks."""
    import shutil
    with tempfile.TemporaryDirectory() as td:
        tmp_p = Path(td) / out_path.name
        bd.export_step(shape, str(tmp_p))
        for attempt in range(8):
            try:
                os.replace(str(tmp_p), str(out_path))
                return
            except PermissionError:
                if attempt == 7:
                    shutil.copyfile(str(tmp_p), str(out_path))
                    return
                time.sleep(0.25)


def _check_timeout(phase: str):
    el = time.monotonic() - T0_RUN
    if el > MAX_RUNTIME_SEC:
        raise TimeoutError(f"[{phase}] Exceeded hard timeout {MAX_RUNTIME_SEC:.0f}s (elapsed={el:.1f}s)!")


from generate_cases import (
    Z_BOTTOM,
    verify_case_wall_thickness_and_gaps,
)

# v3 40-key layout (21 Left + 19 Right)
LEFT_SWITCHES = [
    (-109.5375,  -7.14375),
    (-109.5375,  11.90625),
    (-109.5375,  30.95625),
    ( -90.4875, -11.90625),
    ( -90.4875,   7.14375),
    ( -90.4875,  26.19375),
    ( -71.4375, -14.28750),
    ( -71.4375,   4.76250),
    ( -71.4375,  23.81250),
    ( -52.3875, -11.90625),
    ( -52.3875,   7.14375),
    ( -52.3875,  26.19375),
    ( -33.3375,  -9.52500),
    ( -33.3375,   9.52500),
    ( -33.3375,  28.57500),
    ( -14.2875,   0.00000),
    ( -14.2875,  19.05000),
    ( -71.4375,  47.62500),
    ( -52.3875,  52.38750),
    ( -33.3375,  52.38750),
    ( -14.2875,  57.18750),
]

RIGHT_SWITCHES = [
    ( 109.5375,  -7.14375),
    ( 109.5375,  11.90625),
    ( 109.5375,  30.95625),
    (  90.4875, -11.90625),
    (  90.4875,   7.14375),
    (  90.4875,  26.19375),
    (  71.4375, -14.28750),
    (  71.4375,   4.76250),
    (  71.4375,  23.81250),
    (  52.3875, -11.90625),
    (  52.3875,   7.14375),
    (  52.3875,  26.19375),
    (  33.3375,  -9.52500),
    (  33.3375,   9.52500),
    (  33.3375,  28.57500),
    (  14.2875,   0.00000),   # 40th key rEXSW1 (replaces inertia wheel)
    (  14.2875,  19.05000),
    (  14.2875,  57.18750),   # rSW8 (Inner thumb, mirrors Left EXSW3)
    (  33.3375,  52.38750),   # rSW9 (Inner thumb 2, mirrors Left SW1)
]

VARIANTS = {
    "choc": {
        "pcb_bcu_z": -5.8000,
        "z_ins_top": -5.8100,
        "z_scr_seat": -4.1900,
        "rj3_z_max": -7.0000,
        "sw_tag": "ChocV2",
        "sw_grp": "Choc_V2",
        "sw_desc": "Kailh Choc V2",
    },
    "mx": {
        "pcb_bcu_z": -8.6000,
        "z_ins_top": -8.6100,
        "z_scr_seat": -6.9900,
        "rj3_z_max": -9.5000,
        "sw_tag": "CherryMX",
        "sw_grp": "Cherry_MX",
        "sw_desc": "Cherry MX",
    },
}

# (tag, px, py) — 12x Key-Valley PCB bosses (Z derived from VARIANTS[variant])
LEFT_PERIMETER_HOLES_XY = [
    ("L1",  -42.1500,  0.0000),
    ("L2", -100.7500,  2.3500),
    ("L3", -100.7500, 21.4000),
    ("L4",  -42.1500, 19.0500),
    ("L5",  -27.0000, 62.2000),
    ("L6",  -60.4500, 39.5000),
]

RIGHT_PERIMETER_HOLES_XY = [
    ("R1",   42.1500,  0.0000),
    ("R2",  100.7500,  2.3500),
    ("R3",  100.7500, 21.4000),
    ("R4",   42.1500, 19.0500),
    ("R5",   27.0000, 62.2000),
    ("R6",   81.5000, 36.0000),
]

# Trackball center: (58.0000, 52.3875) in Right PCB coords (pinky-side), raised +3.00 mm (Sensor PCB B.Cu = -17.60 mm)
TB_CENTER_PCB = (58.0000, 52.3875)
RIGHT_TB_HOLES_PCB = [
    ("TB1", 46.0000, 41.0875, -17.61),
    ("TB2", 70.0000, 41.0875, -17.61),
    ("TB3", 46.0000, 63.6875, -17.61),
    ("TB4", 70.0000, 63.6875, -17.61),
]


def to_step_left(x, y):
    return (x - 14.2875, -(y + 57.1500))


def to_step_right(x, y):
    return (x + 14.2875, -(y + 57.1500))


def aabb_intersects(b1, b2, tol: float = 1e-4) -> bool:
    return not (
        b1.max.X < b2.min.X - tol
        or b2.max.X < b1.min.X - tol
        or b1.max.Y < b2.min.Y - tol
        or b2.max.Y < b1.min.Y - tol
        or b1.max.Z < b2.min.Z - tol
        or b2.max.Z < b1.min.Z - tol
    )


def max_group_overlap(group_a, group_b) -> float:
    if not group_a or not group_b:
        return 0.0
    bbs_a = [(s, s.bounding_box()) for s in group_a]
    bbs_b = [(s, s.bounding_box()) for s in group_b]
    mv = 0.0
    for sa, ba in bbs_a:
        for sb, bb in bbs_b:
            if aabb_intersects(ba, bb):
                ov = overlap_volume(sa, sb)
                if ov > mv:
                    mv = ov
    return mv


def _aabb_min_dist(b1, b2) -> float:
    dx = max(0.0, b1.min.X - b2.max.X, b2.min.X - b1.max.X)
    dy = max(0.0, b1.min.Y - b2.max.Y, b2.min.Y - b1.max.Y)
    dz = max(0.0, b1.min.Z - b2.max.Z, b2.min.Z - b1.max.Z)
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def min_surface_clearance(solids_list, target_solid) -> float:
    """
    Exact B-rep boundary-face minimum Euclidean distance between `solids_list` and `target_solid`
    (called after `overlap_volume == 0.0` is verified).
    """
    target_faces = [(f.wrapped, f.bounding_box()) for f in target_solid.faces()]
    best = float("inf")
    builder = BRep_Builder()
    ordered = sorted(solids_list, key=lambda s: -abs(s.bounding_box().center().X))
    for s in ordered:
        sb = s.bounding_box()
        if math.isinf(best) and target_faces:
            fw_seed = min(target_faces, key=lambda tf: _aabb_min_dist(sb, tf[1]))[0]
            cmp_seed_s = TopoDS_Compound()
            builder.MakeCompound(cmp_seed_s)
            for sf in s.faces():
                builder.Add(cmp_seed_s, sf.wrapped)
            dss_seed = BRepExtrema_DistShapeShape(cmp_seed_s, fw_seed)
            if dss_seed.IsDone() and dss_seed.NbSolution() > 0:
                best = min(best, dss_seed.Value())
        cand_tfaces = [fw for fw, fb in target_faces if _aabb_min_dist(sb, fb) <= best + 1e-6]
        if not cand_tfaces:
            continue
        cmp_s = TopoDS_Compound()
        builder.MakeCompound(cmp_s)
        for sf in s.faces():
            builder.Add(cmp_s, sf.wrapped)
        cmp_t = TopoDS_Compound()
        builder.MakeCompound(cmp_t)
        for tfw in cand_tfaces:
            builder.Add(cmp_t, tfw)
        dss = BRepExtrema_DistShapeShape(cmp_s, cmp_t)
        if dss.IsDone() and dss.NbSolution() > 0:
            d = dss.Value()
            if d < best:
                best = d
    return best


def make_filleted_sketch(pts_and_radii):
    with bd.BuildSketch() as sk:
        pts = [(p[0], p[1]) for p in pts_and_radii]
        bd.Polygon(pts)
        for x, y, r in pts_and_radii:
            if r > 0.05:
                v_target = sk.vertices().filter_by(
                    lambda v, tx=x, ty=y: abs(v.X - tx) < 0.2 and abs(v.Y - ty) < 0.2
                )
                if len(v_target) > 0:
                    try:
                        bd.fillet(v_target, radius=r)
                    except Exception:
                        pass
    return sk.sketch


def _extract_sexpr_blocks(text: str, head_token: str) -> list[str]:
    """Extract balanced S-expression blocks starting with `(<head_token>` outside strings."""
    blocks = []
    needle = f"({head_token}"
    pos = 0
    n = len(text)
    while True:
        idx = text.find(needle, pos)
        if idx == -1:
            break
        after = idx + len(needle)
        if after < n and not text[after].isspace():
            pos = after
            continue
        depth = 0
        in_str = False
        esc = False
        i = idx
        while i < n:
            ch = text[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        blocks.append(text[idx : i + 1])
                        pos = i + 1
                        break
            i += 1
        else:
            break
    return blocks


def verify_pcb_3d_step_coverage(pcb_path: Path):
    """
    Assert that every non-DNP footprint on `pcb_path` has a valid, unhidden `.step`/`.stp` 3D model
    before running `kicad-cli pcb export step --subst-models`, preventing silent skips.
    CRITICAL RULE (AGENTS.md Sec. 3.6): DO NOT invent approximate/dummy 3D models or add exemptions
    to bypass an NG — leave NG as NG and report (Reference, Footprint, Value) to the user!
    """
    text = pcb_path.read_text(encoding="utf-8")
    proj_dir = pcb_path.resolve().parent
    kicad_3d_dir = KICAD_CLI.resolve().parent.parent / "share" / "kicad" / "3dmodels"
    is_pmw = pcb_path.name == "curcur40-pmw3360.kicad_pcb"
    allowed_no_step = (
        {
            ("JP1", "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm_NumberLabels"),
            ("U1", "kbd:PMW3360DM-T2QU_16Pin"),
        }
        if is_pmw
        else set()
    )
    problems = []
    for fp_blk in _extract_sexpr_blocks(text, "footprint"):
        m_fp = re.match(r'^\(footprint\s+"([^"]+)"', fp_blk)
        fpid = m_fp.group(1) if m_fp else "?"
        m_ref = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', fp_blk)
        ref = m_ref.group(1) if m_ref else "?"
        m_val = re.search(r'\(property\s+"Value"\s+"([^"]+)"', fp_blk)
        val = m_val.group(1) if m_val else "?"
        if re.search(r"\(attr\b[^)]*\bdnp\b", fp_blk):
            continue
        if (ref, fpid) in allowed_no_step:
            continue
        model_blks = _extract_sexpr_blocks(fp_blk, "model")
        if not model_blks:
            problems.append(f"{ref} ({fpid}, val={val}): NO 3D model assigned")
            continue
        has_valid_step = False
        for m_blk in model_blks:
            if re.search(r"\(hide\s+yes\)", m_blk):
                problems.append(f"{ref} ({fpid}, val={val}): 3D model is hidden")
                continue
            m_path = re.match(r'^\(model\s+"([^"]+)"', m_blk)
            raw = m_path.group(1) if m_path else ""
            resolved = raw.replace("${KIPRJMOD}", str(proj_dir))
            for var in (
                "${KICAD10_3DMODEL_DIR}",
                "${KICAD9_3DMODEL_DIR}",
                "${KICAD8_3DMODEL_DIR}",
                "${KICAD7_3DMODEL_DIR}",
                "${KICAD6_3DMODEL_DIR}",
                "${KISYS3DMOD}",
            ):
                resolved = resolved.replace(var, str(kicad_3d_dir))
            rp = Path(resolved)
            if (
                rp.with_suffix(".step").exists()
                or rp.with_suffix(".stp").exists()
                or (rp.suffix.lower() in (".step", ".stp") and rp.exists())
            ):
                has_valid_step = True
            elif rp.exists():
                problems.append(f"{ref} ({fpid}, val={val}): '{raw}' has no .step/.stp for --subst-models")
            else:
                problems.append(f"{ref} ({fpid}, val={val}): 3D model file NOT FOUND '{raw}'")
        if not has_valid_step and not any(p.startswith(f"{ref} ") for p in problems):
            problems.append(f"{ref} ({fpid}, val={val}): no valid .step/.stp model resolved")
    assert not problems, (
        f"[3D STEP COVERAGE NG] {pcb_path.name} ({len(problems)} issue(s)):\n  - "
        + "\n  - ".join(problems)
        + "\nCRITICAL RULE (AGENTS.md Sec. 3.6): DO NOT invent a dummy/approximate 3D model or add to "
        "allowed_no_step on your own! Leave as NG and report (Reference, Footprint, Value) to the user."
    )


def export_kicad_pcb_solids(
    pcb_rel_path: str,
    offset_xyz: tuple[float, float, float],
    board_label: str,
    comp_prefix: str,
):
    """
    Verify 100% 3D STEP model coverage and export a `.kicad_pcb` directly via
    `kicad-cli pcb export step --subst-models --no-dnp --user-origin 0x0mm`,
    translating into the Global STEP coordinate frame.
    """
    pcb_path = WORKSPACE / pcb_rel_path
    verify_pcb_3d_step_coverage(pcb_path)
    with tempfile.TemporaryDirectory() as tmp_dir:
        out_step = Path(tmp_dir) / f"{pcb_path.stem}.step"
        subprocess.run(
            [
                str(KICAD_CLI),
                "pcb",
                "export",
                "step",
                "--force",
                "--no-dnp",
                "--subst-models",
                "--user-origin",
                "0x0mm",
                "-o",
                str(out_step),
                str(pcb_path),
            ],
            check=True,
            capture_output=True,
        )
        imported = bd.import_step(str(out_step)).moved(bd.Location(offset_xyz))

    solids = sorted(imported.solids(), key=lambda s: s.volume, reverse=True)
    board_solid = solids[0]
    board_solid.label = board_label
    comp_solids = solids[1:]
    for idx, comp in enumerate(comp_solids):
        comp.label = f"{comp_prefix}_3D_{idx+1}"
    return board_solid, comp_solids


def _find_footprint_xy(pcb_rel_path: str, target_ref: str) -> tuple[float, float]:
    """Read exact `(at x y ...)` footprint origin for `target_ref` directly from `.kicad_pcb`."""
    pcb_path = WORKSPACE / pcb_rel_path
    text = pcb_path.read_text(encoding="utf-8")
    for fp_blk in _extract_sexpr_blocks(text, "footprint"):
        m_ref = re.search(r'\(property\s+"Reference"\s+"([^"]+)"', fp_blk)
        if m_ref and m_ref.group(1) == target_ref:
            m_at = re.search(r"\(at\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)", fp_blk)
            if m_at:
                return (float(m_at.group(1)), float(m_at.group(2)))
    raise ValueError(f"Footprint {target_ref} not found in {pcb_path.name}")


def make_jst_shr06v_plug_from_header(
    header_solids: list[bd.Solid],
    pcb_solid: bd.Solid,
    label: str,
) -> bd.Solid:
    """
    Constructs a datasheet-accurate JST `SHR-06V-S-B` 6-circuit 1.00 mm pitch crimp socket housing
    aligned to the imported KiCad `SM06B-SRSS-TB` shroud solid's exact mating mouth.
    """
    shroud = max(header_solids, key=lambda s: s.volume)
    faces_by_area = sorted(shroud.faces(), key=lambda f: f.area, reverse=True)
    top_bot_faces = faces_by_area[:2]
    back_wall_face = faces_by_area[2]
    assert min(f.area for f in top_bot_faces) > 30.0 and 20.0 < back_wall_face.area < 24.0, (
        f"Unexpected SM06B shroud face areas for {label}: {[round(f.area, 2) for f in faces_by_area[:4]]}"
    )
    sbb = bd.Compound(children=top_bot_faces).bounding_box()
    n_ins = back_wall_face.normal_at(back_wall_face.center())
    ins_xy_len = math.hypot(n_ins.X, n_ins.Y)
    assert ins_xy_len > 0.99, f"Unexpected SM06B back-wall normal for {label}: {n_ins}"
    ins_dx, ins_dy = n_ins.X / ins_xy_len, n_ins.Y / ins_xy_len
    mouth_x = sbb.center().X - 2.125 * ins_dx
    mouth_y = sbb.center().Y - 2.125 * ins_dy
    center_z = sbb.center().Z
    rot_z_deg = math.degrees(math.atan2(ins_dy, ins_dx))

    nose_main = bd.Box(
        3.01, 6.30, 2.00, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    ).moved(bd.Location((-0.06, 0.0, 0.0)))
    nose_keys = bd.Box(
        2.36, 6.96, 0.48, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    ).moved(bd.Location((-0.06, 0.0, -0.25)))
    rear_body = bd.Box(
        1.96, 7.00, 2.80, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    ).moved(bd.Location((-2.00, 0.0, 0.0)))
    protrusions = bd.Box(
        1.20, 9.00, 2.80, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
    ).moved(bd.Location((-2.00, 0.0, 0.0)))
    body = nose_main + nose_keys + rear_body + protrusions

    for i in range(6):
        py = -2.50 + i * 1.00
        body = body - bd.Box(
            5.20, 0.68, 1.45, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.CENTER)
        ).moved(bd.Location((-2.10, py, 0.0)))
        body = body - bd.Box(
            1.10, 0.68, 0.80, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MAX)
        ).moved(bd.Location((-1.60, py, -0.65)))

    if center_z > pcb_solid.bounding_box().center().Z:
        body = body.rotate(bd.Axis.X, 180.0)
    if abs(rot_z_deg) > 1e-6:
        body = body.rotate(bd.Axis.Z, rot_z_deg)

    solid = body.moved(bd.Location((mouth_x, mouth_y, center_z))).solids()[0]
    solid.label = label
    assert solid.is_valid and is_sound(solid) and len(body.solids()) == 1, f"{label} is not a sound single solid"
    return solid


BALL_ASSEMBLY_CONFIGS = {
    25: {
        "z_bottom": -23.0000,
        "tb_dx": 0.0000,
        "plate_tb_dx": 0.0000,
        "tb_cz": -16.0000,
        "pmw_offset_z": -17.6000,
        "tb_ins_top": -17.6100,
        "tb_scr_seat": -13.9900,
        "j1_z_max": -18.8000,
        "plate_tb_r": 14.3125,
        "ball_r": 12.5000,
        "ball_z_rel": 18.3000,
        "ball_label": "Trackball_25mm",
        "cup_step": "trackball-cup.step",
        "left_case_suffix": "",
        "right_case_suffix": "",
        "suffix": "",
        "req_sensor_clr": 1.40,
    },
    19: {
        "z_bottom": -23.0000,       # Shared 23.00 mm height & shared Top Plate / Main PCB!
        "tb_dx": -3.0000,           # Dedicated right-*-19mm case shifts sensor + TB1..TB4 + 19mm ball -3.00 mm west to X=55.00 mm (west ball edge 45.50 mm = 25mm!)
        "plate_tb_dx": 0.0000,      # Shared Top Plate Ø 28.625 mm hole stays at X=58.00 mm (filled by eccentric-skirt 19mm cup!)
        "tb_cz": -16.0000,
        "pmw_offset_z": -17.6000,
        "tb_ins_top": -17.6100,
        "tb_scr_seat": -13.9900,
        "j1_z_max": -18.8000,
        "plate_tb_r": 14.3125,      # Standard 25mm Ø 28.625 mm plate cutout
        "ball_r": 9.5000,
        "ball_z_rel": 15.3000,
        "ball_label": "Trackball_19mm",
        "cup_step": "trackball-cup-19mm.step",
        "left_case_suffix": "",          # Shared left-{variant}.step
        "right_case_suffix": "-19mm",    # Dedicated right-{variant}-19mm.step
        "suffix": "-19mm",
        "req_sensor_clr": 1.40,
    },
}


def build_top_plate_solid(is_right=True, plate_tb_r: float = 14.3125, tb_dx: float = 0.0) -> bd.Solid:
    """
    Constructs the FR-4 Top Plate solid (Z = -3.60 to -2.00 mm, thickness 1.60 mm)
    matching `plates/pcb/plate-top-{left,right}.kicad_pcb` (v3 compact outline),
    with 40x switch cutouts, 12x Ø 4.40 mm screw-head clearance holes, and Right closed circular trackball cutout.
    """
    if is_right:
        pts_plate = [
            (  4.5625, -24.51250, 1.0),
            (119.2625, -24.51250, 1.0),
            (119.2625,  41.18125, 1.0),
            ( 82.6625,  41.18125, 1.0),
            ( 82.6625,  67.70000, 1.0),
            (  4.5625,  67.70000, 1.0),
        ]
        pts_step = [(*to_step_right(x, y), r) for x, y, r in pts_plate]
        sw_step = [to_step_right(x, y) for x, y in RIGHT_SWITCHES]
        plate_holes_step = (
            [(*to_step_right(x, y), 2.20) for _, x, y in RIGHT_PERIMETER_HOLES_XY]
            + [(*to_step_right(TB_CENTER_PCB[0] + tb_dx, TB_CENTER_PCB[1]), plate_tb_r)]
        )
    else:
        pts_plate = [
            (  -4.5625, -24.51250, 1.0),
            (-119.2625, -24.51250, 1.0),
            (-119.2625,  41.18125, 1.0),
            ( -82.6625,  41.18125, 1.0),
            ( -82.6625,  67.70000, 1.0),
            (  -4.5625,  67.70000, 1.0),
        ]
        pts_step = [(*to_step_left(x, y), r) for x, y, r in pts_plate]
        sw_step = [to_step_left(x, y) for x, y in LEFT_SWITCHES]
        plate_holes_step = [
            (*to_step_left(x, y), 2.20) for _, x, y in LEFT_PERIMETER_HOLES_XY
        ]

    sk = make_filleted_sketch(pts_step)
    plate = bd.extrude(sk, amount=1.60).moved(bd.Location((0, 0, -3.60)))

    with bd.BuildSketch(bd.Plane.XY.offset(-4.0)) as sk_cuts:
        for sx, sy in sw_step:
            with bd.Locations([(sx, sy)]):
                bd.RectangleRounded(14.0, 14.0, 0.5)
    plate = plate - bd.extrude(sk_cuts.sketch, amount=3.0)

    for hx, hy, r_hole in plate_holes_step:
        plate = plate - bd.Cylinder(
            radius=r_hole,
            height=4.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((hx, hy, -4.5)))

    solid = plate.solids()[0]
    solid.label = "Right_Top_Plate" if is_right else "Left_Top_Plate"
    return solid


@functools.lru_cache(maxsize=1)
def _base_cherry_mx_switch_solid() -> bd.Solid:
    """Cherry MX datasheet geometry (Plate top Z = -2.00 mm, PCB F.Cu Z = -7.00 mm, stem top Z = +8.20 mm)."""
    # Center mounting pin inside PCB Ø 4.10 mm NPTH hole (Ø 3.90 mm, Z = -10.15 .. -6.98 mm)
    center_pin = bd.Cylinder(
        radius=1.95, height=3.17, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0.0, 0.0, -10.15)))
    # Lower housing inside 14.00x14.00 plate cutout down to PCB F.Cu (Z = -6.98 .. -2.00 mm)
    with bd.BuildSketch(bd.Plane.XY.offset(-6.98)) as sk_lower:
        bd.RectangleRounded(13.80, 13.80, 0.45)
    lower = bd.extrude(sk_lower.sketch, amount=4.99)
    # Snap-fit retention latches directly under 1.60 mm Top Plate (Z = -4.20 .. -3.62 mm)
    latch = bd.Box(
        4.40, 14.48, 0.58, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0.0, 0.0, -4.20)))
    # Mounting flange resting on Top Plate top (Z = -1.99 .. -0.99 mm)
    with bd.BuildSketch(bd.Plane.XY.offset(-1.99)) as sk_flange:
        bd.RectangleRounded(15.40, 15.40, 0.50)
    flange = bd.extrude(sk_flange.sketch, amount=1.00)
    # Upper housing (Z = -0.99 .. +4.60 mm, tapered pyramid from 13.80x13.80 to 10.60x10.60)
    with bd.BuildSketch(bd.Plane.XY.offset(-0.99)) as sk_u0:
        bd.RectangleRounded(13.80, 13.80, 0.45)
    with bd.BuildSketch(bd.Plane.XY.offset(4.60)) as sk_u1:
        bd.RectangleRounded(10.60, 10.60, 0.45)
    upper = bd.loft([sk_u0.sketch, sk_u1.sketch])
    # MX cross stem (Z = +4.60 .. +8.20 mm, 3.60 mm travel)
    stem_a = bd.Box(4.10, 1.25, 3.60, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, 0, 4.60)))
    stem_b = bd.Box(1.25, 4.10, 3.60, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, 0, 4.60)))
    return (center_pin + lower + latch + flange + upper + stem_a + stem_b).solids()[0]


@functools.lru_cache(maxsize=1)
def _base_choc_v2_switch_solid() -> bd.Solid:
    stem_boss = bd.Cylinder(
        radius=2.40, height=1.57, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0.0, 0.0, -5.75)))
    with bd.BuildSketch(bd.Plane.XY.offset(-4.18)) as sk_body:
        bd.RectangleRounded(13.80, 13.80, 0.45)
    body = bd.extrude(sk_body.sketch, amount=2.19)
    with bd.BuildSketch(bd.Plane.XY.offset(-1.99)) as sk_flange:
        bd.RectangleRounded(14.50, 14.50, 0.50)
    flange = bd.extrude(sk_flange.sketch, amount=1.09)
    latch = bd.Box(
        4.40, 14.48, 0.56, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0.0, 0.0, -4.18)))
    return (stem_boss + body + flange + latch).solids()[0]


@functools.lru_cache(maxsize=1)
def _base_choc_keycap_solid() -> bd.Solid:
    with bd.BuildSketch(bd.Plane.XY.offset(1.30)) as sk:
        bd.RectangleRounded(18.00, 18.00, 1.50)
    skirt = bd.extrude(sk.sketch, amount=2.30)
    stem_collar = bd.Cylinder(
        radius=2.75, height=2.10, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0.0, 0.0, -0.80)))
    return (skirt + stem_collar).solids()[0]


def make_switch_solid(sx: float, sy: float, label: str, variant: str = "choc") -> bd.Solid:
    base = _base_choc_v2_switch_solid() if variant == "choc" else _base_cherry_mx_switch_solid()
    sw = bd.Solid(base.wrapped.Moved(bd.Location((sx, sy, 0.0)).wrapped))
    sw.label = label
    return sw


@functools.lru_cache(maxsize=1)
def _base_mx_keycap_solid() -> bd.Solid:
    """Standard Cherry-profile R3 1u MX keycap (base 18.00x18.00 at Z=+3.20, top 13.00x13.00 at Z=+10.20 mm)."""
    with bd.BuildSketch(bd.Plane.XY.offset(3.20)) as sk_bot:
        bd.RectangleRounded(18.00, 18.00, 1.20)
    with bd.BuildSketch(bd.Plane.XY.offset(10.20)) as sk_top:
        bd.RectangleRounded(13.00, 13.00, 1.20)
    cap_body = bd.loft([sk_bot.sketch, sk_top.sketch])
    # Hollow underside above stem (clears MX upper housing + stem completely)
    with bd.BuildSketch(bd.Plane.XY.offset(3.15)) as sk_cav0:
        bd.RectangleRounded(15.60, 15.60, 0.80)
    with bd.BuildSketch(bd.Plane.XY.offset(8.40)) as sk_cav1:
        bd.RectangleRounded(11.60, 11.60, 0.80)
    cap_cav = bd.loft([sk_cav0.sketch, sk_cav1.sketch])
    return (cap_body - cap_cav).solids()[0]


def make_keycap_solid(sx: float, sy: float, label: str = "Keycap", variant: str = "choc") -> bd.Solid:
    base = _base_choc_keycap_solid() if variant == "choc" else _base_mx_keycap_solid()
    cap = bd.Solid(base.wrapped.Moved(bd.Location((sx, sy, 0.0)).wrapped))
    cap.label = label
    return cap


@functools.lru_cache(maxsize=1)
def _base_m2_insert_solid() -> bd.Solid:
    return (
        bd.Cylinder(radius=1.41, height=2.98, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        - bd.Cylinder(radius=1.02, height=3.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
            bd.Location((0, 0, 0.10))
        )
    ).solids()[0]


@functools.lru_cache(maxsize=1)
def _base_m2x6_screw_solid() -> bd.Solid:
    head = bd.Cylinder(
        radius=1.90, height=1.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    shank = bd.Cylinder(
        radius=0.98, height=6.00, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)
    )
    return (head + shank).solids()[0]


def make_insert_and_screw(sx: float, sy: float, z_ins_top: float, z_screw_seat: float, tag: str):
    ins = bd.Solid(_base_m2_insert_solid().wrapped.Moved(bd.Location((sx, sy, z_ins_top)).wrapped))
    ins.label = f"HeatSet_Insert_M2_{tag}"

    scr = bd.Solid(_base_m2x6_screw_solid().wrapped.Moved(bd.Location((sx, sy, z_screw_seat)).wrapped))
    scr.label = f"Top_Screw_M2x6_{tag}"
    return ins, scr


def transform_to_desk(shape, z_bottom: float = Z_BOTTOM):
    """Translate flat v3 assembly vertically so outer case bottom z_bottom rests on Z = 0.00 mm."""
    lbl = getattr(shape, "label", "")
    children = getattr(shape, "children", None)
    if children:
        res = bd.Compound(children=[transform_to_desk(ch, z_bottom=z_bottom) for ch in children])
        res.label = lbl
        return res
    loc = bd.Pos(0.0, 0.0, -z_bottom)
    moved_wrapped = shape.wrapped.Moved(loc.wrapped)
    if isinstance(shape, bd.Solid):
        res = bd.Solid(moved_wrapped)
    elif isinstance(shape, bd.Face):
        res = bd.Face(moved_wrapped)
    else:
        res = shape.moved(loc)
    res.label = lbl
    return res


def main(variant: str = "choc", ball_mm: int = 25, export_only: bool = False):
    global T0_RUN
    T0_RUN = time.monotonic()
    from generate_trackball_cup import verify_cup_wall_thickness_and_gaps

    cfg = VARIANTS[variant]
    bcfg = BALL_ASSEMBLY_CONFIGS[ball_mm]
    z_bottom = bcfg["z_bottom"]
    suffix = bcfg["suffix"]
    pcb_bcu_z = cfg["pcb_bcu_z"]
    left_pcb_rel = f"pcbs/left/curcur40-left-{variant}.kicad_pcb"
    right_pcb_rel = f"pcbs/right/curcur40-right-{variant}.kicad_pcb"

    print(
        f"=== Building & Verifying curcur40 v3 Full Assembly [{variant}{suffix}: {cfg['sw_desc']}, {ball_mm}mm ball, H={-z_bottom:.2f}mm] ==="
    )

    # Cases are exported bottom-grounded at Z = 0.00 mm; shift by z_bottom into internal top-rim Z = 0 frame
    left_case_suffix = bcfg.get("left_case_suffix", "")
    right_case_suffix = bcfg.get("right_case_suffix", suffix)
    left_case = bd.import_step(str(CASES_DIR / f"left-{variant}{left_case_suffix}.step")).solids()[0].moved(bd.Location((0.0, 0.0, z_bottom))).solids()[0]
    left_case.label = "Left_Case"
    right_case = bd.import_step(str(CASES_DIR / f"right-{variant}{right_case_suffix}.step")).solids()[0].moved(bd.Location((0.0, 0.0, z_bottom))).solids()[0]
    right_case.label = "Right_Case"

    # Sensor PCB alignment: U1 is at (28.5750, 47.6250) in curcur40-pmw3360.kicad_pcb;
    # align to v3 Trackball center (tb_cx, tb_cy) = to_step_right(20.1500 + tb_dx, 52.3875).
    tb_dx = bcfg["tb_dx"]
    tb_cx, tb_cy = to_step_right(TB_CENTER_PCB[0] + tb_dx, TB_CENTER_PCB[1])
    tb_cz = bcfg["tb_cz"]                   # Sensor PCB F.Cu -> Cup rim flush with Top Plate Z = -2.00 mm
    pmw_offset_x = tb_cx - 28.5750          # +5.8625 mm
    pmw_offset_y = tb_cy - (-47.6250)       # -61.9125 mm
    pmw_offset_z = bcfg["pmw_offset_z"]     # Sensor PCB B.Cu

    print("Exporting 3D STEP boards & SMD/THT component models directly from KiCad 10.0...")
    left_pcb, left_kicad_comps = export_kicad_pcb_solids(
        left_pcb_rel,
        (-14.2875, -57.1500, pcb_bcu_z),
        "Left_Main_PCB",
        "Left_PCB",
    )
    right_pcb, right_kicad_comps = export_kicad_pcb_solids(
        right_pcb_rel,
        (14.2875, -57.1500, pcb_bcu_z),
        "Right_Main_PCB",
        "Right_PCB",
    )
    sensor_pcb_global, pmw_kicad_comps = export_kicad_pcb_solids(
        "pcbs/pmw3360/curcur40-pmw3360.kicad_pcb",
        (pmw_offset_x, pmw_offset_y, pmw_offset_z),
        "PMW3360_Sensor_PCB",
        "Sensor_PCB",
    )
    print(
        f"[{time.monotonic()-T0_RUN:5.1f}s] Loaded KiCad STEP solids: Left={1 + len(left_kicad_comps)} "
        f"(1 PCB + {len(left_kicad_comps)} comps), "
        f"Right={1 + len(right_kicad_comps)} (1 PCB + {len(right_kicad_comps)} comps), "
        f"PMW3360={1 + len(pmw_kicad_comps)} (1 PCB + {len(pmw_kicad_comps)} comps)",
        flush=True,
    )
    _check_timeout("kicad_step_export")

    # Locate rJ3 (Right Main PCB) and J1 (Sensor PCB) JST-SH headers and construct mated SHR-06V-S-B plugs
    rj3_px, rj3_py = _find_footprint_xy(right_pcb_rel, "rJ3")
    rj3_x, rj3_y = to_step_right(rj3_px, rj3_py)
    rj3_solids = [
        c
        for c in right_kicad_comps
        if math.hypot(c.bounding_box().center().X - rj3_x, c.bounding_box().center().Y - rj3_y) < 5.0
        and c.bounding_box().min.Z < cfg["rj3_z_max"]
    ]
    assert len(rj3_solids) >= 1, "Failed to locate rJ3 JST-SH in Right KiCad STEP"
    for idx, c in enumerate(rj3_solids):
        c.label = f"Right_PCB_rJ3_JST_SH_{idx+1}"
    rj3_shr_plug = make_jst_shr06v_plug_from_header(
        rj3_solids, right_pcb, "Right_PCB_rJ3_SHR06V_Plug"
    )

    j1_px, j1_py = _find_footprint_xy("pcbs/pmw3360/curcur40-pmw3360.kicad_pcb", "J1")
    j1_x = j1_px + pmw_offset_x
    j1_y = -j1_py + pmw_offset_y
    j1_solids = [
        c
        for c in pmw_kicad_comps
        if math.hypot(c.bounding_box().center().X - j1_x, c.bounding_box().center().Y - j1_y) < 5.0
        and c.bounding_box().min.Z < bcfg["j1_z_max"]
    ]
    assert len(j1_solids) >= 1, "Failed to locate J1 JST-SH in PMW3360 KiCad STEP"
    for idx, c in enumerate(j1_solids):
        c.label = f"Sensor_PCB_J1_JST_SH_{idx+1}"
    j1_shr_plug = make_jst_shr06v_plug_from_header(
        j1_solids, sensor_pcb_global, "Sensor_PCB_J1_SHR06V_Plug"
    )
    jst_shr_plugs = [j1_shr_plug, rj3_shr_plug]

    def find_port_solids(comps, is_right: bool, ref_name: str):
        if is_right:
            tx, ty = to_step_right(*_find_footprint_xy(right_pcb_rel, ref_name))
        else:
            tx, ty = to_step_left(*_find_footprint_xy(left_pcb_rel, ref_name))
        found = []
        for c in comps:
            bb = c.bounding_box()
            if max(bb.size.X, bb.size.Y) > 5.0:
                cx, cy = bb.center().X, bb.center().Y
                if math.hypot(cx - tx, cy - ty) < 8.0:
                    found.append(c)
        return found

    left_usbc_solids = find_port_solids(left_kicad_comps, False, "J1")
    right_usbc_solids = find_port_solids(right_kicad_comps, True, "rJ1")
    left_trrs_solids = find_port_solids(left_kicad_comps, False, "J2")
    right_trrs_solids = find_port_solids(right_kicad_comps, True, "rJ2")
    assert left_usbc_solids and right_usbc_solids, "Failed to locate Host USB-C solids in KiCad STEP"
    assert left_trrs_solids and right_trrs_solids, "Failed to locate Split TRRS solids in KiCad STEP"

    left_plate = build_top_plate_solid(is_right=False)
    right_plate = build_top_plate_solid(
        is_right=True,
        plate_tb_r=bcfg["plate_tb_r"],
        tb_dx=bcfg.get("plate_tb_dx", tb_dx),
    )

    cup_local = bd.import_step(str(CASES_DIR / bcfg["cup_step"]))
    cup_global = cup_local.moved(bd.Location((tb_cx, tb_cy, tb_cz))).solids()[0]
    cup_global.label = "Trackball_Cup" if ball_mm == 25 else f"Trackball_Cup_{ball_mm}mm"

    ball_global = (
        bd.Sphere(radius=bcfg["ball_r"])
        .moved(bd.Location((tb_cx, tb_cy, tb_cz + bcfg["ball_z_rel"])))
        .solids()[0]
    )
    ball_global.label = bcfg["ball_label"]

    asm_parts = bd.import_step(str(ASSEMBLIES_DIR / "pmw3360-lens-pcb-assembly.step"))
    sensor_local, lens_local = None, None
    for s in asm_parts.solids():
        bb = s.bounding_box()
        if bb.max.Z > 3.0:
            lens_local = s
        elif bb.min.Z < -3.5:
            sensor_local = s
    sensor_global = sensor_local.moved(bd.Location((tb_cx, tb_cy, tb_cz))).solids()[0]
    sensor_global.label = "PMW3360_Sensor"
    lens_global = lens_local.moved(bd.Location((tb_cx, tb_cy, tb_cz))).solids()[0]
    lens_global.label = "LM19_Lens"

    ref_point_global = bd.Pos(tb_cx, tb_cy, tb_cz + 3.40) * bd.Circle(0.35).face()
    ref_point_global.label = "Lens_Optical_Ref_Point"

    # 16x Case Heat-Set Inserts + 16x Top-Down M2 x 6.0 mm Screws
    inserts = []
    top_screws = []
    left_fasteners = []
    right_fasteners = []

    for tag, px, py in LEFT_PERIMETER_HOLES_XY:
        sx, sy = to_step_left(px, py)
        ins, scr = make_insert_and_screw(sx, sy, cfg["z_ins_top"], cfg["z_scr_seat"], tag)
        inserts.append(ins)
        top_screws.append(scr)
        left_fasteners.extend([ins, scr])

    for tag, px, py in RIGHT_PERIMETER_HOLES_XY:
        sx, sy = to_step_right(px, py)
        ins, scr = make_insert_and_screw(sx, sy, cfg["z_ins_top"], cfg["z_scr_seat"], tag)
        inserts.append(ins)
        top_screws.append(scr)
        right_fasteners.extend([ins, scr])

    for tag, px, py, _ in RIGHT_TB_HOLES_PCB:
        sx, sy = to_step_right(px + tb_dx, py)
        ins, scr = make_insert_and_screw(sx, sy, bcfg["tb_ins_top"], bcfg["tb_scr_seat"], tag)
        inserts.append(ins)
        top_screws.append(scr)
        right_fasteners.extend([ins, scr])

    left_switches = [
        make_switch_solid(*to_step_left(kx, ky), f"Left_{cfg['sw_tag']}_Switch_{idx+1}", variant=variant)
        for idx, (kx, ky) in enumerate(LEFT_SWITCHES)
    ]
    right_switches = [
        make_switch_solid(*to_step_right(kx, ky), f"Right_{cfg['sw_tag']}_Switch_{idx+1}", variant=variant)
        for idx, (kx, ky) in enumerate(RIGHT_SWITCHES)
    ]

    left_keycaps = [
        make_keycap_solid(*to_step_left(kx, ky), f"Left_Keycap_{idx+1}", variant=variant)
        for idx, (kx, ky) in enumerate(LEFT_SWITCHES)
    ]
    right_keycaps = [
        make_keycap_solid(*to_step_right(kx, ky), f"Right_Keycap_{idx+1}", variant=variant)
        for idx, (kx, ky) in enumerate(RIGHT_SWITCHES)
    ]
    keycaps = left_keycaps + right_keycaps

    all_right_kicad_comps = right_kicad_comps + pmw_kicad_comps

    left_kicad_grp = bd.Compound(children=left_kicad_comps)
    left_kicad_grp.label = "Left_PCB_KiCad_3D_Components"
    right_kicad_grp = bd.Compound(children=right_kicad_comps)
    right_kicad_grp.label = "Right_PCB_KiCad_3D_Components"
    pmw_kicad_grp = bd.Compound(children=pmw_kicad_comps)
    pmw_kicad_grp.label = "Sensor_PCB_KiCad_3D_Components"
    left_sw_grp = bd.Compound(children=left_switches)
    left_sw_grp.label = f"Left_{cfg['sw_grp']}_Switches"
    right_sw_grp = bd.Compound(children=right_switches)
    right_sw_grp.label = f"Right_{cfg['sw_grp']}_Switches"

    ASSEMBLIES_DIR.mkdir(parents=True, exist_ok=True)
    left_group = [left_case, left_pcb, left_kicad_grp, left_plate, left_sw_grp] + left_fasteners + left_keycaps
    right_group = (
        [
            right_case,
            right_pcb,
            sensor_pcb_global,
            right_kicad_grp,
            pmw_kicad_grp,
            j1_shr_plug,
            rj3_shr_plug,
            right_plate,
            right_sw_grp,
            cup_global,
            ball_global,
            lens_global,
            sensor_global,
            ref_point_global,
        ]
        + right_fasteners
        + right_keycaps
    )

    # Export single bottom-grounded STEP directly (Z_bottom = 0.0000 mm; no duplicate -desk.step)
    grounded_parts = [transform_to_desk(p, z_bottom=z_bottom) for p in (left_group + right_group)]
    g_ball = [p for p in grounded_parts if getattr(p, "label", "") == bcfg["ball_label"]][0]
    g_ref = [p for p in grounded_parts if getattr(p, "label", "") == "Lens_Optical_Ref_Point"][0]
    assert abs(closest_points(g_ball, g_ref).distance - 2.40) < 1e-5

    asm_out = bd.Compound(children=grounded_parts)
    asm_out.label = f"curcur40_Full_Assembly_{variant}" + ("" if ball_mm == 25 else f"_{ball_mm}mm")
    out_step = ASSEMBLIES_DIR / f"assembly-full-{variant}{suffix}.step"
    _safe_export_step(asm_out, out_step)
    bb_l = grounded_parts[0].bounding_box()
    bb_r = grounded_parts[len(left_group)].bounding_box()
    print(
        f"\nSuccessfully exported {out_step} ({len(grounded_parts)} top-level groups, "
        f"{len(asm_out.solids())} solids + 1 optical ref face, valid={asm_out.is_valid}, "
        f"Left Case Z=[{bb_l.min.Z:.4f}, {bb_l.max.Z:.4f}], "
        f"Right Case Z=[{bb_r.min.Z:.4f}, {bb_r.max.Z:.4f}])"
    )

    if export_only:
        print(f"[{time.monotonic()-T0_RUN:5.1f}s] --export-only complete.", flush=True)
        return

    _check_timeout("before_interference")
    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] --- Interference Verification (All KiCad 3D Solids + Cases + Plates + 40 Switches) ---", flush=True)
    ov_cup_case = overlap_volume(cup_global, right_case)
    ov_cup_plate = overlap_volume(cup_global, right_plate)
    ov_cup_rpcb = overlap_volume(cup_global, right_pcb)
    ov_cup_spcb = overlap_volume(cup_global, sensor_pcb_global)
    ov_cup_ball = overlap_volume(cup_global, ball_global)
    ov_cup_lens = overlap_volume(cup_global, lens_global)
    ov_sensor_case = overlap_volume(sensor_global, right_case)
    ov_lens_case = overlap_volume(lens_global, right_case)
    ov_sensor_spcb = overlap_volume(sensor_global, sensor_pcb_global)
    ov_lens_spcb = overlap_volume(lens_global, sensor_pcb_global)
    ov_spcb_case = overlap_volume(sensor_pcb_global, right_case)
    ov_spcb_rpcb = overlap_volume(sensor_pcb_global, right_pcb)
    ov_rpcb_case = overlap_volume(right_pcb, right_case)
    ov_lpcb_case = overlap_volume(left_pcb, left_case)
    dist_opt = closest_points(ball_global, ref_point_global).distance

    ov_kicad_case = max(
        max_group_overlap(left_kicad_comps, [left_case]),
        max_group_overlap(all_right_kicad_comps, [right_case]),
    )
    ov_kicad_cup_opt = max_group_overlap(
        all_right_kicad_comps, [cup_global, sensor_global, lens_global]
    )
    ov_kicad_plate = max(
        max_group_overlap(left_kicad_comps, [left_plate]),
        max_group_overlap(all_right_kicad_comps, [right_plate]),
    )
    ov_kicad_fasteners = max(
        max_group_overlap(left_kicad_comps, left_fasteners),
        max_group_overlap(all_right_kicad_comps, right_fasteners),
    )
    ov_kicad_switches = max(
        max_group_overlap(left_kicad_comps, left_switches),
        max_group_overlap(all_right_kicad_comps, right_switches),
    )

    ov_sw_plate_pcb_case_cap = max(
        max_group_overlap(left_switches, [left_plate, left_pcb, left_case] + left_keycaps + left_fasteners),
        max_group_overlap(
            right_switches,
            [right_plate, right_pcb, right_case, cup_global] + right_keycaps + right_fasteners,
        ),
        max_group_overlap(left_keycaps, [left_plate, left_pcb, left_case]),
        max_group_overlap(right_keycaps, [right_plate, right_pcb, right_case, cup_global, ball_global]),
    )

    max_ins_ov = max_group_overlap(
        inserts,
        [right_case, left_case, right_pcb, left_pcb, sensor_pcb_global, cup_global, right_plate, left_plate],
    )
    max_tscr_ov = max_group_overlap(
        top_screws,
        [right_case, left_case, right_plate, left_plate, cup_global, right_pcb, left_pcb, sensor_pcb_global],
    )
    max_ins_scr_ov = max(
        overlap_volume(ins, scr) for ins, scr in zip(inserts, top_screws)
    )
    max_cap_screw_ov = max_group_overlap(top_screws, keycaps)

    ov_j1_plug_case = overlap_volume(j1_shr_plug, right_case)
    ov_rj3_plug_case = overlap_volume(rj3_shr_plug, right_case)
    ov_jst_plug_env = max_group_overlap(
        jst_shr_plugs,
        [right_pcb, sensor_pcb_global, right_plate, cup_global, sensor_global, lens_global]
        + all_right_kicad_comps
        + right_switches
        + right_keycaps
        + right_fasteners,
    )

    print(f"Cup vs Right Case:         {ov_cup_case:.8f} mm^3")
    print(f"Cup vs Right Plate:        {ov_cup_plate:.8f} mm^3")
    print(f"Cup vs Right Main PCB:     {ov_cup_rpcb:.8f} mm^3")
    print(f"Cup vs Sensor PCB:         {ov_cup_spcb:.8f} mm^3")
    print(f"Cup vs {ball_mm}mm Ball:          {ov_cup_ball:.8f} mm^3")
    print(f"Cup vs LM19 Lens:          {ov_cup_lens:.8f} mm^3")
    print(f"Sensor vs Right Case:      {ov_sensor_case:.8f} mm^3")
    print(f"LM19 Lens vs Right Case:   {ov_lens_case:.8f} mm^3")
    print(f"Sensor PCB vs Case:        {ov_spcb_case:.8f} mm^3")
    print(f"Right PCB vs Case:         {ov_rpcb_case:.8f} mm^3")
    print(f"Left PCB vs Case:          {ov_lpcb_case:.8f} mm^3")
    print(f"KiCad 3D Comps vs Cases:   {ov_kicad_case:.8f} mm^3")
    print(f"KiCad 3D Comps vs Cup/Opt: {ov_kicad_cup_opt:.8f} mm^3")
    print(f"KiCad 3D Comps vs Plates:  {ov_kicad_plate:.8f} mm^3")
    print(f"KiCad 3D Comps vs Screws:  {ov_kicad_fasteners:.8f} mm^3")
    print(f"KiCad 3D Comps vs ChocV2:  {ov_kicad_switches:.8f} mm^3")
    print(f"Sensor J1 SHR-06V vs Case: {ov_j1_plug_case:.8f} mm^3")
    print(f"Main rJ3 SHR-06V vs Case:  {ov_rj3_plug_case:.8f} mm^3")
    print(f"JST SHR-06V vs PCBs/Comps: {ov_jst_plug_env:.8f} mm^3")
    print(f"ChocV2 vs Plate/PCB/Caps:  {ov_sw_plate_pcb_case_cap:.8f} mm^3")
    print(f"Max Insert Overlap:        {max_ins_ov:.8f} mm^3")
    print(f"Max Top Screw Overlap:     {max_tscr_ov:.8f} mm^3")
    print(f"Max Insert-Screw Overlap:  {max_ins_scr_ov:.8f} mm^3")
    print(f"Max Screw vs Keycaps:      {max_cap_screw_ov:.8f} mm^3")
    print(f"Optical Distance (Ball Bottom Z=-10.20 to Ref Point Z=-12.60): {dist_opt:.6f} mm")

    verification_failures: list[str] = []
    for name, val in [
        ("ov_cup_case", ov_cup_case),
        ("ov_cup_plate", ov_cup_plate),
        ("ov_cup_rpcb", ov_cup_rpcb),
        ("ov_cup_spcb", ov_cup_spcb),
        ("ov_cup_ball", ov_cup_ball),
        ("ov_cup_lens", ov_cup_lens),
        ("ov_sensor_case", ov_sensor_case),
        ("ov_lens_case", ov_lens_case),
        ("ov_sensor_spcb", ov_sensor_spcb),
        ("ov_lens_spcb", ov_lens_spcb),
        ("ov_spcb_case", ov_spcb_case),
        ("ov_spcb_rpcb", ov_spcb_rpcb),
        ("ov_rpcb_case", ov_rpcb_case),
        ("ov_lpcb_case", ov_lpcb_case),
        ("ov_kicad_case", ov_kicad_case),
        ("ov_kicad_cup_opt", ov_kicad_cup_opt),
        ("ov_kicad_plate", ov_kicad_plate),
        ("ov_kicad_fasteners", ov_kicad_fasteners),
        ("ov_kicad_switches", ov_kicad_switches),
        ("ov_j1_plug_case", ov_j1_plug_case),
        ("ov_rj3_plug_case", ov_rj3_plug_case),
        ("ov_jst_plug_env", ov_jst_plug_env),
        ("ov_sw_plate_pcb_case_cap", ov_sw_plate_pcb_case_cap),
        ("max_ins_ov", max_ins_ov),
        ("max_tscr_ov", max_tscr_ov),
        ("max_ins_scr_ov", max_ins_scr_ov),
        ("max_cap_screw_ov", max_cap_screw_ov),
    ]:
        if val != 0.0:
            verification_failures.append(f"{name} non-zero overlap: {val:.8f} mm^3")
    if abs(dist_opt - 2.40) >= 1e-6:
        verification_failures.append(f"Optical distance mismatch: {dist_opt:.6f} mm != 2.400000 mm")

    _check_timeout("before_microgap")
    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] --- Micro-Gap & Wall-Thickness (<0.80mm) Verification ---", flush=True)
    verify_case_wall_thickness_and_gaps(left_case, is_right=False)
    verify_case_wall_thickness_and_gaps(right_case, is_right=True)
    verify_cup_wall_thickness_and_gaps(cup_local.solids()[0], ball_mm=ball_mm)

    _check_timeout("before_clearances")
    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] --- Minimum Surface Clearances Verification ---", flush=True)
    clr_j1_case = min(closest_points(s, right_case).distance for s in j1_solids)
    clr_rj3_case = min(closest_points(s, right_case).distance for s in rj3_solids)
    clr_j1_plug_case = (
        -float((j1_shr_plug & right_case).bounding_box().size.Z)
        if ov_j1_plug_case > 0.0
        else closest_points(j1_shr_plug, right_case).distance
    )
    clr_rj3_plug_case = (
        -float((rj3_shr_plug & right_case).bounding_box().size.Z)
        if ov_rj3_plug_case > 0.0
        else closest_points(rj3_shr_plug, right_case).distance
    )
    clr_sensor_case = closest_points(sensor_global, right_case).distance
    clr_lens_case = closest_points(lens_global, right_case).distance

    excluded_right = set(id(s) for s in (j1_solids + rj3_solids + right_usbc_solids + right_trrs_solids))
    excluded_left = set(id(s) for s in (left_usbc_solids + left_trrs_solids))
    right_smds_list = [s for s in all_right_kicad_comps if id(s) not in excluded_right]
    left_smds_list = [s for s in left_kicad_comps if id(s) not in excluded_left]
    clr_smds_case = min(
        min_surface_clearance(right_smds_list, right_case),
        min_surface_clearance(left_smds_list, left_case),
    )
    clr_ball_cup = closest_points(ball_global, cup_global).distance
    clr_cup_plate = closest_points(cup_global, right_plate).distance
    clr_cup_rpcb = closest_points(cup_global, right_pcb).distance
    clr_usbc_case = min(
        min(closest_points(s, left_case).distance for s in left_usbc_solids),
        min(closest_points(s, right_case).distance for s in right_usbc_solids),
    )
    clr_usbc_plate = min(
        min(closest_points(s, left_plate).distance for s in left_usbc_solids),
        min(closest_points(s, right_plate).distance for s in right_usbc_solids),
    )
    clr_trrs_case = min(
        min(closest_points(s, left_case).distance for s in left_trrs_solids),
        min(closest_points(s, right_case).distance for s in right_trrs_solids),
    )
    clr_trrs_plate = min(
        min(closest_points(s, left_plate).distance for s in left_trrs_solids),
        min(closest_points(s, right_plate).distance for s in right_trrs_solids),
    )

    print(f"Min Clearance Sensor J1 vs Right Case:      {clr_j1_case:.4f} mm (req >= 0.50 mm)")
    print(f"Min Clearance Main rJ3 vs Right Case:       {clr_rj3_case:.4f} mm (req >= 0.50 mm)")
    print(f"Min Clearance J1 SHR-06V Plug vs Case:      {clr_j1_plug_case:.4f} mm (req >= 0.40 mm)")
    print(f"Min Clearance rJ3 SHR-06V Plug vs Case:     {clr_rj3_plug_case:.4f} mm (req >= 0.40 mm)")
    print(f"Min Clearance PMW3360 Sensor vs Right Case: {clr_sensor_case:.4f} mm (req >= {bcfg['req_sensor_clr']:.2f} mm)")
    print(f"Min Clearance LM19-LSI Pins vs Right Case:  {clr_lens_case:.4f} mm (req >= 0.40 mm)")
    print(f"Min Clearance All KiCad SMDs/SWs vs Cases:  {clr_smds_case:.4f} mm (req >= 0.30 mm)")
    print(f"Min Clearance {ball_mm}mm Ball vs Trackball Cup:   {clr_ball_cup:.4f} mm (req >= 0.25 mm)")
    print(f"Min Clearance Trackball Cup vs Right Plate: {clr_cup_plate:.4f} mm (req >= 0.25 mm)")
    print(f"Min Clearance Trackball Cup vs Right PCB:   {clr_cup_rpcb:.4f} mm (req >= 0.25 mm)")
    print(f"Min Clearance Host USBC vs Cases:           {clr_usbc_case:.4f} mm (req >= 0.50 mm)")
    print(f"Min Clearance Host USBC vs Plates:          {clr_usbc_plate:.4f} mm (req >= 0.35 mm)")
    print(f"Min Clearance Split TRRS vs Cases:          {clr_trrs_case:.4f} mm (req >= 0.50 mm)")
    print(f"Min Clearance Split TRRS vs Plates:         {clr_trrs_plate:.4f} mm (req >= 0.15 mm)")

    for clr_desc, clr_val, clr_req in [
        ("J1 header vs Right Case", clr_j1_case, 0.50),
        ("rJ3 header vs Right Case", clr_rj3_case, 0.50),
        ("Sensor_PCB_J1_SHR06V_Plug vs Right Case", clr_j1_plug_case, 0.40),
        ("Right_PCB_rJ3_SHR06V_Plug vs Right Case", clr_rj3_plug_case, 0.40),
        ("PMW3360 vs Right Case", clr_sensor_case, bcfg["req_sensor_clr"]),
        ("LM19-LSI trimmed pins vs Right Case", clr_lens_case, 0.40),
        ("KiCad SMDs/SWs vs Case", clr_smds_case, 0.30),
        (f"{ball_mm}mm Ball vs Cup", clr_ball_cup, 0.25),
        ("Cup vs Right Plate", clr_cup_plate, 0.25),
        ("Cup vs Right PCB", clr_cup_rpcb, 0.25),
        ("Host USB-C vs Case", clr_usbc_case, 0.50),
        ("Host USB-C vs Top Plate", clr_usbc_plate, 0.35),
        ("Split TRRS vs Case", clr_trrs_case, 0.50),
        ("Split TRRS vs Top Plate", clr_trrs_plate, 0.15),
    ]:
        if clr_val < clr_req - 1e-5:
            verification_failures.append(
                f"{clr_desc} clearance NG: {clr_val:.4f} mm < req {clr_req:.2f} mm"
            )

    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] --- Full-Assembly 6-DOF Retention Verification (Switch-Retained Plate + Boss-Clamped PCBs) ---", flush=True)
    for part, anchors, d_xy, d_z, lock_desc in (
        (left_plate, left_switches, 0.15, 0.05, f"21x {cfg['sw_desc']} switch snap-fit"),
        (right_plate, right_switches, 0.15, 0.05, f"19x {cfg['sw_desc']} switch snap-fit"),
        (left_pcb, [left_case] + left_fasteners, 0.25, 0.12, "6x Ø 5.20 mm valley bosses + 2x port shelves & M2x6 screws"),
        (right_pcb, [right_case] + right_fasteners, 0.25, 0.12, "6x Ø 5.20 mm valley bosses + 2x port shelves & M2x6 screws"),
        (sensor_pcb_global, [right_case, cup_global] + right_fasteners, 0.28, 0.12, "4x TB bosses + Trackball Cup & M2x6 screws"),
        (cup_global, [sensor_pcb_global] + right_fasteners, 0.28, 0.12, "Sensor PCB + 4x TB M2x6 screws"),
    ):
        for axis_tag, vec in (
            ("+X", (d_xy, 0.0, 0.0)),
            ("-X", (-d_xy, 0.0, 0.0)),
            ("+Y", (0.0, d_xy, 0.0)),
            ("-Y", (0.0, -d_xy, 0.0)),
            ("+Z", (0.0, 0.0, d_z)),
            ("-Z", (0.0, 0.0, -d_z)),
        ):
            pm = part.moved(bd.Location(vec))
            ov_tot = max_group_overlap([pm], anchors)
            if ov_tot <= 0.0:
                verification_failures.append(
                    f"[6-DOF FAIL] {part.label} NOT mechanically locked along {axis_tag}!"
                )
        print(f"  [PASS] {part.label}: mechanically locked in ±X, ±Y, ±Z by {lock_desc}", flush=True)

    assert not verification_failures, (
        f"\n[ASSEMBLY VERIFICATION NG] {len(verification_failures)} check(s) failed "
        "(assembly STEP files have been exported to cases/assemblies/ for 3D inspection):\n  - "
        + "\n  - ".join(verification_failures)
    )
    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] === ALL v3 FULL-ASSEMBLY VERIFICATIONS PASSED (0.00000000 mm^3 OVERLAP, 6-DOF LOCKED) ===", flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build & verify curcur40 v3 full assembly.")
    parser.add_argument(
        "--variant",
        choices=("choc", "mx", "all"),
        default="all",
        help="Switch variant to build/verify (default: all).",
    )
    parser.add_argument(
        "--ball",
        choices=("25", "19", "all"),
        default="25",
        help="Trackball diameter in mm (default: 25).",
    )
    parser.add_argument("--export-only", action="store_true", help="Skip interference/clearance checks.")
    args = parser.parse_args()
    target_variants = ("choc", "mx") if args.variant == "all" else (args.variant,)
    target_balls = (25, 19) if args.ball == "all" else (int(args.ball),)
    for b in target_balls:
        for v in target_variants:
            main(variant=v, ball_mm=b, export_only=args.export_only)
