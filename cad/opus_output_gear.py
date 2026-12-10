"""Fellow Opus output gear (drives the inner burr), parametric CadQuery model.

Coordinate system: Z is the gear axis, z = 0 is the bottom (gearbox side)
collar face, z = TOTAL_H is the top (burr side) face. All dimensions in mm.
Measured values come from MEASUREMENTS.md; see README.md for the derivation
and for which values are estimates.

Run:  python3 cad/opus_output_gear.py      (writes STL/STEP files into out/)
"""

import math
from collections import Counter
from pathlib import Path

import cadquery as cq

# --------------------------------------------------------------------------
# Gear teeth. Verified: span over 6/7 teeth computes to 21.28/24.97 for these
# values; measured 21.3/24.95.
MODULE = 1.25
TEETH = 56
PRESSURE_ANGLE = 20.0
TIP_D = 72.3            # measured 72.25-72.40 (nominal would be 72.5)
BACKLASH = 0.10         # total circular-thickness reduction per tooth
ROOT_CLEARANCE = 0.25   # x module (standard)

# Axial stack, bottom to top.
TOTAL_H = 25.1          # A6
BOT_COLLAR_H = 6.95     # A5 (re-measured)
STEP_H = 1.0            # A4/A5 bearing shoulder steps
TEETH_H = 13.9 - 2 * STEP_H  # A6 step-to-step (re-measured) minus both steps
# top collar takes whatever is left of TOTAL_H: 4.25, matches the re-measurement

COLLAR_D = 50.0         # bearing seats, both collars
BOT_STEP_D = 52.85
TOP_STEP_D = 52.6
BORE_D_TOP = 46.0       # A7, bore has draft: wider at the bottom
BORE_D_BOT = 46.8
COLLAR_CHAMFER = 0.4    # bearing lead-in; also eats first-layer "elephant foot"

# Hub (sits in the middle of the bore, carries the burr).
HUB_D = 26.75           # B1
HUB_H = 13.8            # B1, top face is coplanar with ring top face (C1)
HUB_CYL_H = 6.0         # B1 "widest band"
HUB_FLAT_D = 13.0       # B6: flat bottom face (after the fillet), ~13
HUB_BOT_FILLET = 2.0    # smooth cone-to-flat transition (radius estimated)
BOSS_D = 10.0           # B2
BOSS_H = 5.15
CENTER_HOLE_D_BOT = 6.5 # B3: hole tapers from 6.5 at the hex end ...
CENTER_HOLE_D_TOP = 6.1 # ... to 6.1 at the boss end; bolt shank is 5.95
HOLE_COMP = 0.1         # FDM holes print undersize; added to the hole diameters
HEX_AF = 9.9 + 0.2      # B3 recess for bolt head, + print clearance
HEX_DEPTH = 4.55

# Dowel pins (5 x 8 mm, reused from the original).
PIN_PCD = 19.0          # from B4/D3: 24.05 outer-to-outer minus one pin/pocket dia
PIN_HOLE_D = 4.9        # press fit for a 5.00 pin in FDM; tune after test print
PIN_HOLE_DEPTH = 8.0 - 2.7  # pin bottoms out with the measured 2.7 protrusion

# Spokes (3, connecting hub to ring bore). Redesigned, see README "Grind
# retention": peaked "roof" top instead of flat, rounded underside. At the ring
# they span almost its full height, which is where the original broke.
SPOKES = 3
SPOKE_ANGLE0 = 90.0     # angular position of the first spoke (pins are at 0/180)
SPOKE_W = 5.0           # original ~4 at top, 2.5 at bottom
SPOKE_ROOF_ANGLE = 60.0 # included angle of the peak (smaller = steeper)
SPOKE_TOP_DEPTH = 0.5   # roof peak below the top face, to keep clear of the burr
SPOKE_BOT_ANGLE = 45.0  # underside slope from horizontal; it reaches z = 0 at the bore
SPOKE_APEX_R = 0.5      # rounding of the roof peak
SPOKE_FILLET = 2.0      # fillet all around where spokes meet hub and bore


