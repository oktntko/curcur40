# -*- coding: utf-8 -*-
"""
Generate trackball-cup.step and trackball-cup.stl for curcur40.
Strictly adheres to docs/case_spec.md Section 4 (Trackball & Optics).
"""
import math
import time
from pathlib import Path
from cadgen import build123d as bd
from cadgen.geometry import is_sound
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.TopAbs import TopAbs_REVERSED

WORKSPACE = Path(__file__).resolve().parent.parent
CASES_DIR = WORKSPACE / "cases"
ASSEMBLIES_DIR = CASES_DIR / "assemblies"
CASES_DIR.mkdir(parents=True, exist_ok=True)

BALL_CONFIGS = {
    25: {
        "ball_radius": 12.50,
        "r_outer": 14.00,
        "r_inner": 12.95,        # Ø 25.90 mm inner bowl (+0.45 mm uniform radial ball gap; 1.05 mm claw wall >= 0.80 mm)
        "r_claw_outer": 14.00,
        "z_rim": 14.00,
        "z_ball_center": 18.30,
        "z_claw_top": 22.80,
        "w_claw": 4.50,
        "th_claw": 2.40,
        "claw_z_start": 13.00,
        "cone_z_bot": 22.15,
        "cone_r_bot": 11.95,
        "cone_r_at_top": 13.30,  # Preserves Ø 24.60 mm snap throat (-0.40 mm retention) & 0.700 mm tip
        "cone_height": 1.00,
        "r_orbit": 13.50,
        "pocket_seat_r": 0.80,       # Ø 1.60 mm self-centering seat ring (contacts Ø 2.00 mm ball at s = +0.6000 mm)
        "pocket_seat_s": 0.60,       # sqrt(1.00^2 - 0.80^2) = 0.6000 mm exact Pythagoras seat plane
        "pocket_funnel_slope": 0.78, # 37.95 deg conical funnel (tangent to Ø2.00 ball is 36.87 deg -> zero-resistance self-centering!)
        "pocket_ring_len": 0.85,     # 0.85 mm seat ring thickness (>= 0.80 mm JLC3DP)
        "pocket_cb_r": 1.62,         # Ø 3.24 mm wide rear counterbore (0.45 mm to back of ball; >=0.82 mm wall to outer edge)
        "pocket_cb_horizontal": False,
        "use_annular_flex_groove": False,
        "group_d_z": (21.0, 22.9),
        "group_d_d": (0.690, 0.710),
        "cup_step_name": "trackball-cup.step",
        "assy_step_name": "trackball-cup-with-ball.step",
        "ball_label": "Trackball_25mm",
    },
    19: {
        "ball_radius": 9.50,
        "r_outer": 14.00,        # Drop-in compatible with existing 25mm Ø 28.625 mm Top Plate & 23.00 mm Case!
        "r_inner": 9.95,         # Ø 19.90 mm inner bowl (+0.45 mm uniform radial ball gap; 1.05 mm claw wall >= 0.80 mm)
        "r_claw_outer": 11.00,   # Slim Ø 22.00 mm inner claw ring inside Ø 28.00 mm flush outer skirt
        "z_rim": 14.00,          # Outer skirt rim flush with Top Plate Z = -2.00 mm (Sensor PCB F.Cu = -16.00 mm)
        "z_ball_center": 15.30,  # 5.80 (nav surface) + 9.50 (ball radius) -> Global Z = -0.70 mm, top +8.80 mm (+5.20 mm over Choc)
        "z_claw_top": 19.30,     # +4.00 mm above equator; Ø 18.60 mm snap throat (-0.40 mm retention)
        "w_claw": 4.00,
        "th_claw": 2.40,
        "claw_z_start": 10.30,
        "cone_z_bot": 18.65,
        "cone_r_bot": 8.95,
        "cone_r_at_top": 10.30,  # Preserves Ø 18.60 mm snap throat & 0.700 mm tip
        "cone_height": 1.00,
        "r_orbit": 10.50,        # 9.50 + 1.00 (Ø 2.00 mm ceramic bearing ball, 55.0 deg anti-ride-up)
        "pocket_seat_r": 0.80,       # Ø 1.60 mm self-centering seat ring (contacts Ø 2.00 mm ball at s = +0.6000 mm)
        "pocket_seat_s": 0.60,
        "pocket_funnel_slope": 0.78, # 37.95 deg conical funnel -> zero-resistance drop-in & self-centering
        "pocket_ring_len": 1.90,     # 1.90 mm seat ring (h/Φ=1.19<=3.0) into horizontal Ø 4.00 mm side access port
        "pocket_cb_r": 2.00,         # Ø 4.00 mm horizontal side port (>= 0.99 mm above lens ceiling, 0.838 mm ring step >= 0.80 mm)
        "pocket_cb_horizontal": True,
        "use_annular_flex_groove": True,  # 1.60 mm annular flex moat (R=11.00..12.60, Z=12.10..14.00) preserves 7.2 mm claw spring length
        "groove_r_in": 11.00,
        "groove_r_out": 12.60,   # 1.40 mm outer skirt wall (>= 0.80 mm JLC3DP)
        "groove_z_bot": 12.10,   # >= 1.10 mm wall above 55 deg conical drop-in funnels
        "group_d_z": (17.5, 19.5),
        "group_d_d": (0.680, 0.720),
        "cup_step_name": "trackball-cup-19mm.step",
        "assy_step_name": "trackball-cup-19mm-with-ball.step",
        "ball_label": "Trackball_19mm",
    },
}


