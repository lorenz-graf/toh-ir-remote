# IR cover, bump and lid: the generic wide-bump cover, open-back bump and lid (../toh-devkit/model/enclosed-wide-bump/, made by
# ../toh-devkit/scripts/make_wide_bump.py) + what the IR parts need, so model/ has everything this project needs
# (user): model/ir-cover, model/ir-bump, model/ir-lid (STLs ready for the bed in model/, STEPs in phone coordinates in
# model/step/), nothing else.
# Layout (user, 2026-11-25, worked out in Blender): the 5 mm IR LED (8.6 long, rim flat turned to the outside) and the
# IR receiver lying flat (5.4 x 2.5 block + half cylinder d 3.8 on top along its whole 6.8 length) sit in the
# compartment, the LED on the phone's back through a cutout in the lid, the receiver on the lid (user); both look out
# of the phone's top edge.
# - LED tip and receiver front OUT_BY past the bump's front face (user); where they run over the cover, the cover
#   gets notches in its outside face; no stops: the legs (and a drop of glue) hold them
# - LED: U-slot open to the phone side (drops in); receiver: bay = its profile + 0.2, out through the front
# - Thick roof (user, 2026-12-04): the LED needs ROOF_T, 1.4 more than the generic roof; the whole roof is raised to
#   it (no small cap on a ridge-propped roof), so the roof stays flat: the phone on its back rests on the cover's bottom
#   edge and the roof's lower edge (can't rock), and the bump prints roof down in one piece without supports.
# - Camera windows and flash opening plenty wide (user): in the added layer they open out at WIN_FLARE from the generic
#   openings' edges, so every ray up to WIN_FLARE off straight out that passes the generic bump also passes this one
#   (a phone ultra-wide sees up to ~60 deg off axis; no official figure for this phone). Printed roof down these flares
#   are steep overhangs (1.4 high).
# - Compartment raised with the roof (user, 2026-12-04: the RP2040-Zero needs 24 x 18 x 3): ceiling CEIL, 0.8 under the
#   new roof, so 4.2 high above the lid instead of 2.8; around the flash a boss keeps at least FLASH_WALL to its opening.
# Run from this folder: freecadcmd -c "exec(open('make_ir_bump.py').read())"
import os, math, Part, MeshPart, Mesh, FreeCAD as App
REPO = os.path.dirname(os.getcwd()); OUT = os.path.join(REPO, "model"); os.makedirs(os.path.join(OUT, "step"), exist_ok=True)   # STLs; STEPs in step/
GEN = os.path.join(REPO, "..", "toh-devkit", "model", "enclosed-wide-bump")
P = lambda u, v, z: App.Vector(-37.0 + u, -78.8 + v, z)

V1, ROOF, BUMP_IN = 151.35, -6.2, -1.8                   # generic bump: top edge, roof, inner face (= phone's back)
U_MIN, U_MAX, V0, R_OUT = 5.7, 68.3, 116.25, 3.0          # generic roof outline (make_wide_bump.py)
BOTTOM_V, FACE = -0.15, -3.0                             # cover's outside face reaches the phone's bottom edge here
FLASH_U, FLASH_V, FLASH_R, CONE = 44.6, 134.0, 3.0, math.radians(25)
WINS = ((59.1, 125.4, 7.1), (59.1, 142.2, 7.1))          # generic camera windows: circles (u, v, r), checked below
WIN_FLARE = math.radians(65)
LED_U, LED_Z, LED_L = 33.6, BUMP_IN - 2.9, 8.6        # axis; rim (r 2.9) on the phone's back
LED_R, RIM_R, RIM_T = 2.5, 2.9, 1.0
ROOF_T = LED_Z - LED_R - 0.4                             # raised roof (-7.6): 0.4 over the LED body
RIM_ROOF = 0.2                            # roof over the rim pocket: room for a rim flat up to 2.7 from the axis (assumed 2.5)
REC_U, REC_Z0, REC_L = 40.6, BUMP_IN - 0.8, 6.8       # receiver on the lid (0.8)
OUT_BY = 2.5                               # LED tip and receiver front this far past the bump's front face (user)
NOTCH_CLEAR = 0.1                          # around them in the cover's notches
REC_BW, REC_BH, REC_CR = 5.4, 2.5, 1.9
CAV, CAV_R, LID_TOP = (6.9, 47.5, 117.45, 150.15), 1.5, BUMP_IN - 0.8   # generic compartment (u0 u1 v0 v1), corners, lid's top
CEIL = ROOF_T + 0.8                                      # raised compartment ceiling (-6.8)
FLASH_WALL = 0.8

