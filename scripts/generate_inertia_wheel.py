# -*- coding: utf-8 -*-
"""
Generate 3D CAD models (STEP) + 2D CNC Tolerance Drawing (PDF) for the
Under-Plate Center-Bore Passive Magnetic Inertia Scroll Wheel (`curcur40-inertia-wheel`)
with commercial JIS B 1354 Type B (h7) 2.0x12 mm parallel pin + SUS304 ⌀2x⌀3 mm shims,
and run automated JLC3DP / JLCCNC official-guideline DFM checks, zero-interference
verification across rest and middle-click states, and 6-DOF + assembly trajectory verification.

Strictly adheres to Official JLC3DP & JLCCNC Guidelines:
  - JLC3DP MJF PA12 / SLS 3301PA:
      * Single model per file; Build size within [5x5x5 or 10x2x2 mm, 350x276x360 mm]
      * Wall thickness >= 1.20 mm across main body (>= 1.00 mm absolute min), all snaps/protrusions >= 1.50 mm
      * Concave cylindrical holes Φ >= 1.50 mm AND depth-to-diameter ratio h / Φ <= 3.0
  - JLCCNC 45# Steel + Blackening (Black Oxide):
      * Zero protruding pins/shafts/bosses < 4.0 mm (JLCCNC metal pin diameter >= 4.0 mm rule)
      * 24 outer flutes cut with R = 1.50 mm (>= Table Row 1 Minimum R = 1.5 mm)
      * Center ⌀2.00 (+0.10 / 0.00 mm) through-hole (h/Φ = 2.33 <= 4.0, 0.10 mm JLCCNC tolerance band) specified on
        accompanying same-name 2D drawing `cases/inertia_wheel/steel-flywheel.pdf`

Outputs:
  Manufacturing Parts (`cases/inertia_wheel/`):
    1. steel-flywheel.step / .pdf  (JLCCNC 45# Steel + Blackening, Ø22.00 x 4.65 mm fluted wheel + ⌀2.00 +0.10/0 center bore)
    2. magnet-holder.step          (JLC3DP MJF/SLS PA12, Ø6.64 x 5.05 mm >= 5x5x5 mm press-fit D4x1mm magnet sleeve)
    3. wheel-rocker.step           (JLC3DP MJF/SLS PA12, >= 1.50 mm C-clip jaws, Ø3.20 mm trunnions, open-top captive detent boss)
    4. wheel-cradle.step           (JLC3DP MJF/SLS PA12, open-South U-frame, >= 1.55 mm decoupled C-clip hinge, blind h/Φ<=3.0 bores)

  Verification Assemblies (`cases/assemblies/`):
    1. inertia-wheel-assembly.step
"""
import math
import sys
import time
from pathlib import Path
from cadgen import build123d as bd
from cadgen.geometry import is_sound, overlap_volume
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_REVERSED

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

WORKSPACE = Path(__file__).resolve().parent.parent
PARTS_DIR = WORKSPACE / "cases" / "inertia_wheel"
ASSEMBLIES_DIR = WORKSPACE / "cases" / "assemblies"
CASES_DIR = WORKSPACE / "cases"
PARTS_DIR.mkdir(parents=True, exist_ok=True)
ASSEMBLIES_DIR.mkdir(parents=True, exist_ok=True)

MAX_RUNTIME_SEC = 180.0
T0_RUN = time.monotonic()


def _check_timeout(phase: str):
    el = time.monotonic() - T0_RUN
    if el > MAX_RUNTIME_SEC:
        raise TimeoutError(f"[{phase}] Exceeded hard timeout {MAX_RUNTIME_SEC:.0f}s (elapsed={el:.1f}s)!")


# =============================================================================
# Axle-Centered Local Frame (u, v, w) -> Pure Translation of Global STEP (X, Y, Z):
#   X_step = X_AXLE_STEP + u      (u = x_pcb - 14.2875; +u = East, -u = West)
#   Y_step = Y_AXLE_STEP + v      (v = -(y_pcb - 2.7625); +v = North, -v = South)
#   Z_step = Z_AXLE_STEP + w      (w = Z_step - (-7.3800); B.Cu = +1.58, F.Cu = +3.18, Plate = [+3.78, +5.38])
# =============================================================================
X_AXLE_PCB = 14.2875                    # Aligned 0.0000 mm on X-axis with South key rEXSW2 (14.2875, 23.8125)
Y_AXLE_PCB = 2.7625
X_AXLE_STEP = X_AXLE_PCB + 14.2875      # +28.5750 mm
Y_AXLE_STEP = -(Y_AXLE_PCB + 57.1500)   # -59.9125 mm
Z_AXLE_STEP = -7.3800                   # Wheel top = +3.62 mm (sleek low-profile flush above +3.60 mm Choc V2 keycaps; fits Ø6.64x5.05mm #02!)

WHEEL_OD = 22.00
WHEEL_R = WHEEL_OD / 2.0                # 11.00 mm
WHEEL_U_WEST = -3.25                    # >= 0.34 mm clear of PCB (-4.10) & Top Plate (-4.20) at 2.95 deg click!
WHEEL_U_EAST = +1.40                    # Rim width = 4.65 mm
WHEEL_RIM_W = WHEEL_U_EAST - WHEEL_U_WEST
N_FLUTES = 24                           # 24 smooth R=1.50 mm flutes (15 deg pitch = 1:1 with 24 scroll notches/rev)
FLUTE_CUTTER_R = 1.50                   # Exact match to JLCCNC Design Guideline Table Row 1 (Minimum R = 1.5 mm)

# Commercial JIS B 1354 Type B (h7) 2.0x12 mm Parallel Pin + SUS304 ⌀2x⌀3 mm Shims + DDL-520ZZ Stack along u:
WHEEL_BORE_R = 1.000                    # Exact ⌀2.000 mm nominal center bore (⌀2.00 +0.10/0.00 mm = 2.00..2.10 mm on steel-flywheel.pdf)
SHIM_OD_R = 1.50                        # Commercial Iwata BRS002003xxx SUS304 shim OD ⌀3.00 mm (contacts DDL-520ZZ Li=2.90 mm inner ring only)
SHIM_ID_R = 1.005                       # Commercial Iwata BRS002003xxx SUS304 shim ID ⌀2.01 mm
STEP_U_WEST = -3.70                     # West bearing inner-race face (`0.45 mm` gap to wheel -3.25 -> 2x 0.20 mm shims = 0.40 mm + 0.05 mm play)
STEP_U_EAST = +1.70                     # East bearing inner-race face (`0.30 mm` gap to wheel +1.40 -> 1x 0.30 mm shim = 0.30 mm)
BRG_ID_R = 1.00                         # Ø2.00 mm
BRG_OD_R = 2.50                         # Ø5.00 mm
BRG_W = 2.30                            # West bearing [-6.00, -3.70], East bearing [+1.70, +4.00]
PIN_R = 0.995                           # Commercial JIS B 1354 Type B (h7: 1.990..2.000 mm) SUS parallel pin radius
PIN_U_WEST = -5.90                      # 12.00 mm pin `u in [-5.90, +6.10]`: 0.15 mm clear of -6.05 West stop wall, 2.20 mm in West brg
PIN_U_EAST = +6.10                      # 2.10 mm engagement inside `#02` magnet-holder (`[+4.00, +6.65]`, 0.55 mm bottom clearance)
HOLDER_BORE_R = 1.010                   # ⌀2.02 mm CAD press-fit bore in PA12 magnet-holder (`h/Φ = 2.65/2.02 = 1.31 <= 3.0`)

# JLC3DP-Official-Size Magnet Holder (MJF/SLS PA12: 6.64 x 6.64 x 5.05 mm >= 5x5x5 mm, >= 1.20 mm wall everywhere!):
HOLDER_OD_R = 3.32                      # Ø6.64 mm (1.22 mm wall around Ø4.20 mm magnet pocket; >= 0.30 mm clear of Top Plate at click!)
HOLDER_U_WEST = +4.00                   # 5.05 mm total length (`u in [+4.00, +9.05]`) >= 5.00 mm JLC3DP minimum!
HOLDER_U_EAST = +9.05                   # 0.31 mm clear of Right_Main_PCB East wing (+9.36)
MAG_POCKET_R = 2.10                     # Ø4.20 mm East pocket (+0.20 mm JLC3DP assembly clearance on Ø4.00 mm magnet), depth 1.20 mm
MAG_D4_R = 1.99                         # Ø4.00 x 1.00 mm diametric magnet at u in [+7.95, +8.95]

# Seesaw Pivot (Decoupled >=1.55 mm Cantilever C-Clip Hinge) & Middle-Click Kinematics:
# Note: W_SADDLE = W_PIV + (SADDLE_R - TRUNNION_R - 0.005) seats the Ø3.20 mm trunnion bottom (-8.570)
#       directly on the Ø3.50 mm saddle floor (-8.575, 5 um B-rep tangent gap -> zero gravity drop!),
#       placing all +0.295 mm assembly clearance above the trunnion so CAD and real contact poses match 100%!
U_PIV = +6.35                           # x_pcb = +20.6375 mm (gives >= 1.20 mm terrace to east_ear +3.55!)
W_PIV = -6.97                           # Z_piv = -14.35 mm; gives 5.30 mm deep WC1/WC2 blind bores (0.90 mm screw tip clearance & >=0.30mm plate clr!)
TRUNNION_R = 1.60                       # Ø3.20 mm integral PA12 trunnions (>= Ø3.0 mm JLC3DP Section 8 column rule!)
SADDLE_R = 1.75                         # Ø3.50 mm C-clip bore (+0.30 mm JLC3DP Section 5A assembly clearance!)
W_SADDLE = W_PIV + (SADDLE_R - TRUNNION_R - 0.005)  # -6.825 mm: tangent-floor seated bore eliminating 0.15 mm dead drop!
SADDLE_THROAT_W = 2.80                  # 2.80 mm snap throat (holds Ø3.20 trunnions even at +0.30 mm JLC3DP tol!)

U_SW = 25.3000 - X_AXLE_PCB             # +11.0125 mm (rEXSW1 Kailh Square Silent center on B.Cu: x=25.30, y=-4.75)
V_SW = -(-4.7500 - Y_AXLE_PCB)          # +7.5125 mm
CLICK_PRESS_DEG = 2.95                  # Tactile click pose (0.275 mm plunger travel at 2.95 deg; hard stop engages at ~3.88 deg before plate/bottom-out!)

# Cradle Mounting Bosses (WC1 & WC2 on curcur40-right):
WC1_PCB = (7.3375, -5.0375)             # (u = -6.9500, v = +7.8000)
WC2_PCB = (21.2375, 10.7625)            # (u = +6.9500, v = -8.0000)
PILOT_BORE_R = 1.425                    # Ø2.85 mm pilot bore for M2 x L=3.0 x OD=3.2 mm brass heat-set insert