def involute_gear_outline():
    """Closed 2D outline (list of (x, y)) of the external spur gear."""
    r_p = MODULE * TEETH / 2
    r_b = r_p * math.cos(math.radians(PRESSURE_ANGLE))
    r_t = TIP_D / 2
    r_r = r_p - MODULE * (1 + ROOT_CLEARANCE)
    inv = lambda a: math.tan(a) - a
    a_p = math.radians(PRESSURE_ANGLE)
    # half tooth angle at the pitch circle
    psi = (math.pi * MODULE / 2 - BACKLASH) / (2 * r_p)

    def half_angle(r):
        a_r = math.acos(min(1.0, r_b / r))
        return psi + inv(a_p) - inv(a_r)

    n = 12
    radii = [max(r_r, r_b) + (r_t - max(r_r, r_b)) * i / n for i in range(n + 1)]
    pitch = 2 * math.pi / TEETH
    pts = []
    for k in range(TEETH):
        c = k * pitch
        # root arc from the previous gap into this tooth's first flank
        th0 = half_angle(radii[0])
        for j in range(3):
            a = c - pitch / 2 + (pitch / 2 - th0) * j / 3
            pts.append((r_r * math.cos(a), r_r * math.sin(a)))
        flank1 = [(r, c - half_angle(r)) for r in radii]
        flank2 = [(r, c + half_angle(r)) for r in reversed(radii)]
        if r_r < r_b:  # radial line from root up to base circle
            flank1.insert(0, (r_r, c - half_angle(r_b)))
            flank2.append((r_r, c + half_angle(r_b)))
        tip = [(r_t, c - half_angle(r_t) + 2 * half_angle(r_t) * j / 3) for j in (1, 2)]
        for r, a in flank1 + tip + flank2:
            pts.append((r * math.cos(a), r * math.sin(a)))
        for j in range(1, 3):
            a = c + th0 + (pitch / 2 - th0) * j / 3
            pts.append((r_r * math.cos(a), r_r * math.sin(a)))
    return pts


def bore_r(z):
    """Bore radius at height z (also extrapolated past the end faces)."""
    return (BORE_D_BOT + (BORE_D_TOP - BORE_D_BOT) * z / TOTAL_H) / 2


def ring_blank(ext=0.0):
    """Ring with teeth, steps and bore; the collars are ext mm too long."""
    teeth_z = BOT_COLLAR_H + STEP_H
    assert TOTAL_H - teeth_z - TEETH_H - STEP_H > 0  # top collar height
    z0, z1 = -ext, TOTAL_H + ext
    body = cq.Workplane("XY").workplane(offset=z0).circle(COLLAR_D / 2).extrude(z1 - z0)
    body = body.union(
        cq.Workplane("XY").workplane(offset=BOT_COLLAR_H)
        .circle(BOT_STEP_D / 2).extrude(STEP_H))
    body = body.union(
        cq.Workplane("XY").workplane(offset=teeth_z + TEETH_H)
        .circle(TOP_STEP_D / 2).extrude(STEP_H))
    teeth = (cq.Workplane("XY").workplane(offset=teeth_z)
             .polyline(involute_gear_outline()).close().extrude(TEETH_H))
    body = body.union(teeth)
    bore = cq.Solid.makeCone(bore_r(z0 - 0.01), bore_r(z1 + 0.01), z1 - z0 + 0.02,
                             pnt=cq.Vector(0, 0, z0 - 0.01))
    return body.cut(cq.Workplane("XY").add(bore))


def chamfer_collars(body):
    c, r = COLLAR_CHAMFER, COLLAR_D / 2
    for z0, z1 in ((0.0, c), (TOTAL_H, TOTAL_H - c)):
        tri = (cq.Workplane("XZ").polyline([(r - c, z0), (r + 1, z0), (r + 1, z1), (r, z1)])
               .close().revolve(360, (0, 0, 0), (0, 1, 0)))
        body = body.cut(tri)
    return body


def ring():
    return chamfer_collars(ring_blank())