def box(u0, u1, v0, v1, z0, z1, r=0.0):
    f = Part.Face(Part.makePolygon([P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z0), P(u0, v1, z0), P(u0, v0, z0)]))
    t = f.extrude(App.Vector(0, 0, z1 - z0))
    return t.makeFillet(r, [e for e in t.Edges if abs(e.tangentAt(e.FirstParameter).normalize().z) > 0.99]) if r else t
def round_top(s, z_top, r):
    try: return s.makeFillet(r, [e for e in s.Edges if abs(e.BoundBox.ZMax - z_top) < 1e-6 and abs(e.BoundBox.ZMin - z_top) < 1e-6])
    except Exception as ex: print("top fillet skipped:", ex); return s
def slope(shape, ref=None):
    """Steepest line from the cover's bottom edge to the shape's points (the resting plane's dz/dv)."""
    pts = shape.tessellate(0.02)[0]
    return min(((p.z - FACE) / (p.y + 78.8 - BOTTOM_V)) for p in pts if p.y + 78.8 > BOTTOM_V + 5)

gen = Part.read(os.path.join(GEN, "step", "ctohm-bump.step"))         # phone coords
cover = Part.read(os.path.join(GEN, "step", "ctohm-cover.step"))
lid = Part.read(os.path.join(GEN, "step", "ctohm-lid.step"))
def rec_profile(off, v0, v1, z_bottom):
    """Receiver's front profile grown by off (block + half cylinder on top), extruded from v0 to v1; bottom at z_bottom."""
    blk = box(REC_U - REC_BW / 2 - off, REC_U + REC_BW / 2 + off, v0, v1, REC_Z0 - REC_BH - min(off, 0.1), z_bottom)
    return blk.fuse(Part.makeCylinder(REC_CR + off, v1 - v0, P(REC_U, v0, REC_Z0 - REC_BH), App.Vector(0, 1, 0)))
def led_solid(back, g=0.0):
    """5 mm LED grown by g: rim (flat side out, flush with the body), body, dome; back face at v back."""
    rim = Part.makeCylinder(RIM_R + g, RIM_T, P(LED_U, back, LED_Z), App.Vector(0, 1, 0))
    body = Part.makeCylinder(LED_R + g, LED_L - RIM_T - LED_R, P(LED_U, back + RIM_T, LED_Z), App.Vector(0, 1, 0))
    return rim.fuse([body, Part.makeSphere(LED_R + g, P(LED_U, back + LED_L - LED_R, LED_Z))])
LED_BACK = V1 + OUT_BY - LED_L
REC_FRONT = V1 + OUT_BY
REC_V = (REC_FRONT - REC_L, REC_FRONT)
# cover: notches in its outside face where the LED and the receiver run over it (user)
cover = cover.cut([led_solid(LED_BACK, NOTCH_CLEAR), rec_profile(NOTCH_CLEAR, REC_V[0], REC_FRONT + NOTCH_CLEAR, REC_Z0 + NOTCH_CLEAR)]).removeSplitter()
assert cover.isValid() and len(cover.Solids) == 1, (cover.isValid(), len(cover.Solids))
print("CHECK LED tip / receiver front at v %.2f (bump front %.2f); cover left under the notches: LED %.2f, receiver %.2f" % (
    REC_FRONT, V1, -1.6 - (LED_Z + LED_R + NOTCH_CLEAR), -1.6 - (REC_Z0 + NOTCH_CLEAR)))
def outline(z):
    u0, u1, v0, v1, r = U_MIN, U_MAX, V0, V1, R_OUT
    e = [Part.LineSegment(P(u0 + r, v0, z), P(u1 - r, v0, z)),
         Part.ArcOfCircle(Part.Circle(P(u1 - r, v0 + r, z), App.Vector(0, 0, 1), r), -math.pi / 2, 0),
         Part.LineSegment(P(u1, v0 + r, z), P(u1, v1 - r, z)),
         Part.ArcOfCircle(Part.Circle(P(u1 - r, v1 - r, z), App.Vector(0, 0, 1), r), 0, math.pi / 2),
         Part.LineSegment(P(u1 - r, v1, z), P(u0 + r, v1, z)),
         Part.ArcOfCircle(Part.Circle(P(u0 + r, v1 - r, z), App.Vector(0, 0, 1), r), math.pi / 2, math.pi),
         Part.LineSegment(P(u0, v1 - r, z), P(u0, v0 + r, z)),
         Part.ArcOfCircle(Part.Circle(P(u0 + r, v0 + r, z), App.Vector(0, 0, 1), r), math.pi, 3 * math.pi / 2)]
    return Part.Wire(Part.Shape(e).Edges)