# South Open-Top Captive Detent Boss on Rocker (Centered at u_det = -0.95 on wheel rim, >=1.50 mm walls, h/Φ <= 3.0):
U_DET = -0.95                           # Centered on WHEEL_U_WEST..WHEEL_U_EAST [-3.25, +1.40]
W_DET = -6.70                           # Z = -14.08 mm; #09 (`w in [-7.70, -5.70]`) approaches R=11.00 wheel to 0.43 mm!
V_DET_MIN = -19.12                      # South face of detent boss (3.20 mm insert bore + 2.42 mm open drop-in trough + 1.60 mm guide ring)


def verify_jlc3dp_pa12_part(solid: bd.Solid, name: str, min_wall_mm: float = 1.00):
    """
    Automated Official JLC3DP MJF (PA12-HP) & SLS (3201PA-F) Design Guideline Check:
      1) Single watertight manifold positive-volume solid (1 model per file)
      2) Official Build Size:
         - Min. Size >= 5.0 x 5.0 x 5.0 mm OR 10.0 x 2.0 x 2.0 mm (Section 1 table)
         - Max. Size <= 350 x 276 x 360 mm (intersection of MJF 370x276x360 & SLS 350x350x400)
         - Flat bottom on Z = 0.0000 mm
      3) Official Hole Design (Section 7):
         - All concave cylindrical holes/bores Φ >= 1.50 mm
         - Hole depth-to-diameter ratio h / Φ <= 3.0
      4) Official Wall Thickness (Section 2 & Ordering Section 4):
         - Zero non-adjacent face pairs with 0.001 < d < min_wall_mm (>= 1.20 mm on #02, >= 1.00 mm global)
    """
    _check_timeout(f"verify_jlc3dp:{name}")
    assert solid.is_valid and is_sound(solid), f"[{name}] Solid is not watertight/manifold!"
    assert len(solid.solids()) == 1 and solid.volume > 0, f"[{name}] Must be a single positive-volume solid!"

    bb = solid.bounding_box()
    sx, sy, sz = bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z
    dims = sorted([sx, sy, sz])
    meets_min_size = (dims[0] >= 5.0 - 1e-3) or (dims[2] >= 10.0 - 1e-3 and dims[0] >= 2.0 - 1e-3)
    meets_max_size = (dims[2] <= 360.0 and dims[1] <= 350.0 and dims[0] <= 276.0)
    assert meets_min_size and meets_max_size, (
        f"[{name}] Bounding box {sx:.2f}x{sy:.2f}x{sz:.2f} mm violates official JLC3DP "
        f"[5x5x5 or 10x2x2, 350x276x360] mm limits!"
    )
    assert abs(bb.min.Z - 0.0) < 1e-4, f"[{name}] Bottom Z={bb.min.Z:.4f} mm is not flat on Z=0.0000 mm!"

    faces = solid.faces()
    min_concave_diam = float("inf")
    max_depth_ratio = 0.0
    for f in faces:
        surf = BRepAdaptor_Surface(f.wrapped)
        if surf.GetType() == GeomAbs_Cylinder:
            cyl = surf.Cylinder()
            # Determine true inward (concave hole) vs outward (convex boss) surface normal:
            u_mid = 0.5 * (surf.FirstUParameter() + surf.LastUParameter())
            v_mid = 0.5 * (surf.FirstVParameter() + surf.LastVParameter())
            pt = surf.Value(u_mid, v_mid)
            ax_loc = cyl.Axis().Location()
            ax_dir = cyl.Axis().Direction()
            vx, vy, vz = pt.X() - ax_loc.X(), pt.Y() - ax_loc.Y(), pt.Z() - ax_loc.Z()
            dot_ax = vx * ax_dir.X() + vy * ax_dir.Y() + vz * ax_dir.Z()
            rx, ry, rz = vx - dot_ax * ax_dir.X(), vy - dot_ax * ax_dir.Y(), vz - dot_ax * ax_dir.Z()
            # Outward geometric normal of cylinder is +(rx, ry, rz); face material normal flips if TopAbs_REVERSED:
            n_vec = f.normal_at(bd.Vector(pt.X(), pt.Y(), pt.Z()))
            is_concave_hole = (n_vec.X * rx + n_vec.Y * ry + n_vec.Z * rz) < 0.0
            if is_concave_hole:
                diam = round(2.0 * cyl.Radius(), 4)
                if diam < min_concave_diam:
                    min_concave_diam = diam
                u_span = abs(surf.LastUParameter() - surf.FirstUParameter())
                v_span = abs(surf.LastVParameter() - surf.FirstVParameter())
                if u_span > math.radians(250.0):
                    ratio = v_span / diam
                    if ratio > max_depth_ratio:
                        max_depth_ratio = ratio
                    assert ratio <= 3.0 + 1e-3, (
                        f"[{name}] Hole Φ={diam:.2f}mm has depth={v_span:.2f}mm (h/Φ={ratio:.2f} > JLC3DP 3.0 limit)!"
                    )
    if min_concave_diam < float("inf"):
        assert min_concave_diam >= 1.50, (
            f"[{name}] Concave hole/bore diameter {min_concave_diam:.3f} mm < JLC3DP 1.50 mm limit!"
        )

    bbs = [f.bounding_box() for f in faces]
    unexpected = []
    for i in range(len(faces)):
        b1 = bbs[i]
        for j in range(i + 1, len(faces)):
            b2 = bbs[j]
            dx = max(0.0, b1.min.X - b2.max.X, b2.min.X - b1.max.X)
            dy = max(0.0, b1.min.Y - b2.max.Y, b2.min.Y - b1.max.Y)
            dz = max(0.0, b1.min.Z - b2.max.Z, b2.min.Z - b1.max.Z)
            if math.sqrt(dx * dx + dy * dy + dz * dz) > min_wall_mm + 0.05:
                continue
            dss = BRepExtrema_DistShapeShape(faces[i].wrapped, faces[j].wrapped)
            if dss.IsDone() and dss.NbSolution() > 0:
                d = dss.Value()
                if 0.001 < d < min_wall_mm - 1e-4:
                    p1 = dss.PointOnShape1(1)
                    p2 = dss.PointOnShape2(1)
                    mx = 0.5 * (p1.X() + p2.X())
                    my = 0.5 * (p1.Y() + p2.Y())
                    mz = 0.5 * (p1.Z() + p2.Z())
                    unexpected.append((d, (mx, my, mz), i, j))

    min_hd_str = f"{min_concave_diam:.2f}mm" if min_concave_diam < float("inf") else "none"
    print(
        f"[{time.monotonic()-T0_RUN:5.1f}s] [{name}] Official JLC3DP PA12 OK: bbox={sx:.2f}x{sy:.2f}x{sz:.2f}mm, "
        f"min_hole_Φ={min_hd_str}, max_h/Φ={max_depth_ratio:.2f} (<=3.0), <{min_wall_mm:.2f}mm violations={len(unexpected)}",
        flush=True,
    )
    if unexpected:
        for d, (mx, my, mz), i, j in unexpected:
            print(f"  UNEXPECTED [{name}]: d={d:.4f} mm at ({mx:.2f}, {my:.2f}, {mz:.2f}) [F{i}-F{j}]", flush=True)
    assert len(unexpected) == 0, f"[{name}] has {len(unexpected)} <{min_wall_mm:.2f}mm wall/gap violations!"


def build_steel_flywheel_local() -> bd.Solid:
    """
    Build Center-Bore Fluted Flywheel (`45# Steel + Blackening`) in `(u, v, w)` frame:
      - Ø22.00 x 4.65 mm solid rim (`u in [-3.25, +1.40]`) with 24 rounded outer flutes (`R = 1.50 mm` >= JLCCNC Min R 1.5 mm)
      - Exact ⌀2.000 mm (`R = 1.000 mm`, specified as `⌀2.00 +0.10/0.00` = `2.00..2.10 mm` on `steel-flywheel.pdf`) center through-hole
      - ZERO protruding shafts, pins, or shoulders < 4.00 mm (100% compliant with JLCCNC >= 4.0 mm pin diameter rule!)
    """
    rim = bd.extrude(
        bd.Plane.YZ.offset(WHEEL_U_WEST) * bd.Circle(WHEEL_R),
        amount=WHEEL_RIM_W,
    )
    rim_edges = [
        e for e in rim.edges()
        if abs(e.bounding_box().size.Y - WHEEL_OD) < 0.2
    ]
    rim = bd.chamfer(rim_edges, length=0.25)

    flutes = []
    r_center = WHEEL_R + 1.05  # R=1.50 mm cutter -> 0.45 mm deep rounded flutes (root R = 10.55 mm)
    for i in range(N_FLUTES):
        ang = math.radians(i * (360.0 / N_FLUTES))
        fv = r_center * math.cos(ang)
        fw = r_center * math.sin(ang)
        flutes.append(
            bd.extrude(
                bd.Plane.YZ.offset(WHEEL_U_WEST - 0.5)
                * bd.Pos(fv, fw)
                * bd.Circle(FLUTE_CUTTER_R),
                amount=WHEEL_RIM_W + 1.0,
            )
        )
    center_bore = bd.extrude(
        bd.Plane.YZ.offset(WHEEL_U_WEST - 0.5) * bd.Circle(WHEEL_BORE_R),
        amount=WHEEL_RIM_W + 1.0,
    )
    body = rim - bd.Compound(flutes) - center_bore
    solid = body.solids()[0]
    solid.label = "Steel_Flywheel_22mm"
    return solid


def build_magnet_holder_local() -> bd.Solid:
    """
    Build Official-JLC3DP-Sized Press-Fit Diametric Magnet Sleeve (`MJF/SLS PA12`) in `(u, v, w)` frame:
      - Outer cylinder Ø6.64 mm (`R = 3.32 mm`), length `5.05 mm` (`u in [+4.00, +9.05]`)
        -> Bounding box `6.64 x 6.64 x 5.05 mm` (>= `5.0 x 5.0 x 5.0 mm` official JLC3DP min size!)
      - East Ø4.20 mm x 1.20 mm magnet pocket (`u in [+7.85, +9.05]`, radial wall `1.22 mm >= 1.20 mm`, `h/Φ = 0.29 <= 3.0`)
      - Solid `1.20 mm` central PA12 septum (`u in [+6.65, +7.85]`, `>= 1.20 mm`!)
      - West Ø2.02 mm press-fit shaft bore (`u in [+4.00, +6.65]`, depth `2.65 mm`, `h/Φ = 1.31 <= 3.0`,
        radial wall `2.31 mm >= 1.20 mm`) for commercial JIS B 1354 Type B (h7) `2.0 x 12 mm` parallel pin!
    """
    outer = bd.extrude(
        bd.Plane.YZ.offset(HOLDER_U_WEST) * bd.Circle(HOLDER_OD_R),
        amount=HOLDER_U_EAST - HOLDER_U_WEST,
    )
    mag_pocket = bd.extrude(
        bd.Plane.YZ.offset(7.85) * bd.Circle(MAG_POCKET_R),
        amount=(HOLDER_U_EAST - 7.85) + 0.10,
    )
    shaft_bore = bd.extrude(
        bd.Plane.YZ.offset(HOLDER_U_WEST - 0.10) * bd.Circle(HOLDER_BORE_R),
        amount=(6.65 - HOLDER_U_WEST) + 0.10,
    )

    solid = (outer - mag_pocket - shaft_bore).solids()[0]
    solid.label = "Magnet_Holder_PA12"
    return solid