def build_trackball_cup(ball_mm: int = 25) -> bd.Solid:
    """
    Parametric CAD model for curcur40 Trackball Cup (25mm or drop-in 19mm ball).
    Maintains exact 2.4000 mm optical distance (Navigation Surface Z_rel = +5.80 mm),
    55.0 deg anti-ride-up ceramic bearing balls (90/210/330 deg), and 4x TB1..TB4 mounting ears.
    Both 25mm and 19mm cups share identical Ø 28.00 mm outer body & Z_rim = 14.00 mm for drop-in swap
    inside the standard v3 23.00 mm case and Ø 28.625 mm top plate.
    """
    cfg = BALL_CONFIGS[ball_mm]
    z_base = 0.00
    z_ear = 2.00
    z_rim = cfg["z_rim"]
    z_claw_top = cfg["z_claw_top"]
    r_outer = cfg["r_outer"]
    r_inner = cfg["r_inner"]
    r_claw_outer = cfg["r_claw_outer"]
    z_ball_center = cfg["z_ball_center"]
    w_claw = cfg["w_claw"]
    th_claw = cfg["th_claw"]
    claw_z_start = cfg["claw_z_start"]

    # 1. Main cylindrical body (clean uniform Ø 28.00 mm circular rim flush with Top Plate Z = -2.00 mm)
    cup = bd.Cylinder(
        radius=r_outer,
        height=z_rim - z_base,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).moved(bd.Location((0, 0, z_base)))

    # 1b. For drop-in 19mm cup, cut annular flex groove (R=11.00..12.60, Z=11.30..14.00) and recess
    #     inner rim to Z=11.30 so the 3 claws retain ~7.0 mm flex length & easy thumb access
    if cfg["use_annular_flex_groove"]:
        recess = bd.Cylinder(
            radius=cfg["groove_r_out"],
            height=(z_rim + 1.0) - cfg["groove_z_bot"],
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((0, 0, cfg["groove_z_bot"])))
        cup = cup - recess

    # 2. Add 4 mounting ears at (+/-12.00, +/-11.30 mm) with thickness = 2.00 mm
    ear_coords = [
        ( 12.00,  11.30),  # NE (#1)
        (-12.00,  11.30),  # NW (#2)
        (-12.00, -11.30),  # SW (#3)
        ( 12.00, -11.30),  # SE (#4)
    ]
    with bd.BuildPart() as ears_bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Circle(radius=r_outer)
            for sx, sy in ear_coords:
                with bd.Locations([(sx, sy)]):
                    bd.Circle(radius=3.00)
                with bd.Locations([(sx / 2, sy / 2)]):
                    ang = math.degrees(math.atan2(sy, sx))
                    bd.Rectangle(math.hypot(sx, sy), 6.00, rotation=ang)
        bd.extrude(amount=z_ear)
    cup = cup + ears_bp.part

    # 3. Add 3 SLIM claw pillars with CYLINDRICAL outer back face (North 90°, West 180°, East 0°)
    r_claw_mid = r_inner
    claw_angles = (90.0, 180.0, 0.0)
    claw_trim_cyl = bd.Cylinder(
        radius=r_claw_outer,
        height=z_claw_top - claw_z_start,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0, 0, claw_z_start)))

    for th_deg in claw_angles:
        th_rad = math.radians(th_deg)
        cx = r_claw_mid * math.cos(th_rad)
        cy = r_claw_mid * math.sin(th_rad)
        with bd.BuildPart() as claw_bp:
            with bd.BuildSketch(bd.Plane.XY.offset(claw_z_start)):
                with bd.Locations([(cx, cy)]):
                    bd.Rectangle(th_claw + 0.80, w_claw, rotation=th_deg)
            bd.extrude(amount=z_claw_top - claw_z_start)
        trimmed_claw = claw_bp.part.intersect(claw_trim_cyl)
        cup = cup + trimmed_claw

    # 4. Cut bottom LM19 lens pocket (Z = -0.50 to 4.85 mm, 2-Stage Design)
    # Perfectly accommodates the LM19 lens flange (18.85 x 21.15 mm, Z = 3.40 to 4.80 mm)
    # with zero collision, ensuring exact 2.40 mm optical tracking distance!
    with bd.BuildPart() as lens_pocket_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(-0.50)):
            bd.RectangleRounded(19.60, 22.20, 4.00)
        bd.extrude(amount=5.35)  # Reaches Z = +4.85 mm
    cup = cup - lens_pocket_bp.part

    # 5. Cut central optical peephole (Z = 4.80 to 9.80 mm)
    # Opening: 8.00 x 11.00 mm (Y = +/- 5.50 mm)
    with bd.BuildPart() as peephole_bp:
        with bd.BuildSketch(bd.Plane.XY.offset(4.80)):
            bd.RectangleRounded(8.00, 11.00, 2.50)
        bd.extrude(amount=5.00)
    cup = cup - peephole_bp.part

    # 6. Cut inner spherical cavity for 25mm trackball (R = 12.75 mm, center at Z = 18.30 mm)
    cup = cup - bd.Sphere(radius=r_inner).moved(bd.Location((0, 0, z_ball_center)))

    # 7. Sculpt the ARCH / DOME on the top of each slim claw!
    r_arch = w_claw / 2.0  # 2.25 mm
    z_arch_axis = z_claw_top - r_arch  # 22.80 - 2.25 = 20.55 mm
    for th_deg in claw_angles:
        th_rad = math.radians(th_deg)
        cx = r_claw_mid * math.cos(th_rad)
        cy = r_claw_mid * math.sin(th_rad)
        with bd.BuildPart() as arch_bp:
            with bd.BuildSketch(bd.Plane.XY.offset(z_arch_axis)):
                with bd.Locations([(cx, cy)]):
                    bd.Rectangle(th_claw + 4.0, w_claw + 4.0, rotation=th_deg)
            bd.extrude(amount=r_arch + 1.0)

            cyl = bd.Cylinder(
                radius=r_arch,
                height=th_claw + 6.0,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER)
            )
            cyl = cyl.rotate(bd.Axis.Y, 90).rotate(bd.Axis.Z, th_deg)
            cyl = cyl.moved(bd.Location((cx, cy, z_arch_axis)))
            arch_bp.part = arch_bp.part - cyl
        cup = cup - arch_bp.part

    # 8. Inner smooth lead-in chamfer for easy ball insertion (preserves snap throat & ~0.700 mm Group D tip)
    cone_z_bot = cfg["cone_z_bot"]
    cone_r_bot = cfg["cone_r_bot"]
    cone_r_at_top = cfg["cone_r_at_top"]
    cone_h = cfg["cone_height"]
    cone_top_r = cone_r_bot + (cone_r_at_top - cone_r_bot) * (cone_h / (z_claw_top - cone_z_bot))
    cone = bd.Cone(
        bottom_radius=cone_r_bot,
        top_radius=cone_top_r,
        height=cone_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    ).moved(bd.Location((0, 0, cone_z_bot)))
    cup = cup - cone

    # 9. 3x Bearing ball pockets (Ø 2.00 mm ceramic balls — anti-ride-up 55° polar / 35° elevation)
    #    Self-centering 37.95° conical drop-in funnel + Ø 1.60 mm through seat ring at s=+0.6000 mm
    #    + wide rear counterbore (Ø 3.24 mm axial for 25mm / Ø 3.00 mm horizontal side port for 19mm)
    #    for direct visual check, rear adhesive dot, and pin-out serviceability.
    #    Azimuths: 90.0 deg (#1 North), 210.0 deg (#2 SW), 330.0 deg (#3 SE)
    r_orbit = cfg["r_orbit"]
    seat_r = cfg["pocket_seat_r"]
    seat_s = cfg["pocket_seat_s"]
    funnel_slope = cfg["pocket_funnel_slope"]
    ring_len = cfg["pocket_ring_len"]
    cb_r = cfg["pocket_cb_r"]
    cb_horiz = cfg["pocket_cb_horizontal"]
    cb_s = seat_s + ring_len
    elev_rad = math.radians(35.0)
    for az_deg in (90.0, 210.0, 330.0):
        az_rad = math.radians(az_deg)
        ux = math.cos(elev_rad) * math.cos(az_rad)
        uy = math.cos(elev_rad) * math.sin(az_rad)
        uz = -math.sin(elev_rad)
        bx = r_orbit * ux
        by = r_orbit * uy
        bz = z_ball_center + r_orbit * uz  # 10.56 mm (25mm) / 9.28 mm (19mm)
        outward_dir = bd.Vector(ux, uy, uz)
        inward_dir = bd.Vector(-ux, -uy, -uz)

        # Stage 1: Self-centering conical drop-in funnel (s = +seat_s inward into bowl cavity)
        funnel_h = 2.40
        funnel_top_r = seat_r + funnel_slope * funnel_h
        seat_origin = (bx + seat_s * ux, by + seat_s * uy, bz + seat_s * uz)
        funnel_plane = bd.Plane(origin=seat_origin, z_dir=inward_dir)
        drop_funnel = bd.Solid.make_cone(
            seat_r,
            funnel_top_r,
            funnel_h,
            plane=funnel_plane,
        )

        # Stage 2: Rear Ø 1.60 mm self-centering through-ring (s = +seat_s outward into counterbore)
        ring_origin = (bx + (seat_s - 0.05) * ux, by + (seat_s - 0.05) * uy, bz + (seat_s - 0.05) * uz)
        ring_plane = bd.Plane(origin=ring_origin, z_dir=outward_dir)
        ring_ext = 0.80 if cb_horiz else 0.10
        seat_ring = bd.extrude(ring_plane * bd.Circle(radius=seat_r), amount=ring_len + ring_ext)

        # Stage 3: Wide rear access counterbore (axial for 25mm, horizontal radial side port for 19mm)
        cb_origin = (bx + cb_s * ux, by + cb_s * uy, bz + cb_s * uz)
        if cb_horiz:
            horiz_dir = bd.Vector(math.cos(az_rad), math.sin(az_rad), 0.0)
            cb_plane = bd.Plane(origin=cb_origin, z_dir=horiz_dir)
            rear_cb = bd.extrude(cb_plane * bd.Circle(radius=cb_r), amount=9.00)
        else:
            cb_plane = bd.Plane(origin=cb_origin, z_dir=outward_dir)
            rear_cb = bd.extrude(cb_plane * bd.Circle(radius=cb_r), amount=9.00)

        cup = cup - drop_funnel - seat_ring - rear_cb

    # 10. 4x straight Ø 2.40 mm (radius 1.20 mm) M2 screw clearance holes in mounting ears (height = 2.00 mm)
    for sx, sy in ear_coords:
        screw_hole = bd.Cylinder(
            radius=1.20,
            height=z_ear + 2.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        ).moved(bd.Location((sx, sy, -1.0)))
        cup = cup - screw_hole

    cup_solid = cup.solids()[0]
    cup_solid.label = "Trackball_Cup" if ball_mm == 25 else f"Trackball_Cup_{ball_mm}mm"
    return cup_solid