def hub_disk(ext=0.0):
    """Hub without the boss; its cylinder is ext mm too tall."""
    z_top = TOTAL_H
    z_bot = TOTAL_H - HUB_H
    cone_h = HUB_H - HUB_CYL_H
    cyl = cq.Solid.makeCylinder(HUB_D / 2, HUB_CYL_H + ext, cq.Vector(0, 0, z_top - HUB_CYL_H))
    # widen the cone's base so the flat left after filleting is HUB_FLAT_D
    half = math.atan((HUB_D - HUB_FLAT_D) / 2 / cone_h)  # first guess of the half-angle
    for _ in range(20):
        tangent = HUB_BOT_FILLET * math.tan((math.pi / 2 - half) / 2)
        half = math.atan((HUB_D / 2 - HUB_FLAT_D / 2 - tangent) / cone_h)
    base_r = HUB_FLAT_D / 2 + tangent
    cone = (cq.Workplane("XY")
            .add(cq.Solid.makeCone(base_r, HUB_D / 2, cone_h, cq.Vector(0, 0, z_bot)))
            .edges("<Z").fillet(HUB_BOT_FILLET).val())
    return cq.Workplane("XY").add(cyl).union(cone)


def add_boss(wp):
    # starts inside the hub, so the two share a volume and not just a face
    return wp.union(cq.Workplane("XY").add(
        cq.Solid.makeCylinder(BOSS_D / 2, BOSS_H + 1, cq.Vector(0, 0, TOTAL_H - 1))))


def hub_body():
    return add_boss(hub_disk())


def hub_cuts(wp):
    z_top = TOTAL_H
    z_bot = TOTAL_H - HUB_H
    # tapered bolt hole, extended 1 mm past both ends along the same taper
    span = HUB_H + BOSS_H
    slope = (CENTER_HOLE_D_BOT - CENTER_HOLE_D_TOP) / span
    hole = cq.Solid.makeCone((CENTER_HOLE_D_BOT + slope + HOLE_COMP) / 2,
                             (CENTER_HOLE_D_TOP - slope + HOLE_COMP) / 2,
                             span + 2, cq.Vector(0, 0, z_bot - 1))
    hexr = (cq.Workplane("XY").workplane(offset=z_bot - 1)
            .polygon(6, HEX_AF / math.cos(math.pi / 6)).extrude(HEX_DEPTH + 1)
            # corners (not flats) point at the spokes, as on the original
            .rotate((0, 0, 0), (0, 0, 1), SPOKE_ANGLE0 % 60))
    wp = wp.cut(cq.Workplane("XY").add(hole)).cut(hexr)
    for s in (-1, 1):
        pin = cq.Solid.makeCylinder(PIN_HOLE_D / 2, PIN_HOLE_DEPTH + 0.01,
                                    cq.Vector(s * PIN_PCD / 2, 0, z_top - PIN_HOLE_DEPTH))
        wp = wp.cut(cq.Workplane("XY").add(pin))
    return wp


def spoke_section(r, z_bot):
    """Spoke cross-section at radius r: 3D closed wire in the plane x = r.
    Local coordinates: y = tangential, z = axial. Rounded bottom, vertical
    sides, peaked top (slightly rounded apex) whose highest point sits
    SPOKE_TOP_DEPTH below the top face. Built from true arcs so the spoke
    faces are smooth and can be filleted."""
    w2 = SPOKE_W / 2
    half = math.radians(SPOKE_ROOF_ANGLE / 2)
    ra = SPOKE_APEX_R
    z_apex = TOTAL_H - SPOKE_TOP_DEPTH
    zca = z_apex - ra                               # apex arc center
    ty, tz = ra * math.cos(half), zca + ra * math.sin(half)  # tangent point
    z_eave = tz - (w2 - ty) / math.tan(half)
    zc = z_bot + w2                                 # bottom arc center
    assert zc < z_eave, "spoke too short for rounded bottom + roof"
    pl = cq.Plane(origin=(r, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
    wire = (cq.Workplane(pl).moveTo(-w2, zc)
            .threePointArc((0, z_bot), (w2, zc))
            .lineTo(w2, z_eave).lineTo(ty, tz)
            .threePointArc((0, z_apex), (-ty, tz))
            .lineTo(-w2, z_eave).close().wires().val())
    return wire


def spoke_bottom_z(r):
    """Underside height at radius r (negative beyond the bore's bottom edge)."""
    return (BORE_D_BOT / 2 - r) * math.tan(math.radians(SPOKE_BOT_ANGLE))


def spokes():
    r_in = 8.0  # buried in the hub
    r_out = (BORE_D_BOT + COLLAR_D) / 4  # halfway into the ring wall
    loft = cq.Solid.makeLoft([spoke_section(r, spoke_bottom_z(r)) for r in (r_in, r_out)], True)
    wp = cq.Workplane("XY")
    for i in range(SPOKES):
        wp = wp.add(loft.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), SPOKE_ANGLE0 + i * 360 / SPOKES))
    return wp.combine()