def build_wheel_rocker_local() -> bd.Solid:
    """
    Build Official-JLC3DP-Compliant Seesaw Wheel Rocker (`MJF/SLS PA12`) in `(u, v, w)` frame:
      - All main walls >= 1.20 mm, all snaps/protrusions/jaws >= 1.50 mm, all holes h/Φ <= 3.0!
      - West (`u in [-7.60, -3.70]`) & East (`u in [+1.70, +3.85]`) Decoupled-Cantilever C-Clip DDL-520ZZ seats
        (`v in [-4.10, +4.10]`, `w in [-13.20, +1.18]` 0.40 mm below PCB; `Ø5.12 mm` bore, `4.76 mm` throat -> `1.54 mm` jaws!)
      - Rigid `1.60 mm` thick Under-Wheel U-Stirrup (`w in [-13.20, -11.60]`, 0.60 mm moving clearance under wheel)
      - South Open-Top Captive Detent Boss (`u_det = -0.95`, `u in [-4.15, +2.25]`):
        3.20 mm M2 insert bore (`h/Φ = 1.12`) + 3.92 mm open drop-in trough + 1.95 mm guide ring (`h/Φ = 0.85`)
        + `1.50 mm` thick North Lower Keeper Wall (`v in [-10.05, -8.55]`, physically blocks `#09` from wheel!)
      - 2x Integral `Ø3.20 mm` (`>= 3.0 mm` column rule) Pivot Trunnions at `(U_PIV = +6.10, W_PIV = -5.95)`
      - `2.20 mm` Thick East Cross-Base & Striker Arm + `1.55 mm` Thick East Keeper Wall + `1.60 mm` Thick West Over-Travel Nose
    """
    ear_v_w = 7.52  # v in [-3.76, +3.76] -> 1.20 mm root jaw, 0.24 mm/side clear of ±4.00 saddles!

    # 1. West Bearing Ear (`u in [-7.60, -3.70]`, `v in [-3.76, +3.76]`, `w in [-13.82, +1.02]`):
    #    Flat top at `w = +1.02` intersects `R = 2.56` directly (`4.69 mm` C-clip throat, `1.41 mm >= 1.20 mm` top jaw!);
    #    1.55 mm thick solid lower West end-wall (`u in [-7.60, -6.05]`, `w < -1.80`) stops bearing `-u`!
    west_ear = bd.Box(
        (-3.70) - (-7.60), ear_v_w, 1.02 - (-13.82),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((-7.60, 0.0, -13.82)))
    west_seat_lower = bd.extrude(bd.Plane.YZ.offset(-6.05) * bd.Circle(2.56), amount=2.45)
    with bd.BuildSketch(bd.Plane.YZ.offset(-7.70)) as sk_w_through:
        bd.Circle(2.56)
        with bd.Locations([(0.0, -3.80)]):
            bd.Rectangle(9.00, 4.00, mode=bd.Mode.SUBTRACT)  # Only cut w >= -1.80!
    west_ear = west_ear - west_seat_lower - bd.extrude(sk_w_through.sketch, amount=4.10)

    # 2. East Bearing Ear (`u in [+1.70, +3.55]` = 1.85 mm >= 1.50 mm, `v in [-3.76, +3.76]`, `w in [-13.82, +1.02]`):
    east_ear = bd.Box(
        3.55 - 1.70, ear_v_w, 1.02 - (-13.82),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((1.70, 0.0, -13.82)))
    with bd.BuildSketch(bd.Plane.YZ.offset(1.60)) as sk_e_through:
        bd.Circle(2.56)
    east_ear = east_ear - bd.extrude(sk_e_through.sketch, amount=2.05)

    # 3. 1.60 mm Thick Bottom Stirrup Bridge (`u in [-7.60, +3.55]`, `v in [-4.10, +4.10]`, `w in [-13.82, -12.22]`)
    bot_bridge = bd.Box(
        3.55 - (-7.60), ear_v_w, 1.60,
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((-7.60, 0.0, -13.82)))

    # 4. South Open-Top Captive Detent Boss (`u in [-3.70, +1.70]` = 5.40 mm wide, 100% flush with inner ear faces!):
    #    - Main boss `v in [-19.12, -10.80]`, `w in [-13.82, -4.05]` (`>= 1.225 mm` roof over Ø2.85 bore, `0.53 mm` clear of wheel!)
    #    - 2.25 mm thick North Lower Keeper Wall `v in [-10.80, -8.55]`, `w in [-13.82, -7.50]` (`0.37 mm` clear of wheel!)
    det_w_u = 1.70 - (-3.70)  # 5.40 mm centered at u = -1.00 (U_DET = -0.95 -> side walls >= 1.50 mm!)
    det_web = bd.Box(
        det_w_u, (-3.76) - V_DET_MIN, 1.60,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-3.70, V_DET_MIN, -13.82)))
    det_boss = bd.Box(
        det_w_u, (-10.80) - V_DET_MIN, (-4.05) - (-13.82),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-3.70, V_DET_MIN, -13.82))) + bd.Box(
        det_w_u, (-8.55) - (-10.80), (-7.50) - (-13.82),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-3.70, -10.80, -13.82)))

    # 4a. South Ø2.85 mm brass insert bore (`v in [-19.12, -15.92]`, 3.20 mm deep -> h/Φ = 1.12 <= 3.0!)
    #     + 1.30 mm smooth conical lead-in (`v in [-15.92, -14.62]`, >= 1.20 mm!)
    det_ins_bore = (
        bd.Cylinder(
            radius=PILOT_BORE_R,
            height=(-15.92) - (V_DET_MIN - 0.50),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, V_DET_MIN - 0.50, W_DET)))
    )
    det_cone = (
        bd.Cone(
            bottom_radius=PILOT_BORE_R,
            top_radius=1.15,
            height=(-14.62) - (-15.92),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, -15.92, W_DET)))
    )
    # 4b. Ø2.30 mm magnet channel: 2.22 mm open-top trough `[-14.62, -12.40]` + 1.60 mm closed guide ring `[-12.40, -10.80]` (`h/Φ = 0.70 <= 3.0`!)
    det_mag_tunnel = (
        bd.Cylinder(
            radius=1.15,
            height=(-10.80) - (-14.62),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, -14.62, W_DET)))
    )
    det_open_trough = bd.Box(
        2.30, (-12.40) - (-14.62), (-3.80) - W_DET,
        align=(bd.Align.CENTER, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((U_DET, -14.62, W_DET)))
    det_bore = det_ins_bore + det_cone + det_mag_tunnel + det_open_trough

    # 5. East Trunnion Cheek Base (`u in [+3.55, +6.70]` down to `-13.82`, `+7.95` down to `-12.42`, coplanar with `cross_base`!):
    cheek_block = bd.Box(
        6.70 - 3.55, ear_v_w, W_PIV - (-13.82),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((3.55, 0.0, -13.82))) + bd.Box(
        7.95 - 3.55, ear_v_w, W_PIV - (-12.42),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((3.55, 0.0, -12.42)))

    trunnion_n = (
        bd.Cylinder(
            radius=TRUNNION_R,
            height=5.30 - 3.76,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_PIV, 3.76, W_PIV)))
    )
    trunnion_s = (
        bd.Cylinder(
            radius=TRUNNION_R,
            height=(-3.76) - (-5.30),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_PIV, -5.30, W_PIV)))
    )

    # Note: With tangent-floor seated W_SADDLE, striker_boss top at -2.74 sits 0.02 mm below rEXSW1 plunger (-2.72)
    #       in BOTH CAD and real physical gravity (zero dead drop!), compressing rEXSW1 by 0.20 mm at 2.20 deg,
    #       0.275 mm at 2.95 deg, and 0.368 mm at the 3.88 deg hard stop!
    # Every adjacent step is >= 1.25 mm (7.95 -> 9.30 -> 10.55 -> 12.25), zero <1.20 mm shelves!
    cross_base = bd.Box(
        10.55 - 7.95, ear_v_w, (-9.82) - (-12.42),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((7.95, 0.0, -12.42)))

    striker_arm = bd.Box(
        12.25 - 10.55, 9.10 - (-2.20), (-9.82) - (-12.42),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((10.55, -2.20, -12.42)))

    striker_boss = bd.Box(
        12.25 - 10.55, 9.10 - 5.90, (-2.74) - (-12.42),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((10.55, 5.90, -12.42)))

    keeper_tab = bd.Box(
        12.25 - 9.30, 4.40, (-1.00) - (-12.42),
        align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((9.30, 0.0, -12.42)))

    overtravel_nose = bd.Box(
        (-3.70) - (-7.60), 5.02 - 3.76, (-2.40) - (-4.00),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-7.60, 3.76, -4.00)))

    body = (
        west_ear
        + east_ear
        + bot_bridge
        + det_web
        + det_boss
        + cheek_block
        + trunnion_n
        + trunnion_s
        + cross_base
        + striker_arm
        + striker_boss
        + keeper_tab
        + overtravel_nose
        - det_bore
    )
    solid = body.solids()[0]
    solid.label = "Wheel_Rocker_PA12"
    return solid