# raised roof: a slab on the generic roof (reaching into it past its 0.3 edge rounding), openings flared out
SEAM = ROOF + 0.35
slab = round_top(Part.Face(outline(SEAM)).extrude(App.Vector(0, 0, ROOF_T - SEAM)), ROOF_T, 0.3)
wins = [w for w in gen.slice(App.Vector(0, 0, 1), ROOF + 0.05) if w.BoundBox.XMin > -37 + 50 and w.BoundBox.XLength < 20]
assert len(wins) == 2 and all(any(abs(w.BoundBox.Center.x + 37 - u) < 0.01 and abs(w.BoundBox.Center.y + 78.8 - v) < 0.01 and
           abs(max((p - w.BoundBox.Center).Length for p in w.discretize(90)) - r) < 0.005 for u, v, r in WINS) for w in wins), "windows moved"
flash_r = FLASH_R + (BUMP_IN + 0.1 - ROOF) * math.tan(CONE)   # the generic flash cone's radius at the roof
H = ROOF - ROOF_T + 0.1
flare = lambda u, v, r: Part.makeCone(r, r + H * math.tan(WIN_FLARE), H, P(u, v, ROOF), App.Vector(0, 0, -1))
openings = [flare(u, v, r) for u, v, r in WINS] + [flare(FLASH_U, FLASH_V, flash_r)]
openings += [Part.makeCylinder(r, SEAM - ROOF + 0.05, P(u, v, ROOF - 0.01)) for u, v, r in WINS]   # straight part in the seam
cone = Part.makeCone(FLASH_R, FLASH_R + (BUMP_IN - ROOF_T + 0.5) * math.tan(CONE), BUMP_IN - ROOF_T + 0.5, P(FLASH_U, FLASH_V, BUMP_IN + 0.1), App.Vector(0, 0, -1))
slab = slab.cut(openings).cut(cone)
# LED: U-slot (body r 2.55) + rim pocket (flat side out, flush with the body), open to the phone side, through the front
led = Part.makeCylinder(LED_R + 0.05, 160 - LED_BACK, P(LED_U, LED_BACK - 0.2, LED_Z), App.Vector(0, 1, 0))
led = led.fuse([box(LED_U - LED_R - 0.05, LED_U + LED_R + 0.05, LED_BACK - 0.2, 160, LED_Z, BUMP_IN + 0.1),
                box(LED_U - RIM_R - 0.1, LED_U + RIM_R + 0.1, LED_BACK - 0.2, LED_BACK + RIM_T + 0.2, ROOF_T + RIM_ROOF, BUMP_IN + 0.1)])
b = gen.fuse(slab).cut([led, rec_profile(0.2, REC_V[0] - 0.2, 160, BUMP_IN + 0.1), cone]).removeSplitter()   # receiver bay: open to the phone side, out the front
# compartment up to CEIL; a boss around the flash: the generic pillar (r + 1.0) and, above the generic roof, the flare
# shifted towards the phone so its 65 deg wall keeps FLASH_WALL (vertical shift = wall / sin 65)
shift = FLASH_WALL / math.sin(WIN_FLARE) + 0.05
boss = Part.makeCone(flash_r, flash_r + 5 * math.tan(WIN_FLARE), 5, P(FLASH_U, FLASH_V, ROOF + shift), App.Vector(0, 0, -1))
boss = boss.fuse(Part.makeCone(FLASH_R + 1.0, FLASH_R + 1.0 + 6 * math.tan(CONE), 6, P(FLASH_U, FLASH_V, BUMP_IN + 0.1), App.Vector(0, 0, -1)))
space = box(CAV[0], CAV[1], CAV[2], CAV[3], CEIL, ROOF + 0.8 + 0.1, r=CAV_R).cut(boss)
b = b.cut(space).cut(cone).removeSplitter()
assert b.isValid() and len(b.Solids) == 1, (b.isValid(), len(b.Solids))
# lid: cutout under the LED (it sits on the phone's back; the receiver sits on the lid, user)
lid = lid.cut(box(LED_U - RIM_R - 0.2, LED_U + RIM_R + 0.2, LED_BACK - 0.35, 160, BUMP_IN - 2, BUMP_IN + 1)).removeSplitter()
assert lid.isValid() and len(lid.Solids) == 1, (lid.isValid(), len(lid.Solids))