def spoke_junction_edges(wp):
    """Edges where the spokes meet the ring bore or the hub: short edges near
    a spoke's centerline, lying on the bore surface or the hub's side."""
    def near_spoke(p):
        a = math.radians((math.degrees(math.atan2(p.y, p.x)) - SPOKE_ANGLE0 + 180 / SPOKES)
                         % (360 / SPOKES) - 180 / SPOKES)
        return abs(math.hypot(p.x, p.y) * math.sin(a)) < SPOKE_W / 2 + 0.1

    out = []
    for e in wp.edges().vals():
        pts = [e.positionAt(u) for u in (0, 0.25, 0.5, 0.75, 1)]
        rs = [math.hypot(p.x, p.y) for p in pts]
        on_bore = all(abs(r - bore_r(p.z)) < 0.05 for r, p in zip(rs, pts))
        on_hub = all(r < HUB_D / 2 + 0.05 and p.z < TOTAL_H for r, p in zip(rs, pts))
        if (on_bore or on_hub) and all(map(near_spoke, pts)):
            out.append(e)
    assert len(out) >= 6 * SPOKES, f"found only {len(out)} spoke junction edges"
    return out


def full_gear():
    # The spoke fillets at the bore run past both end faces of the gear, so they
    # are made on a ring and hub that are too long, and then trimmed flat.
    ext = 10.0
    g = ring_blank(ext).union(hub_disk(ext)).union(spokes())
    g = g.newObject(spoke_junction_edges(g)).fillet(SPOKE_FILLET)
    g = g.intersect(cq.Workplane("XY").circle(TIP_D).extrude(TOTAL_H))
    return hub_cuts(add_boss(chamfer_collars(g)))


def test_ring(h_collar=BOT_COLLAR_H, h_teeth=3.0):
    """Short slice: full bottom collar (bearing fit) + step + a few mm of teeth."""
    g = ring()
    keep = cq.Workplane("XY").workplane(offset=BOT_COLLAR_H - h_collar).circle(50).extrude(
        h_collar + STEP_H + h_teeth)
    return g.intersect(keep).translate((0, 0, -(BOT_COLLAR_H - h_collar)))


def test_hub():
    """The hub alone: checks pin press fit, hex recess, bolt hole, burr seat."""
    return hub_cuts(hub_body()).translate((0, 0, -(TOTAL_H - HUB_H)))


def assert_closed(name, verts, tris):
    """Every edge of a closed mesh belongs to exactly two triangles."""
    index = {}
    ids = [index.setdefault((round(v.x, 5), round(v.y, 5), round(v.z, 5)), len(index))
           for v in verts]
    count = Counter()
    for t in tris:
        a, b, c = (ids[i] for i in t)
        if len({a, b, c}) == 3:
            count.update(frozenset(e) for e in ((a, b), (b, c), (c, a)))
    bad = sum(n != 2 for n in count.values())
    assert bad == 0, f"{name}: mesh is not closed, {bad} bad edges"


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "out"
    out.mkdir(exist_ok=True)
    parts = {
        "opus_output_gear": full_gear(),
        "test_ring_bearing_and_teeth": test_ring(),
        "test_hub_pins_and_bolt": test_hub(),
    }
    for name, wp in parts.items():
        shape = wp.val()
        assert shape.isValid(), name
        cq.exporters.export(wp, str(out / f"{name}.stl"), tolerance=0.01, angularTolerance=0.1)
        cq.exporters.export(wp, str(out / f"{name}.step"))
        # isValid() can pass a solid whose mesh has holes, so check the mesh too
        verts, tris = shape.tessellate(0.01, 0.1)
        assert_closed(name, verts, tris)
        bb = shape.BoundingBox()
        print(f"{name}: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm, "
              f"volume {shape.Volume() / 1000:.2f} cm3")