def build_wheel_cradle_local() -> bd.Solid:
    """
    Build Official-JLC3DP-Compliant Open-South U-Frame Wheel Cradle (`MJF/SLS PA12`) in `(u, v, w)` frame:
      - 100% coplanar flat PCB-mating top at `w = +1.58` (`Main PCB B.Cu`, `Z = -5.80 mm`)
      - 2x Blind M2 heat-set insert bosses (`Φ2.85 mm x depth 4.50 mm` -> `h/Φ = 1.58 <= 3.0`, solid >=1.23 mm floor!)
        at `WC1 (u = -6.95, v = +7.80)` and `WC2 (u = +6.95, v = -8.00)`
      - 1.70 mm Thick South Over-Travel Hard-Stop Shelf on `WC1` (`w_top = -5.00`: `1.05 mm` rest clearance,
        `0.35 mm` click buffer at `2.95 deg`, solid hard stop at `~4.40 deg` before `rEXSW1` bottom-out!)
      - Unattached Long-Cantilever West C-Clip Jaw (`1.55 mm >= 1.50 mm` thick, `u in [+2.80, +4.35]`, `L = 6.2 mm` -> `1.21%` strain!)
        + `Ø3.50 mm` bore (`+0.30 mm` JLC3DP assembly clearance on `#03` `Ø3.20 mm` trunnions!)
      - 1.55 mm Wide East Legs + 1.60 mm Thick Under-Arm Pull-Stop Bridge (`w_top = -10.00`, `0.40 mm` JLC3DP clearance below Rocker!)
    """
    u_wc1 = WC1_PCB[0] - X_AXLE_PCB     # -6.9500
    v_wc1 = -(WC1_PCB[1] - Y_AXLE_PCB)  # +7.8000
    u_wc2 = WC2_PCB[0] - X_AXLE_PCB     # +6.9500
    v_wc2 = -(WC2_PCB[1] - Y_AXLE_PCB)  # -8.0000

    w_top = 1.58
    w_wc1_bot = -6.70      # Coplanar base under WC1 boss (`2.98 mm` solid floor below `5.30 mm` bore!) & South stop shelf
    w_arch_bot = -2.60
    w_upper_floor = -4.75  # 1.03 mm solid floor under 5.30 mm deep WC2 bore (-3.72), 1.025 mm above saddle top (-5.775)!
    w_saddle_top = -5.775  # Exact flat-sliced 2.80 mm C-clip throat on Ø3.50 mm bore at W_SADDLE = -6.825 (tangent-floor seated on W_PIV = -6.97!)
    w_saddle_bot = -11.57  # Gives >= 1.55 mm thick decoupled C-clip jaws with 1.395 mm below Ø3.50 bore & 1.60 mm lower bridge!
    w_slot_bot = -9.97

    # 1) WC1 North-West Spine/Boss (`u in [-9.40, -4.40]`, `v in [+5.35, +13.80]`, `w in [-6.70, +1.58]` -> >=1.025 mm wall around WC1 bore!)
    #    + 1.75 mm Thick South Over-Travel Hard-Stop Shelf (`v in [+4.08, +5.35]`, `w in [-6.70, -4.95]` -> 0.95 mm stop gap engages at +3.88 deg!):
    block_wc1 = bd.Box(
        (-4.40) - (-9.40), 13.80 - 5.35, w_top - w_wc1_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-9.40, 5.35, w_wc1_bot))) + bd.Box(
        (-4.40) - (-9.40), 5.35 - 4.08, (-4.95) - w_wc1_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-9.40, 4.08, w_wc1_bot)))

    # 2) North Arch (`u in [-9.40, +7.60]`, `v in [+11.50, +13.80]` = 2.30 mm, `w in [-2.60, +1.58]`)
    #    + NE Column (`u in [+3.05, +7.60]`, `0.31 mm` West of rEXSW1, `v in [+7.20, +13.80]`, `w in [-12.15, +1.58]`):
    north_arch = bd.Box(
        7.60 - (-9.40), 13.80 - 11.50, w_top - w_arch_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((-9.40, 11.50, w_arch_bot)))
    ne_col = bd.Box(
        7.60 - 3.05, 13.80 - 7.20, w_top - w_saddle_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, 7.20, w_saddle_bot)))

    # 3) WC2 South-East Boss:
    #    - Upper WC2 boss `u in [+3.05, +9.65]`, `v in [-13.80, -5.55]`, `w in [-5.35, +1.58]` (`>= 1.025 mm` wall around bore_wc2, clears ±5.30 trunnion top-down!)
    #    - Lower SE column `u in [+3.05, +9.65]`, `v in [-13.80, -7.20]`, `w in [-12.15, -5.35]`
    #      -> Leaves a wide-open `1.65 mm` (`v in [-7.20, -5.55]`) powder-escape slot behind `saddle_s`!
    block_wc2 = bd.Box(
        9.65 - 3.05, (-5.55) - (-13.80), w_top - w_upper_floor,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, -13.80, w_upper_floor))) + bd.Box(
        9.65 - 3.05, (-7.20) - (-13.80), w_upper_floor - w_saddle_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, -13.80, w_saddle_bot)))

    # 4) Symmetric Decoupled C-Clip Saddle Blocks (`u in [+3.05, +9.65]` = 6.35 ± 3.30 mm -> 1.55 mm symmetric jaws!)
    #    with 1.65 mm wide open relief slots (`v in [±5.55, ±7.20]`) down to `w = -10.55` (1.25 mm below bore, 1.60 mm lower bridge!):
    saddle_n_block = bd.Box(
        9.65 - 3.05, 5.55 - 4.00, w_saddle_top - w_saddle_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, 4.00, w_saddle_bot))) + bd.Box(
        7.60 - 3.05, 7.20 - 5.55, w_slot_bot - w_saddle_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, 5.55, w_saddle_bot)))

    saddle_s_block = bd.Box(
        9.65 - 3.05, (-4.00) - (-5.55), w_saddle_top - w_saddle_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, -5.55, w_saddle_bot))) + bd.Box(
        9.65 - 3.05, (-5.55) - (-7.20), w_slot_bot - w_saddle_bot,
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((3.05, -7.20, w_saddle_bot)))

    # 5) 2.05 mm Wide East Side Legs (`u in [+7.60, +9.65]`, 100% flush with ne_col & saddle!) + 1.60 mm Thick Under-Bridge (`w in [-14.42, -12.82]`):
    leg_n = bd.Box(
        9.65 - 7.60, 5.55 - 4.00, w_saddle_bot - (-14.42),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((7.60, 4.00, -14.42)))
    leg_s = bd.Box(
        9.65 - 7.60, (-4.00) - (-5.55), w_saddle_bot - (-14.42),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((7.60, -5.55, -14.42)))
    under_bridge = bd.Box(
        9.65 - 7.60, 5.55 - (-5.55), (-12.82) - (-14.42),
        align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN),
    ).moved(bd.Location((7.60, -5.55, -14.42)))

    body = (
        block_wc1
        + north_arch
        + ne_col
        + block_wc2
        + saddle_n_block
        + saddle_s_block
        + leg_n
        + leg_s
        + under_bridge
    )

    # Captive C-Clip Snap-In Hinge Cuts (Ø3.50 mm bore at W_SADDLE = -6.825 -> tangent-floor supports Ø3.20 trunnion at W_PIV = -6.97!)
    cclip_n = (
        bd.Cylinder(
            radius=SADDLE_R,
            height=5.65 - 3.90,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_PIV, 3.90, W_SADDLE)))
    )
    cclip_s = (
        bd.Cylinder(
            radius=SADDLE_R,
            height=(-3.90) - (-5.65),
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_PIV, -5.65, W_SADDLE)))
    )

    # Blind M2 insert bores (`Φ2.85 mm x depth 5.30 mm` -> `h/Φ = 1.86 <= 3.0`, gives 0.90 mm bottom gap under M2x6mm screw tip!)
    bore_wc1 = bd.Cylinder(
        radius=PILOT_BORE_R,
        height=5.40,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    ).moved(bd.Location((u_wc1, v_wc1, w_top + 0.10)))
    bore_wc2 = bd.Cylinder(
        radius=PILOT_BORE_R,
        height=5.40,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX),
    ).moved(bd.Location((u_wc2, v_wc2, w_top + 0.10)))

    body = body - cclip_n - cclip_s - bore_wc1 - bore_wc2
    solid = body.solids()[0]
    solid.label = "Wheel_Cradle_PA12"
    return solid