# checks: rays from the generic openings up to just under WIN_FLARE off straight out hit nothing of the added layer
def flat(s, z):
    """Area of the shape's planar faces lying in the plane z (what touches the bed)."""
    return sum(f.Area for f in s.Faces if f.Surface.__class__.__name__ == "Plane" and abs(f.BoundBox.ZMin - z) < 1e-6 and abs(f.BoundBox.ZMax - z) < 1e-6)
hits, n = 0, 0
layer = b.common(box(-10, 90, 100, 170, ROOF_T - 0.1, ROOF))   # only the added layer can block more than the generic bump
for w in [Part.Wire(Part.makeCircle(r, P(u, v, ROOF))) for u, v, r in WINS] + [Part.Wire(Part.makeCircle(flash_r - 0.01, P(FLASH_U, FLASH_V, ROOF)))]:
    for e in w.Edges:
        for k in range(24):
            p = e.valueAt(e.FirstParameter + (e.LastParameter - e.FirstParameter) * k / 24); p.z = ROOF
            c = w.BoundBox.Center; c.z = ROOF; p = p + (c - p).normalize() * 0.02      # just inside the opening
            for a in range(12):
                for t in (30, 64):
                    d = App.Vector(math.cos(a * math.pi / 6) * math.sin(math.radians(t)), math.sin(a * math.pi / 6) * math.sin(math.radians(t)), -math.cos(math.radians(t)))
                    ray = Part.makeLine(p + d * 0.001, p + d * ((ROOF - ROOF_T + 0.05) / math.cos(math.radians(t))))
                    n += 1; hits += ray.common(layer).Length > 1e-3
print("CHECK rays (30/64 deg, all directions) from the generic camera windows / flash edges blocked by the added layer: %d of %d" % (hits, n))
s_t = slope(b.fuse(cover))
z_led = min(p.z - (FACE + s_t * (p.y + 78.8 - BOTTOM_V)) for p in led_solid(LED_BACK).fuse(rec_profile(0, REC_V[0], REC_FRONT, REC_Z0)).tessellate(0.02)[0])
touch = [p for p in b.tessellate(0.02)[0] if p.z - (FACE + s_t * (p.y + 78.8 - BOTTOM_V)) < 0.01 and p.y + 78.8 > 100]
print("CHECK roof %.2f above the cover's face; resting plane %.2f deg, touches the roof at u %.1f-%.1f, v %.1f-%.1f; LED/receiver clear the table by %.2f" % (
    FACE - ROOF_T, math.degrees(math.atan(-s_t)), min(p.x for p in touch) + 37, max(p.x for p in touch) + 37,
    min(p.y for p in touch) + 78.8, max(p.y for p in touch) + 78.8, z_led))
hole = cone.fuse(flare(FLASH_U, FLASH_V, flash_r)).common(box(30, 60, 120, 150, ROOF_T, BUMP_IN))
print("CHECK compartment %.1f high above the lid (ceiling %.2f, roof over it %.2f); flash opening to the compartment %.2f (want >= %.1f)" % (
    LID_TOP - CEIL, CEIL, CEIL - ROOF_T, hole.distToShape(box(CAV[0], CAV[1], CAV[2], CAV[3], CEIL, LID_TOP, r=CAV_R).cut(b).cut(boss))[0], FLASH_WALL))
print("CHECK bump Z %.3f..%.3f, flat on the bed %.1f mm2; overlap bump/cover %.3f, bump/lid %.3f mm3" % (
    b.BoundBox.ZMin, b.BoundBox.ZMax, flat(b, b.BoundBox.ZMin), b.common(cover).Volume, b.common(lid).Volume))
for shape, name, ld in ((b, "ir-bump", 0.02), (lid, "ir-lid", 0.02), (cover, "ir-cover", 0.01)):
    shape.exportStep(os.path.join(OUT, "step", name + ".step"))           # phone coordinates
    p = shape.copy()
    if name != "ir-cover": p.translate(App.Vector(0, 0, -p.BoundBox.ZMin))   # bump: roof down; lid: flat; cover: outside face at Z -3.0 as the generic one
    f = os.path.join(OUT, name + ".stl"); MeshPart.meshFromShape(Shape=p, LinearDeflection=ld, AngularDeflection=0.1 if ld < 0.02 else 0.15).write(f)
    m = Mesh.Mesh(f); print("CHECK %s.stl solid %s nonmanifold %s components %d" % (name, m.isSolid(), m.hasNonManifolds(), m.countComponents()))
print("CHECK model/:", sorted(os.listdir(OUT)), sorted(os.listdir(os.path.join(OUT, "step"))))