def verify_cup_wall_thickness_and_gaps(cup: bd.Solid, ball_mm: int = 25):
    """
    Automated JLC3DP (SLA / MJF / SLS) pre-order DFM & B-rep check on Trackball_Cup.
    """
    cfg = BALL_CONFIGS[ball_mm]
    gd_z0, gd_z1 = cfg["group_d_z"]
    gd_d0, gd_d1 = cfg["group_d_d"]
    tag = f"trackball-cup-{ball_mm}mm" if ball_mm != 25 else "trackball-cup"
    assert cup.is_valid and is_sound(cup), "[trackball-cup] Solid is not watertight/manifold!"
    assert len(cup.solids()) == 1 and cup.volume > 0, "[trackball-cup] Must be a single positive-volume solid!"

    bb = cup.bounding_box()
    sx, sy, sz = bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z
    dims = sorted([sx, sy, sz])
    assert dims[0] >= 5.0 and dims[0] <= 276.0 and dims[1] <= 350.0 and dims[2] <= 360.0, (
        f"[trackball-cup] Bounding box {sx:.2f}x{sy:.2f}x{sz:.2f} mm outside official JLC3DP [5x5x5, 350x276x360] mm limits!"
    )
    assert abs(bb.min.Z - 0.0) < 1e-4, f"[trackball-cup] Bottom Z={bb.min.Z:.4f} mm is not flat on Z=0.0000 mm!"

    faces = cup.faces()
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
                    f"[trackball-cup] Hole Φ={diam:.2f}mm depth={v_span:.2f}mm exceeds JLC3DP h/Φ <= 3.0 limit!"
                )
    assert min_concave_diam >= 1.50, (
        f"[trackball-cup] Concave hole/bore diameter {min_concave_diam:.3f} mm < JLC3DP 1.50 mm limit!"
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

                    is_group_d = gd_z0 <= mz <= gd_z1 and gd_d0 <= d <= gd_d1

                    if is_group_d:
                        excluded_count += 1
                    else:
                        unexpected.append((d, (mx, my, mz), i, j))

    print(
        f"[{tag}] JLC3DP preflight & <0.80mm check: "
        f"bbox={sx:.2f}x{sy:.2f}x{sz:.2f}mm, min_hole_diam={min_concave_diam:.2f}mm (>=1.50mm), "
        f"{len(unexpected)} unexpected violations ({excluded_count} known excluded pairs)"
    )
    if unexpected:
        for d, (mx, my, mz), i, j in unexpected:
            print(f"  UNEXPECTED: d={d:.4f} mm at ({mx:.2f}, {my:.2f}, {mz:.2f}) [F{i}-F{j}]")
    assert len(unexpected) == 0, f"[{tag}] has {len(unexpected)} unexpected <0.80mm wall/gap violations!"


def build_trackball_assembly(ball_mm: int = 25) -> bd.Compound:
    """
    Assembly of Trackball Cup with Ball and Lens_Optical_Ref_Point at (0, 0, +3.40 mm)
    (exact 2.4000 mm optical tracking distance).
    """
    cfg = BALL_CONFIGS[ball_mm]
    cup = build_trackball_cup(ball_mm=ball_mm)
    ball = bd.Sphere(radius=cfg["ball_radius"]).moved(bd.Location((0, 0, cfg["z_ball_center"])))
    ball_solid = ball.solids()[0]
    ball_solid.label = cfg["ball_label"]

    ref_point = bd.Pos(0.0, 0.0, 3.40) * bd.Circle(0.35).face()
    ref_point.label = "Lens_Optical_Ref_Point"

    assembly = bd.Compound(children=[cup, ball_solid, ref_point])
    assembly.label = "Trackball_Cup_With_Ball" if ball_mm == 25 else f"Trackball_Cup_{ball_mm}mm_With_Ball"
    return assembly

if __name__ == "__main__":
    import argparse
    from cadgen.geometry import overlap_volume, closest_points

    parser = argparse.ArgumentParser(description="Generate curcur40 Trackball Cup STEP models.")
    parser.add_argument(
        "--ball",
        choices=("25", "19", "all"),
        default="25",
        help="Ball diameter in mm (default: 25).",
    )
    args = parser.parse_args()
    target_balls = (25, 19) if args.ball == "all" else (int(args.ball),)

    for ball_mm in target_balls:
        cfg = BALL_CONFIGS[ball_mm]
        t0 = time.time()
        print(f"Building curcur40 {ball_mm}mm Trackball Cup...")
        cup = build_trackball_cup(ball_mm=ball_mm)
        print(f"Trackball Cup ({ball_mm}mm) solid: valid={cup.is_valid}, sound={is_sound(cup)}, volume={cup.volume:.2f} mm^3 in {time.time() - t0:.2f}s")
        verify_cup_wall_thickness_and_gaps(cup, ball_mm=ball_mm)

        bbox = cup.bounding_box()
        print(f"Bounding box: X=[{bbox.min.X:.2f}, {bbox.max.X:.2f}], Y=[{bbox.min.Y:.2f}, {bbox.max.Y:.2f}], Z=[{bbox.min.Z:.2f}, {bbox.max.Z:.2f}]")

        # Verify zero contact & expanded >= 0.45 mm clearance with seated ball
        ball = bd.Sphere(radius=cfg["ball_radius"]).moved(bd.Location((0, 0, cfg["z_ball_center"]))).solids()[0]
        ov = overlap_volume(cup, ball)
        clr_ball = closest_points(cup, ball).distance
        print(f"Overlap volume with seated {ball_mm}mm ball: {ov:.8f} mm^3, clearance={clr_ball:.4f} mm (ZERO CONTACT = {ov == 0.0})")
        assert ov == 0.0, f"Cup overlaps {ball_mm}mm ball ({ov:.8f} mm^3)!"
        assert clr_ball >= 0.449, f"Cup-to-ball clearance {clr_ball:.4f} mm < 0.45 mm!"

        # Verify all 3x Ø2.00mm ceramic support balls seat cleanly on the Ø1.60mm ring with zero overlap
        elev_rad = math.radians(35.0)
        for az_deg in (90.0, 210.0, 330.0):
            az_rad = math.radians(az_deg)
            bx = cfg["r_orbit"] * math.cos(elev_rad) * math.cos(az_rad)
            by = cfg["r_orbit"] * math.cos(elev_rad) * math.sin(az_rad)
            bz = cfg["z_ball_center"] - cfg["r_orbit"] * math.sin(elev_rad)
            cer = bd.Sphere(radius=1.00).moved(bd.Location((bx, by, bz))).solids()[0]
            ov_cer = overlap_volume(cup, cer)
            d_cer = closest_points(cup, cer).distance
            assert ov_cer < 1e-6, f"Ceramic ball at {az_deg}deg overlaps cup ({ov_cer:.8f} mm^3)!"
            assert d_cer < 1e-3, f"Ceramic ball at {az_deg}deg not seated on ring (dist={d_cer:.4f} mm)!"
        print(f"3x Ø2.00mm ceramic support balls: zero interference & exact seat-ring contact verified!")

        # Verify zero collision with LM19 optical lens
        lens_step = ASSEMBLIES_DIR / "pmw3360-lens-pcb-assembly.step"
        if lens_step.exists():
            assy = bd.import_step(str(lens_step))
            lens = assy.solids()[2]
            ov_lens = overlap_volume(cup, lens)
            print(f"Overlap volume with LM19 lens: {ov_lens:.8f} mm^3 (ZERO COLLISION = {ov_lens == 0.0})")
            assert ov_lens == 0.0, f"Cup overlaps LM19 lens ({ov_lens:.8f} mm^3)!"

        out_step = CASES_DIR / cfg["cup_step_name"]
        bd.export_step(cup, str(out_step))
        print(f"Successfully generated:\n - {out_step}")

        print(f"\nBuilding Trackball Cup with {ball_mm}mm Ball Assembly...")
        ASSEMBLIES_DIR.mkdir(parents=True, exist_ok=True)
        assembly = build_trackball_assembly(ball_mm=ball_mm)
        out_assembly_step = ASSEMBLIES_DIR / cfg["assy_step_name"]
        bd.export_step(assembly, str(out_assembly_step))
        print(f"Successfully generated Assembly:\n - {out_assembly_step}")