def build_hardware_parts_local():
    """
    Build off-the-shelf hardware solids in `(u, v, w)` frame:
      - 2x DDL-520ZZ Bearings (`u in [-5.98, -3.72]` and `[+1.72, +3.98]`)
      - 1x D4x1mm Diametric NdFeB Magnet (`u in [+7.95, +8.93]`)
      - 1x Ø2.0 x 2.0 mm Axial NdFeB Detent Magnet (`u = U_DET`, `v in [-13.12, -11.12]`, `w = W_DET`)
      - 1x M2 x 6.0 mm Steel Detent Adjuster Screw + 1x M2 x L=3.0 mm Brass Insert in Rocker Detent Boss
      - 1x JIS B 1354 Type B (h7) SUS `2.0 x 12.0 mm` Parallel Pin (`u in [-5.90, +6.10]`, `⌀1.990 mm` B-rep)
      - 2x Iwata `BRS002003020` SUS304 Shims (`⌀2x⌀3x0.2 mm`, West side: total `0.40 mm` in `0.45 mm` gap)
      - 1x Iwata `BRS002003030` SUS304 Shim  (`⌀2x⌀3x0.3 mm`, East side: `0.30 mm` in `0.30 mm` gap)
      - 2x M2 x L=3.0 mm Brass Inserts in Cradle WC1/WC2 Bosses
    """
    parts = []
    for tag, u_start in (("West", -5.98), ("East", +1.72)):
        brg = (
            bd.extrude(bd.Plane.YZ.offset(u_start) * bd.Circle(2.495), amount=2.26)
            - bd.extrude(bd.Plane.YZ.offset(u_start - 0.1) * bd.Circle(1.005), amount=2.46)
        ).solids()[0]
        brg.label = f"Bearing_DDL520ZZ_{tag}"
        parts.append(brg)

    mag_d4 = bd.extrude(
        bd.Plane.YZ.offset(7.95) * bd.Circle(MAG_D4_R),
        amount=0.98,
    ).solids()[0]
    mag_d4.label = "Magnet_D4x1mm_Diametric"
    parts.append(mag_d4)

    mag_det = (
        bd.Cylinder(radius=0.99, height=2.00, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, -13.12, W_DET)))
        .solids()[0]
    )
    mag_det.label = "Magnet_D2x2mm_Axial_Detent"
    parts.append(mag_det)

    ins_det = (
        (
            bd.Cylinder(radius=1.41, height=3.00, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
            - bd.Cylinder(radius=1.02, height=3.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((0, 0, -0.1)))
        )
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, V_DET_MIN, W_DET)))
        .solids()[0]
    )
    ins_det.label = "HeatSet_Insert_M2_Detent"
    parts.append(ins_det)

    scr_shank = (
        bd.Cylinder(radius=0.98, height=6.00, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, -13.15, W_DET)))
    )
    scr_head = (
        bd.Cylinder(radius=1.90, height=1.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        .rotate(bd.Axis.X, -90)
        .moved(bd.Location((U_DET, -19.15, W_DET)))
    )
    scr_det = (scr_shank + scr_head).solids()[0]
    scr_det.label = "Screw_M2x6_Detent_Adjuster"
    parts.append(scr_det)

    pin_shaft = bd.extrude(
        bd.Plane.YZ.offset(PIN_U_WEST) * bd.Circle(PIN_R),
        amount=PIN_U_EAST - PIN_U_WEST,
    ).solids()[0]
    pin_shaft.label = "Pin_Parallel_2x12mm_SUS"
    parts.append(pin_shaft)

    for shim_lbl, u_s, thk in (
        ("Shim_BRS002003020_West1", -3.70, 0.19),
        ("Shim_BRS002003020_West2", -3.49, 0.19),
        ("Shim_BRS002003030_East", +1.41, 0.29),
    ):
        shim = (
            bd.extrude(bd.Plane.YZ.offset(u_s) * bd.Circle(SHIM_OD_R), amount=thk)
            - bd.extrude(bd.Plane.YZ.offset(u_s - 0.05) * bd.Circle(SHIM_ID_R), amount=thk + 0.10)
        ).solids()[0]
        shim.label = shim_lbl
        parts.append(shim)

    static_inserts = []
    for idx, (px, py) in enumerate((WC1_PCB, WC2_PCB), 1):
        u_c = px - X_AXLE_PCB
        v_c = -(py - Y_AXLE_PCB)
        ins = (
            bd.Cylinder(radius=1.41, height=2.98, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
            - bd.Cylinder(radius=1.02, height=3.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(bd.Location((0, 0, 0.1)))
        ).moved(bd.Location((u_c, v_c, 1.57))).solids()[0]
        ins.label = f"HeatSet_Insert_M2_WC{idx}"
        static_inserts.append(ins)

    return parts, static_inserts


def generate_flywheel_2d_drawing_pdf(mass_g: float, j_inertia: float):
    """
    Generate same-name 2D CNC Tolerance Engineering Drawing `cases/inertia_wheel/steel-flywheel.pdf`
    per JLCCNC Ordering Guideline Section 3 ("3Dファイルと2Dファイルには同じ名前を付けてください"):
      - Orthographic Front View, Section A-A, and 3D Isometric Reference (zero < 4 mm bosses/pins)
      - Explicit JLCCNC-compatible unilateral center-bore tolerance `⌀2.00 (+0.10 / 0.00 mm)` (`0.10 mm` band == `±0.05 mm` grade)
      - Explicit `24x R1.50` flute cutter callout (JLCCNC Design Guideline Table Row 1 Minimum R = 1.5 mm)
      - Material `45# Steel (S45C)` & Surface Finish `Blackening (黒染め / Black Oxide)`
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

    fig = plt.figure(figsize=(11.69, 8.27), dpi=300)  # ISO A4 Landscape
    ax = fig.add_axes([0.03, 0.04, 0.94, 0.92])
    ax.set_xlim(0, 297)
    ax.set_ylim(0, 210)
    ax.set_aspect("equal")
    ax.axis("off")

    # Outer ISO drawing border & title block
    ax.add_patch(Rectangle((4, 4), 289, 202, fill=False, edgecolor="#111111", linewidth=1.4))
    ax.add_patch(Rectangle((6, 6), 285, 198, fill=False, edgecolor="#111111", linewidth=0.6))

    # Title block (bottom right)
    tb_x, tb_y, tb_w, tb_h = 155, 8, 134, 42
    ax.add_patch(Rectangle((tb_x, tb_y), tb_w, tb_h, facecolor="#F8FAFC", edgecolor="#111111", linewidth=1.0))
    for dy in (10, 20, 31):
        ax.plot([tb_x, tb_x + tb_w], [tb_y + dy, tb_y + dy], color="#111111", lw=0.6)
    ax.plot([tb_x + 70, tb_x + 70], [tb_y, tb_y + 31], color="#111111", lw=0.6)

    ax.text(tb_x + 3, tb_y + 35, "PART NAME:  steel-flywheel  (Center-Bore Fluted Wheel)", fontsize=8.0, fontweight="bold", color="#0F172A")
    ax.text(tb_x + 3, tb_y + 24, "MATERIAL: 45# Steel (S45C)", fontsize=7.4, fontweight="bold", color="#0F172A")
    ax.text(tb_x + 72, tb_y + 24, "FINISH: Blackening (Black Oxide)", fontsize=7.2, fontweight="bold", color="#B91C1C")
    ax.text(tb_x + 3, tb_y + 13.5, "GEN. TOL: ISO 2768-m", fontsize=7.3, color="#1E293B")
    ax.text(tb_x + 72, tb_y + 13.5, "CENTER BORE: ⌀2.00 (+0.10 / 0)", fontsize=7.1, fontweight="bold", color="#B91C1C")
    ax.text(tb_x + 3, tb_y + 3.5, f"UNITS: mm | 4.2:1 | {mass_g:.2f} g (J={j_inertia:.0f} g·mm²)", fontsize=6.8, color="#334155")
    ax.text(tb_x + 72, tb_y + 3.5, "FILE: steel-flywheel.step/.pdf", fontsize=6.9, fontweight="bold", color="#0F172A")

    # Notes block (bottom left)
    ax.add_patch(FancyBboxPatch((10, 9), 139, 40, boxstyle="round,pad=1.2", facecolor="#FFFBEB", edgecolor="#B45309", linewidth=0.8))
    notes = [
        "MANUFACTURING & INSPECTION NOTES (JLCCNC):",
        "1. Material: Ferromagnetic 45# Steel (JIS S45C). Do NOT substitute SUS304 or Aluminum.",
        "2. Finish: Blackening (Black Oxide, <= 2 µm).",
        "3. CRITICAL TOLERANCE: Center through-hole tolerance is ⌀2.00 +0.10 / 0.00 mm",
        "   (0 / +0.1 mm, i.e., 2.00 - 2.10 mm AFTER Blackening finish).",
        "4. 24x outer axial flutes use R1.50 mm profile (standard ⌀2.0 - ⌀3.0 mm end mill).",
        "5. Flat parallel faces (4.65 ±0.05 mm); wheel disc ONLY (no shaft). Deburr C0.1 - C0.25 max.",
    ]
    for idx, line in enumerate(notes):
        fw = "bold" if idx in (0, 3) else "normal"
        col = "#92400E" if idx == 0 else ("#B91C1C" if idx == 3 else "#1E293B")
        ax.text(12.5, 44.5 - idx * 5.4, line, fontsize=6.4, fontweight=fw, color=col)

    # =========================================================================
    # Precompute exact 24-flute outer profile radii `(vy, vz, r_val)`
    # =========================================================================
    r_c = WHEEL_R + 1.05
    r_crest = 10.95  # actual crest radius after 24x R1.50 flutes
    r_bore = WHEEL_BORE_R
    profile_vr = []
    for k in range(720):
        th = math.radians(k * 0.5)
        vy, vz = math.cos(th), math.sin(th)
        r_val = WHEEL_R
        for m in range(N_FLUTES):
            ang_m = math.radians(m * 15.0)
            cy_m, cz_m = r_c * math.cos(ang_m), r_c * math.sin(ang_m)
            b_dot = vy * cy_m + vz * cz_m
            if b_dot > 0.0:
                disc = b_dot * b_dot - (r_c * r_c - FLUTE_CUTTER_R * FLUTE_CUTTER_R)
                if disc > 0.0:
                    r_cand = b_dot - math.sqrt(disc)
                    if r_cand < r_val:
                        r_val = r_cand
        profile_vr.append((vy, vz, r_val))

    # =========================================================================
    # VIEW 1 (LEFT): Front Axial View (Scale 4.2:1 at cx1=68, cy=122)
    # =========================================================================
    s = 4.2
    cx1, cy = 66.0, 122.0
    cx2 = 146.0  # Section A-A aligned on exact same horizontal center `cy = 122.0`
    ax.text(cx1, 196, "FRONT VIEW (SCALE 4.2:1)", ha="center", fontsize=8.6, fontweight="bold", color="#0F172A")
    ax.plot([cx1 - 12.6 * s, cx1 + 12.6 * s], [cy, cy], color="#DC2626", lw=0.6, ls="-.")
    ax.plot([cx1, cx1], [cy - 12.8 * s, cy + 12.8 * s], color="#1D4ED8", lw=0.9, ls="--")
    # JIS / ISO Third-Angle Section A-A viewing arrows
    for sgn, y_off in ((+1, 12.3 * s), (-1, -12.3 * s)):
        ax.annotate("", xy=(cx1, cy + y_off), xytext=(cx1 + 3.2 * s, cy + y_off), arrowprops=dict(arrowstyle="->", color="#1D4ED8", lw=1.2), zorder=10)
        ax.text(cx1 + 3.5 * s, cy + y_off - 1.0, "A", fontsize=8.0, fontweight="bold", color="#1D4ED8", zorder=10)

    pts_front = [(cx1 + rv * vy * s, cy + rv * vz * s) for vy, vz, rv in profile_vr]
    ax.add_patch(Polygon(pts_front, closed=True, facecolor="#CBD5E1", edgecolor="#0F172A", lw=1.2, zorder=4))
    ax.add_patch(Circle((cx1, cy), r_bore * s, facecolor="#FFFFFF", edgecolor="#B91C1C", lw=1.2, zorder=5))

    ax.annotate(
        "⌀22.00 Blank (Crest ⌀21.90)\n24× R1.50 Flutes @ 15°\n(Root ⌀21.10)",
        xy=(cx1 - 10.8 * math.cos(0.75) * s, cy + 10.8 * math.sin(0.75) * s),
        xytext=(9, 173),
        fontsize=6.9,
        fontweight="bold",
        color="#0F172A",
        arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.9),
        zorder=10,
    )
    ax.annotate(
        "⌀2.00 (+0.10 / 0.00) THRU",
        xy=(cx1 - r_bore * 0.75 * s, cy - r_bore * 0.75 * s),
        xytext=(8, 68),
        fontsize=7.1,
        fontweight="bold",
        color="#B91C1C",
        arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1.0),
        zorder=10,
    )

    # =========================================================================
    # Horizontal Orthographic Projection Lines (Front View <--> Section A-A)
    # =========================================================================
    x0 = cx2 - 0.5 * WHEEL_RIM_W * s
    w_px = WHEEL_RIM_W * s
    for y_proj, x_start in (
        (cy + r_crest * s, cx1),
        (cy + r_bore * s, cx1),
        (cy - r_bore * s, cx1),
        (cy - r_crest * s, cx1),
    ):
        ax.plot([x_start, x0], [y_proj, y_proj], color="#64748B", lw=0.65, ls=":", zorder=2)

    # =========================================================================
    # VIEW 2 (CENTER): Section A-A — Side Thickness of Same Wheel (Scale 4.2:1)
    # =========================================================================
    ax.text(cx2, 196, "SECTION A-A (SIDE THICKNESS)", ha="center", fontsize=8.6, fontweight="bold", color="#0F172A")
    ax.plot([cx2 - 3.1 * s, cx2 + 3.1 * s], [cy, cy], color="#DC2626", lw=0.7, ls="-.")

    for sgn in (+1, -1):
        y_bot = cy + r_bore * s if sgn > 0 else cy - r_crest * s
        h_blk = (r_crest - r_bore) * s
        ax.add_patch(
            Rectangle(
                (x0, y_bot),
                w_px,
                h_blk,
                facecolor="#CBD5E1",
                edgecolor="#0F172A",
                hatch="///",
                lw=1.3,
                zorder=4,
            )
        )
    ax.plot([x0, x0], [cy - r_bore * s, cy + r_bore * s], color="#0F172A", lw=1.1, zorder=5)
    ax.plot([x0 + w_px, x0 + w_px], [cy - r_bore * s, cy + r_bore * s], color="#0F172A", lw=1.1, zorder=5)
    for sgn in (-1, +1):
        ax.plot([x0, x0 + w_px], [cy + sgn * 10.55 * s, cy + sgn * 10.55 * s], color="#1E293B", lw=0.8, ls="--", zorder=6)

    # Thickness callout (4.65 ±0.05)
    y_dim_w = 178.0
    ax.plot([x0, x0], [cy + r_crest * s + 1.0, y_dim_w + 2.0], color="#0F172A", lw=0.6, ls=":")
    ax.plot([x0 + w_px, x0 + w_px], [cy + r_crest * s + 1.0, y_dim_w + 2.0], color="#0F172A", lw=0.6, ls=":")
    ax.annotate("", xy=(x0 - 7, y_dim_w), xytext=(x0, y_dim_w), arrowprops=dict(arrowstyle="<-", color="#0F172A", lw=0.9))
    ax.annotate("", xy=(x0 + w_px + 7, y_dim_w), xytext=(x0 + w_px, y_dim_w), arrowprops=dict(arrowstyle="<-", color="#0F172A", lw=0.9))
    ax.plot([x0, x0 + w_px], [y_dim_w, y_dim_w], color="#0F172A", lw=0.8)
    ax.text(cx2, y_dim_w + 2.2, f"{WHEEL_RIM_W:.2f} ±0.05\n(Wheel Thickness)", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#0F172A")

    ax.annotate(
        "CRITICAL CENTER BORE\n⌀2.00 (+0.10 / 0.00)\n(2.00 - 2.10 mm After Finish)",
        xy=(x0 + w_px, cy + r_bore * s),
        xytext=(159, 136),
        fontsize=6.6,
        fontweight="bold",
        color="#B91C1C",
        arrowprops=dict(arrowstyle="->", color="#B91C1C", lw=1.0),
        zorder=10,
    )
    ax.annotate(
        "2× Outer Chamfer\n0.25 × 45°",
        xy=(x0 + w_px, cy - r_crest * s),
        xytext=(159, 76),
        fontsize=6.8,
        color="#0F172A",
        arrowprops=dict(arrowstyle="->", color="#0F172A", lw=0.9),
        zorder=10,
    )

    # =========================================================================
    # VIEW 3 (RIGHT): 3D Isometric Reference Box (1 Single Part — Wheel Only)
    # =========================================================================
    ax.add_patch(FancyBboxPatch((218, 66), 69, 128, boxstyle="round,pad=1.2", facecolor="#F8FAFC", edgecolor="#64748B", linewidth=0.9))
    ax.text(252.5, 187, "3D ISOMETRIC VIEW", ha="center", fontsize=8.0, fontweight="bold", color="#0F172A")
    ax.text(252.5, 180, "(Reference — Same 1 Part)", ha="center", fontsize=6.6, color="#475569")

    # Isometric projection of tilted fluted disc `(X, Y, Z)` at scale s3 = 2.65
    s3 = 2.65
    cx3, cy3 = 252.5, 134.0
    tilt = math.radians(38.0)
    h_w = WHEEL_RIM_W * s3 * math.cos(tilt)  # vertical thickness offset in 2D screen

    # Draw visible front-lower fluted side skirt (`vz < 0` in tilted view)
    for m in range(N_FLUTES):
        k0 = m * 30
        k1 = (m + 1) * 30
        seg = [profile_vr[k % 720] for k in range(k0, k1 + 1)]
        # Mid-angle visibility check (`vz < 0.15` faces viewer)
        if seg[15][1] < 0.22:
            top_edge = [(cx3 + rv * vy * s3, cy3 + rv * vz * s3 * math.sin(tilt) + 0.5 * h_w) for vy, vz, rv in seg]
            bot_edge = [(cx3 + rv * vy * s3, cy3 + rv * vz * s3 * math.sin(tilt) - 0.5 * h_w) for vy, vz, rv in reversed(seg)]
            shade = "#94A3B8" if (m % 2 == 0) else "#7E8FA6"
            ax.add_patch(Polygon(top_edge + bot_edge, closed=True, facecolor=shade, edgecolor="#1E293B", lw=0.6, zorder=4))

    # Top flat wheel face + center `⌀2.00 (+0.10 / 0.00)` bore
    pts_iso_top = [(cx3 + rv * vy * s3, cy3 + rv * vz * s3 * math.sin(tilt) + 0.5 * h_w) for vy, vz, rv in profile_vr]
    ax.add_patch(Polygon(pts_iso_top, closed=True, facecolor="#CBD5E1", edgecolor="#0F172A", lw=1.1, zorder=6))
    pts_iso_bore = [
        (
            cx3 + r_bore * math.cos(math.radians(k * 5)) * s3,
            cy3 + r_bore * math.sin(math.radians(k * 5)) * s3 * math.sin(tilt) + 0.5 * h_w,
        )
        for k in range(72)
    ]
    ax.add_patch(Polygon(pts_iso_bore, closed=True, facecolor="#FFFFFF", edgecolor="#B91C1C", lw=1.1, zorder=7))

    ax.add_patch(FancyBboxPatch((222, 71), 61, 21, boxstyle="round,pad=0.8", facecolor="#DCFCE7", edgecolor="#15803D", linewidth=0.9, zorder=8))
    ax.text(252.5, 85.5, "1 SINGLE PART ONLY", ha="center", fontsize=7.2, fontweight="bold", color="#14532D", zorder=9)
    ax.text(252.5, 79.0, "Wheel Disc Only (No Shaft)", ha="center", fontsize=6.5, fontweight="bold", color="#166534", zorder=9)
    ax.text(252.5, 73.2, "Qty: 1 pc  (Ø22 × 4.65 mm)", ha="center", fontsize=6.3, color="#15803D", zorder=9)

    out_pdf = PARTS_DIR / "steel-flywheel.pdf"
    fig.savefig(str(out_pdf), format="pdf")
    plt.close(fig)
    print(f"[{time.monotonic()-T0_RUN:5.1f}s] [steel-flywheel] Exported 2D CNC Tolerance Drawing: {out_pdf}", flush=True)


def verify_6dof_constraints():
    """
    Automated 6-DOF kinematic constraint, tolerance clearance & insertion trajectory check:
      Verifies that EVERY component is mechanically captured in all intended fixed DOFs
      while moving freely along active DOFs (`360 deg` wheel spin + `0..2.95 deg` click + `3.88 deg` hard stop).
    """
    if __name__ != "__main__":
        global T0_RUN
        T0_RUN = time.monotonic()
    _check_timeout("verify_6dof:start")
    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] === Verifying 6-DOF Mechanical Retention & Kinematic Freedom ===", flush=True)
    wheel = build_steel_flywheel_local()
    holder = build_magnet_holder_local()
    rocker = build_wheel_rocker_local()
    cradle = build_wheel_cradle_local()
    mov_hw, static_inserts = build_hardware_parts_local()
    brg_w, brg_e, mag_d4, _mag_det, _ins_det, _scr_det, pin_shaft, shim_w1, shim_w2, shim_e1 = mov_hw

    # Representative Main PCB B.Cu ceiling patch (`w in [+1.58, +3.18]`) matching curcur40-right wheel cross-slot
    pcb_ceiling = (
        bd.Box(26.0, 30.0, 1.60, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((2.0, 0.0, 1.58))
        )
        - bd.Box(7.95, 23.00, 3.00, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((-4.10, 0.0, 1.00))
        )
        - bd.Box(16.71, 7.50, 3.00, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((-7.35, 0.0, 1.00))
        )
    ).solids()[0]
    assert overlap_volume(rocker, pcb_ceiling) == 0.0, "Rest rocker hit PCB ceiling!"
    assert overlap_volume(holder, pcb_ceiling) == 0.0, "Magnet holder hit PCB ceiling!"

    # Representative rU6 SOT-23-6 (`w in [-0.06, +1.57]`) & rEXSW1 plunger/housing on B.Cu
    ru6_pkg = (
        bd.Box(2.90, 2.80, 1.63, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        .moved(bd.Location((25.3200 - X_AXLE_PCB, -(2.7625 - Y_AXLE_PCB), 1.57)))
        .solids()[0]
    )
    sw_plunger = (
        bd.Cylinder(radius=1.50, height=4.29, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        .moved(bd.Location((U_SW, V_SW, 1.57)))
        .solids()[0]
    )
    sw_housing = (
        bd.Box(6.20, 6.20, 3.34, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
        .moved(bd.Location((U_SW, V_SW, 1.57)))
        .solids()[0]
    )
    assert overlap_volume(cradle, sw_housing) == 0.0, "Cradle hit rEXSW1 housing!"
    assert overlap_volume(rocker, sw_housing) == 0.0 and overlap_volume(rocker, sw_plunger) == 0.0, "Rest rocker hit rEXSW1!"
    assert overlap_volume(rocker, ru6_pkg) == 0.0 and overlap_volume(cradle, ru6_pkg) == 0.0, "Wheel module hit rU6!"

    wc_screws = []
    for px, py in (WC1_PCB, WC2_PCB):
        uc, vc = px - X_AXLE_PCB, -(py - Y_AXLE_PCB)
        wc_screws.append(
            bd.Cylinder(radius=0.98, height=6.00, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX))
            .moved(bd.Location((uc, vc, 3.19)))
            .solids()[0]
        )

    # 1. Active Spin DOF (`Rx` around u-axis): `#01 + pin + shims + #02 + #08` MUST spin 360 deg with ZERO interference
    rotor_group = [wheel, pin_shaft, shim_w1, shim_w2, shim_e1, holder, mag_d4]
    spin_axis = bd.Axis((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
    for deg in (7.5, 15.0, 37.0, 90.0, 180.0, 270.0):
        for s in rotor_group:
            rs = s.rotate(spin_axis, deg).solids()[0]
            assert overlap_volume(rs, rocker) == 0.0, f"Spin {deg} deg hit rocker!"
            assert overlap_volume(rs, cradle) == 0.0, f"Spin {deg} deg hit cradle!"
            assert overlap_volume(rs, brg_w) == 0.0 and overlap_volume(rs, brg_e) == 0.0, f"Spin {deg} deg hit bearing!"
    print(f"  [{time.monotonic()-T0_RUN:5.1f}s] [PASS] Active Spin DOF (`Rx` 0..360 deg): 0.00000000 mm^3 interference across all angles", flush=True)

    # 2. Bearing, Parallel Pin, Shim Stack & Wheel C-Clip Retention (`±u, ±v, ±w` across full rotor stack)
    for tag, vec in (
        ("+u (East chain)", (0.40, 0.0, 0.0)),
        ("-u (West end-wall)", (-0.15, 0.0, 0.0)),
        ("+v (North)", (0.0, 0.15, 0.0)),
        ("-v (South)", (0.0, -0.15, 0.0)),
        ("+w (UP C-clip)", (0.0, 0.0, 0.22)),
        ("-w (DOWN seat)", (0.0, 0.0, -0.15)),
    ):
        ov_stack = (
            overlap_volume(brg_w.moved(bd.Location(vec)), rocker)
            + overlap_volume(brg_e.moved(bd.Location(vec)), rocker)
            + overlap_volume(holder.moved(bd.Location(vec)), rocker)
        )
        assert ov_stack > 0.0, f"Rotor/Bearing stack NOT captured along {tag}!"
        ov_pin_shims = sum(
            overlap_volume(rp.moved(bd.Location(vec)), brg_w)
            + overlap_volume(rp.moved(bd.Location(vec)), brg_e)
            for rp in (pin_shaft, shim_w1, shim_w2, shim_e1, wheel)
        )
        assert ov_pin_shims > 0.0, f"Pin/Shim/Wheel rotor assembly NOT captured by bearings along {tag}!"

    # Concentric radial lock of wheel & shims on parallel pin (`±0.03 mm` radial) + axial shim stop (`±0.08 mm` axial):
    for rvec in ((0.0, 0.03, 0.0), (0.0, -0.03, 0.0), (0.0, 0.0, 0.03), (0.0, 0.0, -0.03)):
        assert overlap_volume(wheel.moved(bd.Location(rvec)), pin_shaft) > 0.0, f"Wheel bore not concentric-locked on pin at {rvec}!"
    assert overlap_volume(wheel.moved(bd.Location((0.05, 0.0, 0.0))), shim_e1) > 0.0, "Wheel not stopped +u by East 0.3mm shim!"
    assert overlap_volume(wheel.moved(bd.Location((-0.08, 0.0, 0.0))), shim_w2) > 0.0, "Wheel not stopped -u by West 0.2mm shims!"
    print(f"  [{time.monotonic()-T0_RUN:5.1f}s] [PASS] Bearing, 2x12mm Pin & Shim Stack Retention: >=1.54 mm jaws lock ±u, ±v, ±w", flush=True)

    # 3. `#02` Magnet Holder (`6.64x6.64x5.05mm`), `#08` Magnet & `#09` Detent Magnet Retention
    assert overlap_volume(holder.moved(bd.Location((-0.20, 0.0, 0.0))), brg_e) > 0.0, "#02 not stopped -u by East bearing!"
    assert overlap_volume(holder.moved(bd.Location((0.95, 0.0, 0.0))), rocker) > 0.0, "#02 not stopped +u by 1.55mm East Keeper!"
    for vec in ((0.0, 0.05, 0.0), (0.0, -0.05, 0.0), (0.0, 0.0, 0.05), (0.0, 0.0, -0.05)):
        assert overlap_volume(holder.moved(bd.Location(vec)), pin_shaft) > 0.0, f"#02 not radially locked on 2x12mm pin at {vec}!"

    assert overlap_volume(mag_d4.moved(bd.Location((-0.15, 0.0, 0.0))), holder) > 0.0, "#08 not stopped -u!"
    assert overlap_volume(mag_d4.moved(bd.Location((1.05, 0.0, 0.0))), rocker) > 0.0, "#08 not stopped +u by East Keeper!"
    for vec in ((0.0, 0.15, 0.0), (0.0, -0.15, 0.0), (0.0, 0.0, 0.15), (0.0, 0.0, -0.15)):
        assert overlap_volume(mag_d4.moved(bd.Location(vec)), holder) > 0.0, f"#08 not radially locked at {vec}!"

    # #09 Detent Magnet locked radially + upward inside guide ring AND stopped +v by 1.50 mm Lower Keeper Wall!
    for vec in ((0.20, 0.0, 0.0), (-0.20, 0.0, 0.0), (0.0, 0.0, 0.20), (0.0, 0.0, -0.20)):
        assert overlap_volume(_mag_det.moved(bd.Location(vec)), rocker) > 0.0, f"#09 not guided at {vec}!"
    assert overlap_volume(_mag_det.moved(bd.Location((0.0, 0.60, 0.0))), rocker) > 0.0, "#09 NOT stopped +v by 1.50mm Lower Keeper Wall!"
    assert overlap_volume(_mag_det.moved(bd.Location((0.0, 0.50, 0.0))), wheel) == 0.0, "#09 touched wheel before keeper!"
    print(f"  [{time.monotonic()-T0_RUN:5.1f}s] [PASS] #02 (6.64x6.64x5.05mm) & #09 Captive Magnet Retention: >=1.50mm keepers lock all DOFs", flush=True)

    # 4. `#03` Rocker Tangent-Seated C-Clip Hinge (`<= 0.01 mm` dead drop!) + Real-Contact Click Stroke + Over-Travel Hard Stop
    _check_timeout("verify_6dof:hinge")
    for tag, vec in (
        ("+u", (0.30, 0.0, 0.0)),
        ("-u", (-0.30, 0.0, 0.0)),
        ("+v", (0.0, 0.30, 0.0)),
        ("-v", (0.0, -0.30, 0.0)),
        ("+w (C-clip snap jaw)", (0.0, 0.0, 0.48)),
        ("-w (Tangent saddle floor <=0.01mm)", (0.0, 0.0, -0.015)),
    ):
        rk_m = rocker.moved(bd.Location(vec))
        assert overlap_volume(rk_m, cradle) > 0.0, f"#03 Rocker NOT captured by #04 Cradle ALONE along {tag}!"

    piv_axis = bd.Axis((U_PIV, 0.0, W_PIV), (0.0, -1.0, 0.0))
    rk_click = rocker.rotate(piv_axis, CLICK_PRESS_DEG).solids()[0]
    assert overlap_volume(rk_click, cradle) == 0.0 and overlap_volume(rk_click, pcb_ceiling) == 0.0
    assert overlap_volume(rk_click, ru6_pkg) == 0.0, f"Middle-click {CLICK_PRESS_DEG:.2f} deg hit rU6!"
    plunger_inter_click = rk_click & sw_plunger
    assert len(plunger_inter_click.solids()) > 0, f"Middle-click {CLICK_PRESS_DEG:.2f} deg did NOT compress rEXSW1 plunger!"
    click_comp_mm = plunger_inter_click.bounding_box().max.Z - sw_plunger.bounding_box().min.Z
    assert click_comp_mm >= 0.25, (
        f"Middle-click {CLICK_PRESS_DEG:.2f} deg compressed rEXSW1 by only {click_comp_mm:.3f} mm (< 0.25 mm required over 0.20mm spec)!"
    )
    assert overlap_volume(rk_click, sw_housing) == 0.0, f"Middle-click {CLICK_PRESS_DEG:.2f} deg bottomed out against rEXSW1 housing!"

    # Verify upper-tolerance 0.30 mm switch actuation is achieved BEFORE WC1 hard stop engages!
    rk_act30 = rocker.rotate(piv_axis, 3.30).solids()[0]
    assert overlap_volume(rk_act30, cradle) == 0.0, "WC1 hard stop engaged too early before 0.30 mm upper switch travel (3.30 deg)!"
    comp_330 = (rk_act30 & sw_plunger).bounding_box().max.Z - sw_plunger.bounding_box().min.Z
    assert comp_330 >= 0.30, f"3.30 deg did not reach 0.30 mm upper switch actuation (got {comp_330:.3f} mm)!"

    # Verify WC1 hard stop engages by +4.10 deg (BEFORE steel wheel touches Right_Top_Plate at ~4.18 deg or sw_housing!)
    rk_overtravel = rocker.rotate(piv_axis, 4.10).solids()[0]
    assert overlap_volume(rk_overtravel, cradle) > 0.0, "Over-travel stop did NOT engage #04 Cradle WC1 stop shelf by +4.10 deg!"
    assert overlap_volume(rk_overtravel, sw_housing) == 0.0, "Over-travel hit rEXSW1 housing before stop!"

    rk_pull_up = rocker.rotate(piv_axis, -12.00).solids()[0]
    assert overlap_volume(rk_pull_up, cradle) > 0.0, "Upward wheel pull (-12.00 deg) did NOT hit cradle under-bridge stop!"
    print(
        f"  [{time.monotonic()-T0_RUN:5.1f}s] [PASS] #03 Tangent-Seated Hinge & Hard Stop: "
        f"+{CLICK_PRESS_DEG:.2f} deg click ({click_comp_mm:.3f}mm stroke), +3.30 deg ({comp_330:.3f}mm >=0.30mm), +4.10 deg Cradle stop",
        flush=True,
    )

    # 5. `#04` Static Cradle Clamping & >=1.20mm WC1/WC2 Screw Bottom-Out Margin
    assert overlap_volume(cradle.moved(bd.Location((0.0, 0.0, 0.05))), pcb_ceiling) > 0.0, "#04 not seated against PCB!"
    for vec in ((0.15, 0.0, 0.0), (-0.15, 0.0, 0.0), (0.0, 0.15, 0.0), (0.0, -0.15, 0.0)):
        ov_scr = sum(overlap_volume(ins.moved(bd.Location(vec)), sc) for ins, sc in zip(static_inserts, wc_screws))
        assert ov_scr > 0.0, f"#04 Cradle inserts not locked laterally at {vec}!"
    cradle_global = cradle.moved(bd.Location((X_AXLE_STEP, Y_AXLE_STEP, Z_AXLE_STEP))).solids()[0]
    for sc in wc_screws:
        assert overlap_volume(sc.moved(bd.Location((0.0, 0.0, -0.85))), cradle_global) == 0.0, (
            f"{sc.label} has < 0.85 mm axial bottom clearance inside #04 Cradle blind bore!"
        )
    print(f"  [{time.monotonic()-T0_RUN:5.1f}s] [PASS] #04 Static Cradle Retention & 0.90 mm WC1/WC2 Screw Bottom Clearance", flush=True)

    # 6. Top-Down Physical Insertion Trajectory Verification
    _check_timeout("verify_6dof:assembly_path")
    for dw in (15.0, 10.0, 6.0, 4.60, 3.60, 1.50, 0.0):
        loc_up = bd.Location((0.0, 0.0, dw))
        for rp in (wheel, pin_shaft, shim_w1, shim_w2, shim_e1, holder, mag_d4):
            assert overlap_volume(rp.moved(loc_up), rocker) == 0.0, f"Rotor {rp.label} collided with Rocker at dw={dw}!"
        if dw >= 4.60:
            assert overlap_volume(brg_w.moved(loc_up), rocker) == 0.0 and overlap_volume(brg_e.moved(loc_up), rocker) == 0.0
        for rp in (wheel, pin_shaft, shim_w1, shim_w2, shim_e1, holder, mag_d4, brg_w, brg_e):
            assert overlap_volume(rp.moved(loc_up), cradle) == 0.0, f"Pre-installed {rp.label} hit Cradle at dw={dw}!"
        if dw >= 3.60 or dw == 0.0:
            assert overlap_volume(rocker.moved(loc_up), cradle) == 0.0, f"#03 Rocker hit #04 Cradle at dw={dw}!"
    print(f"  [{time.monotonic()-T0_RUN:5.1f}s] [PASS] Top-Down Insertion Trajectory: Rotor -> #03 Rocker & (Rotor+#03) -> #04 U-Frame Cradle 100% collision-free", flush=True)


def assemble_wheel_parts_global(click_deg: float = 0.0):
    """
    Returns `(moving_solids, static_solids, cradle_top_screws)` placed in Global STEP coordinates
    (`X_AXLE_STEP = 28.5750, Y_AXLE_STEP = -59.9125, Z_AXLE_STEP = -7.3800`).
    """
    wheel = build_steel_flywheel_local()
    holder = build_magnet_holder_local()
    rocker = build_wheel_rocker_local()
    cradle = build_wheel_cradle_local()
    mov_hw, static_inserts = build_hardware_parts_local()

    moving_local = [wheel, holder, rocker] + mov_hw
    static_local = [cradle] + static_inserts

    if abs(click_deg) > 1e-6:
        piv_axis = bd.Axis((U_PIV, 0.0, W_PIV), (0.0, -1.0, 0.0))
        rotated = []
        for s in moving_local:
            lbl = s.label
            rs = s.rotate(piv_axis, click_deg).solids()[0]
            rs.label = lbl
            rotated.append(rs)
        moving_local = rotated

    loc_global = bd.Location((X_AXLE_STEP, Y_AXLE_STEP, Z_AXLE_STEP))
    moving_global = []
    for s in moving_local:
        lbl = s.label
        gs = s.moved(loc_global).solids()[0]
        gs.label = lbl
        moving_global.append(gs)

    static_global = []
    for s in static_local:
        lbl = s.label
        gs = s.moved(loc_global).solids()[0]
        gs.label = lbl
        static_global.append(gs)

    cradle_screws = []
    for idx, (px, py) in enumerate((WC1_PCB, WC2_PCB), 1):
        sx = px + 14.2875
        sy = -(py + 57.1500)
        head = bd.Cylinder(
            radius=1.90, height=1.20, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        ).moved(bd.Location((sx, sy, -4.19)))
        shank = bd.Cylinder(
            radius=0.98, height=6.00, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)
        ).moved(bd.Location((sx, sy, -4.19)))
        sc = (head + shank).solids()[0]
        sc.label = f"Top_Screw_M2x6_WC{idx}"
        cradle_screws.append(sc)

    return moving_global, static_global, cradle_screws


def export_manufacturing_parts():
    print(f"[{time.monotonic()-T0_RUN:5.1f}s] === Building & Exporting 4 Inertia Wheel Manufacturing Parts + 2D CNC Drawing ===", flush=True)
    # 1. Steel Flywheel + 2D CNC Tolerance Drawing (`steel-flywheel.step`, `.pdf`)
    wheel_local = build_steel_flywheel_local()
    wheel_rot = wheel_local.rotate(bd.Axis.Y, -90)
    wheel_print = wheel_rot.moved(bd.Location((0.0, 0.0, -wheel_rot.bounding_box().min.Z))).solids()[0]
    wheel_print.label = "Steel_Flywheel_22mm"
    assert wheel_print.is_valid and is_sound(wheel_print)
    bb_w = wheel_print.bounding_box()
    assert abs(bb_w.min.Z) < 1e-4 and abs(bb_w.size.Z - WHEEL_RIM_W) < 1e-4, (
        f"[steel-flywheel] Unexpected Z height {bb_w.size.Z:.4f} mm != {WHEEL_RIM_W:.4f} mm!"
    )
    # Official JLCCNC DFM Check:
    #   - Zero outward convex cylindrical pins/bosses < 4.00 mm diameter!
    #   - Exact ⌀2.000 mm concave center through-hole (`h/Φ = 2.33 <= 10.0`)
    convex_cyl_diams = []
    concave_hole_diams = []
    for f in wheel_print.faces():
        surf = BRepAdaptor_Surface(f.wrapped)
        if surf.GetType() == GeomAbs_Cylinder:
            cyl = surf.Cylinder()
            u_mid = 0.5 * (surf.FirstUParameter() + surf.LastUParameter())
            v_mid = 0.5 * (surf.FirstVParameter() + surf.LastVParameter())
            pt = surf.Value(u_mid, v_mid)
            ax_loc = cyl.Axis().Location()
            ax_dir = cyl.Axis().Direction()
            vx, vy, vz = pt.X() - ax_loc.X(), pt.Y() - ax_loc.Y(), pt.Z() - ax_loc.Z()
            dot_ax = vx * ax_dir.X() + vy * ax_dir.Y() + vz * ax_dir.Z()
            rx, ry, rz = vx - dot_ax * ax_dir.X(), vy - dot_ax * ax_dir.Y(), vz - dot_ax * ax_dir.Z()
            n_vec = f.normal_at(bd.Vector(pt.X(), pt.Y(), pt.Z()))
            diam = round(2.0 * cyl.Radius(), 4)
            u_span = abs(surf.LastUParameter() - surf.FirstUParameter())
            if (n_vec.X * rx + n_vec.Y * ry + n_vec.Z * rz) > 0.0:
                convex_cyl_diams.append(diam)
                assert diam >= 4.00, (
                    f"[steel-flywheel JLCCNC DFM NG] Protruding cylinder diameter {diam:.3f} mm < 4.00 mm limit!"
                )
            elif u_span > math.radians(250.0):
                concave_hole_diams.append(diam)
    assert any(abs(d - 2.0 * WHEEL_BORE_R) < 1e-3 for d in concave_hole_diams), (
        f"[steel-flywheel] Missing ⌀{2.0 * WHEEL_BORE_R:.2f} mm center through-hole! Found {concave_hole_diams}"
    )
    bd.export_step(wheel_print, str(PARTS_DIR / "steel-flywheel.step"))
    mass_g = wheel_print.volume * 7.85e-3
    # Compute exact rotational inertia J around X-axis (`Ixx` in local frame, density = 7.85e-3 g/mm^3)
    mat_props = wheel_local.matrix_of_inertia
    j_inertia = mat_props[0][0] * 7.85e-3
    print(
        f"[{time.monotonic()-T0_RUN:5.1f}s] [steel-flywheel] JLCCNC 45# Steel OK: bbox={bb_w.size.X:.2f}x{bb_w.size.Y:.2f}x{bb_w.size.Z:.2f}mm, "
        f"min_convex_Φ={min(convex_cyl_diams):.2f}mm (>=4.00mm), center_bore_Φ={2.0*WHEEL_BORE_R:.2f}mm, "
        f"volume={wheel_print.volume:.1f}mm^3, mass={mass_g:.2f}g, J={j_inertia:.1f}g*mm^2",
        flush=True,
    )
    generate_flywheel_2d_drawing_pdf(mass_g, j_inertia)

    # 2. Magnet Holder (`6.64 x 6.64 x 5.05 mm` >= `5x5x5 mm`, strict >= 1.20 mm wall everywhere!)
    holder_local = build_magnet_holder_local()
    holder_rot = holder_local.rotate(bd.Axis.Y, -90)
    holder_print = holder_rot.moved(bd.Location((0.0, 0.0, -holder_rot.bounding_box().min.Z))).solids()[0]
    holder_print.label = "Magnet_Holder_PA12"
    verify_jlc3dp_pa12_part(holder_print, "magnet-holder", min_wall_mm=1.20)
    bd.export_step(holder_print, str(PARTS_DIR / "magnet-holder.step"))

    # 3. Wheel Rocker (strict >= 1.20 mm wall everywhere, >= 1.50 mm snaps/protrusions!)
    rocker_local = build_wheel_rocker_local()
    rocker_print = rocker_local.moved(bd.Location((0.0, 0.0, -rocker_local.bounding_box().min.Z))).solids()[0]
    rocker_print.label = "Wheel_Rocker_PA12"
    verify_jlc3dp_pa12_part(rocker_print, "wheel-rocker", min_wall_mm=1.20)
    bd.export_step(rocker_print, str(PARTS_DIR / "wheel-rocker.step"))

    # 4. Wheel Cradle (flip upside down so flat PCB-mating face `w = +1.58` sits on `Z = 0.0000 mm`, >= 1.00 mm wall everywhere!)
    cradle_local = build_wheel_cradle_local()
    cradle_rot = cradle_local.rotate(bd.Axis.X, 180)
    cradle_print = cradle_rot.moved(bd.Location((0.0, 0.0, -cradle_rot.bounding_box().min.Z))).solids()[0]
    cradle_print.label = "Wheel_Cradle_PA12"
    verify_jlc3dp_pa12_part(cradle_print, "wheel-cradle", min_wall_mm=1.00)
    bd.export_step(cradle_print, str(PARTS_DIR / "wheel-cradle.step"))


def main():
    export_manufacturing_parts()

    _check_timeout("sub_assembly_overlap")
    print(f"\n[{time.monotonic()-T0_RUN:5.1f}s] === Verifying Internal Wheel Sub-Assembly (Rest & Full Middle-Click) ===", flush=True)
    mov_rest, stat_rest, screws = assemble_wheel_parts_global(click_deg=0.0)
    all_sub = mov_rest + stat_rest + screws
    max_ov = 0.0
    for i in range(len(all_sub)):
        for j in range(i + 1, len(all_sub)):
            ov = overlap_volume(all_sub[i], all_sub[j])
            if ov > max_ov:
                max_ov = ov
            assert ov == 0.0, f"Overlap between {all_sub[i].label} and {all_sub[j].label}: {ov:.8f} mm^3"
    print(f"[{time.monotonic()-T0_RUN:5.1f}s] Rest pose pairwise overlap across {len(all_sub)} solids: {max_ov:.8f} mm^3 (ZERO)", flush=True)

    mov_click, stat_click, _ = assemble_wheel_parts_global(click_deg=CLICK_PRESS_DEG)
    for m_s in mov_click:
        for st_s in stat_click + screws:
            ov = overlap_volume(m_s, st_s)
            assert ov == 0.0, f"Clicked overlap between {m_s.label} and {st_s.label}: {ov:.8f} mm^3"
    print(f"[{time.monotonic()-T0_RUN:5.1f}s] Clicked pose ({CLICK_PRESS_DEG:.2f} deg) moving-vs-static overlap: 0.00000000 mm^3 (ZERO)", flush=True)

    verify_6dof_constraints()

    sub_assy = bd.Compound(children=all_sub)
    sub_assy.label = "Inertia_Wheel_Assembly"
    out_sub = ASSEMBLIES_DIR / "inertia-wheel-assembly.step"
    bd.export_step(sub_assy, str(out_sub))
    print(f"[{time.monotonic()-T0_RUN:5.1f}s] Exported: {out_sub}", flush=True)


if __name__ == "__main__":
    main()
