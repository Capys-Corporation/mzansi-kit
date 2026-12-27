"""People at work and at home, invented, on the same body. Any body, age and skin can do any job. How things are held: things/folk.py."""
import math
import types

from kit import mesh as m, motion
from kit.body import Person, around, bow, table
from things.crowd import outfit
from things.cycle import bag
from things.folk import carried, earrings, fist, frame, grab, hands, held, side_of, soft_elbows, spread
from things.people import apron, beard, braids, brimmed, bun, collar, cropped, flat_cap, front, glasses, hard_hat, neckline, on_chest, plate, reflect_vest, ring
from things.sport import loft, sheet

THUMB_UP = ((0, 0, 1), (0, -1, 0))        # in the closed hand: the way the thumb looks, the way the fingers point


def everywhere(p, clips=("idle", "walk", "run", "wave")):
    for name in clips:
        for pose in p.clips[name]["frames"]:
            yield name, pose


def hold_at(p, side, bone, spot, thumb, fingers, elbow, clips=("idle", "walk", "run", "wave")):
    """The closed hand stays at one place of the body: `spot` in reference metres of the person as built, moving with `bone`."""
    way = frame(THUMB_UP, (thumb, fingers))
    for _, pose in everywhere(p, clips):
        moves = motion.world(p.joints, pose)
        grab(p, pose, side, motion.place(moves, bone, m.mul(spot, p.k)), motion.times(moves[bone][0], way), elbow)
    p.stand = p.clips["idle"]["frames"][0]


def scaled(p, bone, faces):
    """Pieces in reference metres that follow one bone."""
    for f in faces:
        f.pts = [m.mul(v, p.k) for v in f.pts]
    p.on(bone, faces)


def belt(p, sw, y=.955, r=.016, off=.028):
    p.on("Hips", ring([on_chest(p, 360.0 * i / 20, y, off) for i in range(20)], r * p.k, sw, 6))


def little_head(skin, high, dress):
    """A whole small head round its chin at 0, 0, 0, looking to +z, to lay against somebody."""
    q = Person("small", height=high + .5, head=high, skin=skin)
    q.head(smile=.9)
    dress(q)
    faces = [f for f in q.nodes["small"] if q.rigid.get(f.part) == "Head"]
    return m.move(faces, 0, -q.chin, 0)


# ---------------------------------------------------------------- at home
def parent_baby():
    p = Person("people_parent_baby_a", height=1.68, wide=.98, bust=.010, hips=1.02, limb=.98, shoulders=.98, skin="skin_dark")
    p.head(smile=1.3)
    cropped(p, thick=.011)
    outfit(p, "maroon", "charcoal", "sign_white", "charcoal", sleeve=.485, neck="maroon", tight=.016)
    collar(p, "maroon", r=.012)
    k = p.k
    rings = []                                                # a plain blanket round the chest, the baby in it on the back
    for y, bulge, wide, lift in ((.985, .018, .030, .020), (1.000, .062, .034, .014), (1.040, .104, .036, .008), (1.100, .134, .036, 0), (1.170, .142, .036, 0), (1.225, .132, .035, .022), (1.255, .118, .033, .058), (1.262, .106, .020, .060)):
        w, f, b = p.trunk_at(y)
        pts = []
        for i in range(22):
            a = 360.0 * i / 22
            x, z = around(a, w + wide, f + wide, b + wide, 2.25)
            behind = max(0.0, -math.cos(math.radians(a)))
            pts.append(m.mul((x, y + lift * behind ** 1.3, z - bulge * behind ** 1.25), k))
        rings.append((pts, p.trunk_follows(y), None))
    p.loft(rings, "sky")
    knot = m.add(on_chest(p, 14, 1.205, .040), (0, 0, 0))
    p.on("Chest", m.blob(knot, (.030 * k, .025 * k, .022 * k), "sky", subdiv=1, smooth=True))
    for dx, dy in ((.034, -.070), (-.020, -.078)):
        p.on("Chest", m.tube(m.add(knot, (0, 0, .004)), m.add(knot, (dx * k, dy * k, .010)), .009 * k, "sky", segments=6, r1=.020 * k))
    baby = little_head("skin_dark", .150, lambda q: cropped(q, thick=.009, brow=.76))
    m.rotate(m.rotate(baby, "x", 10), "y", 62)
    scaled(p, "Chest", m.move(baby, .022, 1.292, -.232))
    for s in (1, -1):                                         # two small feet look out at the sides
        x, y, z = on_chest(p, s * 76, 1.030, .050)
        foot = m.blob((0, 0, .022), (.022, .021, .040), "skin_dark", subdiv=1, smooth=True) + m.tube((-s * .02, .012, -.050), (0, 0, .004), .0185, "cream", segments=8)
        scaled(p, "Spine", m.move(m.rotate(m.rotate(foot, "x", -28), "y", s * 22), x / k, y / k, z / k))
    return p


class Little(Person):
    """So small that a school chair is too high: sits on a low stool or a step of 20 cm."""
    def __init__(self, *a, **k):
        try:
            super().__init__(*a, **k)
        finally:                                              # the seat belongs to the body, not to the clothes
            own = dict(vars(motion), seat_height=lambda who: .20)
            self.clips["sit"] = types.FunctionType(motion.sit.__code__, own, "sit", motion.sit.__defaults__)(self)
            self.chin -= .014                                 # a short soft neck

    # a round head: full cheeks, a short chin, a high forehead
    WIDE = [(0, .040), (.05, .063), (.13, .083), (.27, .099), (.42, .104), (.58, .105), (.72, .100), (.84, .084), (.93, .057), (.98, .030), (1, 0.0)]
    FRONT = [(0, .050), (.05, .068), (.13, .080), (.27, .087), (.42, .091), (.55, .097), (.72, .096), (.84, .079), (.93, .053), (.98, .028), (1, 0.0)]
    BACK = [(0, .010), (.05, .030), (.13, .058), (.27, .086), (.42, .106), (.58, .114), (.72, .111), (.84, .094), (.93, .064), (.98, .033), (1, 0.0)]
    LOW = [(0, 0), (.18, .175), (.30, .270), (.40, .335), (.475, .400), (.572, .505), (.76, .74), (1, 1)]          # the face sits lower on the head

    def skull(self, a, t, out=0.0):
        return super().skull(a, bow(self.LOW, t), out)

    def head(self, eye=1.22, flat=.62, **k):
        super().head(brows="wood_dark", **k)
        mids = {}
        for f in self.nodes[self.name]:
            if f.sw in ("black", "sign_white") and self.rigid.get(f.part) == "Head":
                mids.setdefault(f.pts[0][0] > 0, []).extend(f.pts)
        for f in self.nodes[self.name]:
            if f.tone == .02:                                 # a small nose
                f.pts = [(x * .92, y, z - (1 - flat) * max(0.0, z - self.nose_from(y))) for x, y, z in f.pts]
            elif f.sw in ("black", "sign_white") and self.rigid.get(f.part) == "Head":
                pts = mids[f.pts[0][0] > 0]                   # big eyes
                c = [(min(v[i] for v in pts) + max(v[i] for v in pts)) / 2 for i in range(3)]
                f.pts = [(c[0] + (x - c[0]) * eye, c[1] + (y - c[1]) * eye, z) for x, y, z in f.pts]
        return self

    def nose_from(self, y):
        """How far to the front the face is at this height."""
        t = max(0.0, min(1.0, (y - self.chin) / self.head_high))
        return bow(self.FRONT, t) * self.head_high / .255 + .004


def toddler():
    p = Little("people_toddler_a", height=.87, head=.205, wide=1.16, deep=1.26, belly=.052, limb=1.24, shoulders=.92, skin="skin_mid", pace=.62)
    p.head(smile=1.7)
    cropped(p, "black", thick=.012, brow=.76)
    k = p.head_high / .255
    for s in (1, -1):
        c = p.skull(s * 104, .80, .021 * k)                 # two small buns low at the sides, each in an orange band
        p.on("Head", m.blob(c, (.029 * k,) * 3, "black", subdiv=1, jitter=.04, seed=3, smooth=True), m.blob(p.skull(s * 104, .80, -.002 * k), (.028 * k,) * 3, "orange", subdiv=1, smooth=True))
    p.shoes("orange", "sign_white", high=.115, wide=1.12)
    p.legs("sign_white", low=.10, ease=.012, high=.40)
    p.legs("teal", low=.27, ease=.036, bands={.27: "sky", .33: "teal"})
    p.seat("teal", ease=.014, under=.92)
    p.trunk("teal", low=.84, high=1.43, ease=.036, bands={.84: "teal", 1.30: "sky"}, extra=(1.30,))
    p.arms("sky", to=.235, ease=.012, flare=.022, cuff="teal")
    rows = [([on_chest(p, a, y, .062) for a in (-22, -8, 8, 22)] + [on_chest(p, a, y, .026) for a in (22, 8, -8, -22)], p.trunk_follows(y), None) for y in (1.055, 1.12, 1.20)]
    p.loft(rows, "sky")                                       # a pocket on the front of the romper
    return p


def expectant():
    p = Person("people_pregnant_a", height=1.67, wide=1.02, deep=1.02, bust=.034, hips=1.10, limb=1.0, shoulders=.96, skin="skin_deep", pace=.80)
    plain = p.trunk_at

    def rounded(y):
        w, f, b = plain(y)
        q = max(0.0, 1 - abs(y - 1.055) / (.235 if y > 1.055 else .185))
        q = .5 - .5 * math.cos(math.pi * q ** (.8 if y > 1.055 else .9))
        return w * (1 + .05 * q), f + .112 * q, b
    p.trunk_at = rounded
    p.head(smile=1.4)
    cropped(p, thick=.012, brow=.73)
    bun(p, "black", r=.058, t=.88)
    earrings(p, "yellow")
    p.legs(p.skin, low=.08, ease=.004, high=.50)
    p.shoes("maroon", "charcoal", high=.085)
    p.skirt("orange", low=.36, high=1.04, hem=.222, ease=.020, wave=.028, under=.90, bands={.36: "yellow", .40: None})
    p.trunk("orange", low=.86, high=1.43, ease=.022, bands={.86: "orange", 1.175: "yellow", 1.195: "orange", 1.35: neckline(p.skin, "orange"), 1.385: p.skin}, extra=(.90, .94, .98, 1.02, 1.065, 1.135, 1.175, 1.195))
    soft_elbows(p)
    p.arms("orange", to=.255, ease=.020, flare=.016, cuff="yellow")
    k = p.k
    for name, pose in everywhere(p, ("idle", "walk", "run")):         # one hand rests on the round belly
        if name != "run":
            moves = motion.world(p.joints, pose)
            spot = motion.place(moves, "Spine", m.mul((.118, 1.075, p.trunk_at(1.05)[1] + .040), k))
            motion.reach(p, pose, "Left", spot, (.8, -.6, -.4), (-.92, -.16, .16), (0, -.25, -1))
    p.lap = .010
    p.clips["sit"] = motion.sit(p)
    p.stand = p.clips["idle"]["frames"][0]
    return p


# ---------------------------------------------------------------- care
def health_worker():
    p = Person("people_health_worker_a", height=1.72, wide=.98, deep=1.0, limb=.97, skin="skin_warm")
    p.head(smile=1.4)
    cropped(p, thick=.010)
    glasses(p)
    brimmed(p, "cream", band="teal", brim=.076, dip=.024, high=.024, base=.020)
    hands(p, Left=dict(r=.006))
    outfit(p, "jac", "charcoal", "wood", "black", sleeve=.235, neck="sign_white", cuff="jac_deep")
    collar(p, "jac_deep", r=.012)
    k = p.k                                                   # a plain bag across the chest
    path = [m.mul((.088, 1.412, -.045), k), on_chest(p, 24, 1.400, .024), on_chest(p, -4, 1.25, .034), on_chest(p, -42, 1.06, .032), on_chest(p, -84, .965, .036)]
    back_ = [m.mul((.088, 1.412, -.045), k), on_chest(p, 156, 1.36, .026), on_chest(p, 184, 1.23, .030), on_chest(p, 222, 1.06, .030), on_chest(p, 262, .965, .036)]
    p.on("Chest", m.path_tube(path, .010 * k, "tank_green", sides=6), m.path_tube(back_, .010 * k, "tank_green", sides=6))
    g = m.box(-.036, .036, -.120, .062, -.120, .115, "tank_green", bevel=.014) + m.box(-.060, -.028, -.030, .076, -.136, .131, "leaf", bevel=.010) + m.box(-.072, -.050, -.046, -.016, -.016, .012, "galv", bevel=.003)
    p.on("Hips", m.move([m.Face([m.mul(v, k) for v in f.pts], f.sw, f.tone, f.mat, f.smooth, f.part) for f in g], -.226 * k, .925 * k, -.085 * k))
    # a clipboard held by its edge, tilted so it can be read
    edge = lambda x, q: [(x, y, z) for y, z in ((.024 - q, -.150 + q), (.024 - q, .165 - q), (-.232 + q, .165 - q), (-.232 + q, -.150 + q))]
    g = loft([edge(.0085, 0), edge(-.0135, 0), edge(-.0135, .022)], "wood", ends=("wood", "sign_white"), smooth=False)
    g += m.box(-.043, -.0115, -.150, -.060, .100, .140, "steel", bevel=.004) + m.tube((-.0200, -.185, -.060), (-.0200, -.160, .050), .0085, "blue", segments=6)
    held(p, "Left", g)
    way = frame(((0, -1, 0), (-1, 0, 0)), ((-.80, -.05, .59), (-.28, .735, -.315)))
    for name, pose in everywhere(p):
        top = motion.place(motion.world(p.joints, pose), "Chest", m.mul((.215, 1.030, .300), k))
        grab(p, pose, "Left", top, way, (.6, -1, -.5))
    for pose in p.clips["sit"]["frames"]:
        grab(p, pose, "Left", m.mul((.205, .800, .330), k), way, (.7, -.8, -.5))
    p.stand = p.clips["idle"]["frames"][0]
    return p


def kitbag():
    """A bag with a white band woven in."""
    rows = []
    for y, q in ((-.335, .80), (-.315, 1), (-.248, 1.02), (-.200, 1.02), (-.110, 1), (-.088, .80)):
        x, z = .082 * q, .180 * (1 - (1 - q) * .5)
        rows.append([(a * x, y, b * z) for a, b in ((1, -.90), (1, .90), (.75, 1), (-.75, 1), (-1, .90), (-1, -.90), (-.75, -1), (.75, -1))])
    return loft(rows, "tank_green", lambda i, k: "sign_white" if i == 2 else "tank_green")


def paramedic():
    p = Person("people_paramedic_a", height=1.70, wide=1.0, bust=.020, hips=1.03, limb=1.0, skin="skin_deep")
    p.head(smile=1.1)
    cropped(p, thick=.013, brow=.74)
    bun(p, "black", r=.040, t=.52)
    hands(p, Left=dict(r=.012, palm="sky"))
    p.legs("navy", low=.07, ease=.022, bands={.07: "navy", .33: "reflect", .39: None})
    p.seat("navy", ease=.004, under=.88)
    p.shoes("black", "rubber", high=.13)
    reflect_vest(p, "lime", "navy", sleeve=.225)
    g = kitbag()
    g += m.box(.070, .106, -.322, -.268, -.110, .110, "tank_green", bevel=.012) + m.box(-.106, -.070, -.322, -.268, -.110, .110, "tank_green", bevel=.012)
    for s in (1, -1):
        g += m.path_tube([(s * .060, -.100, -.105), (s * .040, -.040, -.070), (0, 0, -.052), (0, 0, .052), (s * .040, -.040, .070), (s * .060, -.100, .105)], .0095, "charcoal", sides=6)
    held(p, "Left", g)
    carried(p, out=.095, ahead=.015, seated=(.360, .400, .02))
    spread(p, 5)
    return p


# ---------------------------------------------------------------- on the road
def flag(p, side, sw="red"):
    """A plain red flag on a short stick: how road works stop the cars."""
    s = side_of(side)
    held(p, side, m.tube((0, 0, -.110), (0, 0, .110), .0095, "wood", segments=8) + m.tube((0, 0, .410), (0, 0, .430), .0095, "wood", segments=8) + m.blob((0, 0, .432), (.015, .015, .015), "wood", subdiv=1, smooth=True) + m.tube((0, 0, .103), (0, 0, .416), .0185, sw, segments=8))
    grid = []
    for i in range(8):                                        # the cloth streams out and back, clear of the arm and below the face
        q = i / 7
        fold = .020 * math.sin(q * 7.4) * min(1.0, q * 3)
        grid.append([(s * (.006 + .165 * q + fold * (1 + .5 * j / 4)), .010 + .235 * q, .402 - .071 * j - .050 * q ** 1.6 - .012 * j * q) for j in range(5)])
    held(p, side, sheet(grid, .012, sw))


def road_worker():
    p = Person("people_roadworker_a", height=1.69, wide=1.05, bust=.024, hips=1.05, limb=1.04, skin="skin_dark")
    p.head(smile=1.0)
    braids(p, "black")
    hard_hat(p, "sign_white")
    hands(p, Left=dict(r=.0095, palm="ochre", finger="ochre"))
    plain = p.arms

    def gloved(*a, **k):                                      # both hands wear a glove, no bare wrist under the sleeve
        own, p.skin = p.skin, "ochre"
        plain(*a, **k)
        p.skin = own
    p.arms = gloved
    p.legs("charcoal", low=.07, ease=.022, bands={.07: "charcoal", .40: "reflect", .45: None})
    p.seat("charcoal", ease=.004, under=.88)
    p.shoes("ochre", "rubber", high=.13)
    reflect_vest(p, "orange", "sky", sleeve=.485)
    flag(p, "Left")
    k = p.k
    way = frame(THUMB_UP, ((.17, .97, .16), (-.10, -.05, 1)))
    for name, pose in everywhere(p):
        spot = motion.place(motion.world(p.joints, pose), "Chest", m.mul((.192, .915, .268), k))
        grab(p, pose, "Left", spot, way, (.45, -1, -.45))
    for pose in p.clips["sit"]["frames"]:
        grab(p, pose, "Left", m.mul((.285, .600, .170), k), frame(THUMB_UP, ((.62, .72, .30), (-.20, -.25, 1))), (.6, -.5, -.9))
    spread(p, 12)
    p.stand = p.clips["idle"]["frames"][0]
    return p


def refuse_collector():
    p = Person("people_collector_refuse_a", height=1.77, wide=1.05, deep=1.02, limb=1.04, shoulders=1.04, skin="skin_light")
    p.head(brows="wood_dark", smile=1.2)
    cropped(p, "wood_dark", thick=.010)
    beard(p, "wood_dark")
    flat_cap(p, "navy")
    hands(p, Left=dict(r=.011, palm="orange"))
    plain = p.hand

    def gloved(side):
        old = p.skin
        p.skin = "orange"                                     # both hands wear a glove
        plain(side)
        p.skin = old
    p.hand = gloved
    p.legs("lime", low=.07, ease=.024, bands={.07: "lime", .36: "reflect", .41: "lime"})
    p.seat("lime", ease=.004, under=.88)
    p.shoes("charcoal", "rubber", high=.13)
    p.trunk("lime", low=.88, high=1.43, ease=.026, bands={.88: "lime", 1.13: "navy", 1.19: "lime", 1.35: neckline("sign_white", "lime"), 1.385: front(20, "sign_white", "lime")}, extra=(1.13, 1.19))
    p.skin, own = "orange", p.skin                            # no bare wrist between the sleeve and the glove
    p.arms("lime", to=.492, ease=.019, cuff="navy")
    p.skin = own
    collar(p, "navy", r=.014, off=.010)
    levels = [(-.560, .060, .104), (-.548, .084, .146), (-.500, .100, .180), (-.420, .104, .190), (-.330, .098, .177), (-.240, .080, .140), (-.160, .058, .078), (-.095, .024, .030), (-.050, .014, .016), (-.012, .012, .020)]
    g = bag(levels, (0, 0, 0), "black", 18, 2.5, .05, 7) + m.lathe([(.012, -.012), (.021, -.012), (.021, .010), (.012, .010)], 8, "yellow", at=(0, -.060, 0))
    g += bag([(-.016, .012, .022), (.016, .013, .030), (.040, .020, .050), (.052, .012, .036)], (0, 0, 0), "black", 12, 2.2, .10, 4)
    held(p, "Left", g)
    carried(p, out=.105, ahead=.0, seated=(.400, .590, .0))
    spread(p, 6)
    return p


def reclaimer():
    p = Person("people_reclaimer_a", height=1.75, wide=1.06, deep=1.02, shoulders=1.07, limb=1.06, skin="skin_mid")
    p.head(smile=1.1)
    cropped(p, thick=.009)
    brimmed(p, "sand", band="blue", brim=.092, dip=.022, high=.026, base=.018)
    hands(p, Left=dict(r=.016, palm="yellow"))
    plain = p.hand

    def gloved(side):
        old = p.skin
        p.skin = "yellow"
        plain(side)
        p.skin = old
    p.hand = gloved
    p.legs("navy", low=.10, ease=.022)
    p.seat("navy", ease=.004, under=.88)
    p.shoes("wood", "rubber", high=.17)
    soft_elbows(p)
    reflect_vest(p, "orange", "blue", sleeve=.225)
    # a clean woven bag on the back, full of bottles and card, on one broad strap
    levels = [(.800, .150, .110), (.815, .195, .140), (.900, .225, .165), (1.060, .235, .172), (1.220, .222, .162), (1.330, .200, .146), (1.350, .196, .143)]
    at = (-.030, 0, -.298)
    g = bag(levels, at, "sign_white", 24, 3.2, .02, 6)
    rim = [m.add((.199 * math.copysign(abs(math.cos(q)) ** .625, math.cos(q)), 1.350, .146 * math.copysign(abs(math.sin(q)) ** .625, math.sin(q))), at) for q in (math.tau * i / 24 for i in range(24))]
    g += ring(rim, .027, "blue", 6)
    bottle = lambda x, z, y, r, sw, cap, lean, turn: m.move(m.rotate(m.rotate(m.lathe([(0, -.16), (r, -.16), (r, .02), (r * .86, .045), (r * .36, .085), (r * .36, .100), (r * .46, .100), (r * .46, .122), (0, .122)], 8, sw, colours=[sw] * 6 + [cap] * 3), "x", lean), "y", turn), x + at[0], y, z + at[2])
    for spec in ((-.110, .020, 1.385, .040, "sky", "blue", 14, 60), (-.020, -.050, 1.400, .038, "lamp_green", "sign_white", -12, 20), (.060, .035, 1.380, .042, "galv", "red", 16, -40), (.125, -.045, 1.375, .036, "sky", "sign_white", 18, 100), (-.080, -.080, 1.372, .038, "jac", "sign_white", -16, 0)):
        g += bottle(*spec)
    g += m.move(m.rotate(m.box(-.075, .075, -.150, .105, -.006, .006, "sand"), "z", 9), .030 + at[0], 1.390, .085 + at[2])
    for path in ([(.070, 1.300, -.160), (.080, 1.395, -.110), (.098, 1.414, -.030), (.112, 1.380, .062), (.122, 1.300, .146), (.148, 1.180, .150), (.196, 1.060, .060), (.208, 1.010, -.050), (.190, .990, -.125), (.166, .985, -.158)],):
        g += m.path_tube(path, .0155, "blue", sides=8)
    turn = lambda v: math.copysign(abs(v) ** (2 / 3.2), v)    # the same strap goes on round the bag and comes back to itself
    g += ring([m.add((.234 * turn(math.cos(q)), .985, .173 * turn(math.sin(q))), at) for q in (math.tau * i / 28 for i in range(28))], .0155, "blue", 6)
    scaled(p, "Chest", g)
    hold_at(p, "Left", "Chest", (.196, 1.060, .064), (-.20, .75, .60), (-1, -.10, -.10), (1, -1.5, -.2))
    spread(p, 5)
    return p


def electrician():
    p = Person("people_electrician_a", height=1.68, wide=1.0, bust=.022, hips=1.05, limb=.98, skin="skin_warm")
    p.head(smile=1.2)
    cropped(p, "wood_dark", thick=.013, brow=.74)
    k = p.head_high / .255                                    # a plait that hangs behind
    for i, r in enumerate((.021, .022, .020, .017)):
        q = p.skull(180, .30, .020 * k)
        p.on("Head", m.blob(m.add(q, (0, (-.034 * i) * k, (-.010 - .004 * i) * k)), (r * k, .024 * k, r * k), "wood_dark", subdiv=1, smooth=True))
    hard_hat(p, "blue")
    glasses(p, "galv_dark")
    hands(p, Left=dict(r=.022))
    p.legs("bark", low=.07, ease=.022)
    p.seat("bark", ease=.004, under=.89)
    p.shoes("wood_dark", "rubber", high=.13)
    p.trunk("sky", low=.89, high=1.43, ease=.017, bands={.89: "sky", 1.35: neckline("sign_white", "sky"), 1.385: front(20, "sign_white", "sky")})
    p.arms("sky", to=.330, ease=.021, cuff="blue")
    collar(p, "blue", r=.013)
    belt(p, "wood_dark", r=.018, off=.030)
    q = p.k                                                   # a tool belt: two pouches, screwdrivers, pliers
    for a, tools in ((-62, (("red", -.030), ("yellow", .006), ("lamp_green", .038))), (62, (("orange", -.018), ("orange", .018)))):
        c = on_chest(p, a, .915, .052)
        g = m.box(-.052, .052, -.085, .030, -.024, .026, "wood", bevel=.010) + m.box(-.046, .046, -.078, -.004, .018, .046, "wood", bevel=.010)
        for sw, x in tools:
            g += m.tube((x, -.020, 0), (x, .036, 0), .0045, "steel", segments=5) + m.lathe([(0, .030), (.010, .030), (.0125, .045), (.0115, .078), (.006, .088), (0, .088)], 8, sw, at=(x, 0, 0))
        g = m.rotate([m.Face([m.mul(v, q) for v in f.pts], f.sw, f.tone, f.mat, f.smooth, f.part) for f in g], "y", a * .80)
        p.on("Hips", m.move(g, *c))
    g = []                                                    # a coil of cable in the hand, held together by two ties
    for i, (r, z) in enumerate(((.118, -.018), (.126, .002), (.120, .020))):
        g += ring([(z * .9 + .003 * math.sin(3 * t), -r - .004 + r * math.cos(t), 1.0 * r * math.sin(t)) for t in (math.tau * j / 22 + i for j in range(22))], .0105, "orange", 5)
    for t in (-2.0, 2.0):
        g += m.move(m.rotate(m.box(-.032, .032, -.020, .020, -.009, .009, "charcoal", bevel=.004), "x", -math.degrees(t)), 0, -.125 + .1215 * math.cos(t), .1215 * math.sin(t))
    held(p, "Left", g)
    carried(p, out=.085, ahead=.015, seated=(.330, .420, .03))
    return p


# ---------------------------------------------------------------- and more work
def game_guide():
    p = Person("people_game_guide_a", height=1.80, wide=1.02, deep=1.0, shoulders=1.05, limb=1.02, skin="skin_deep")
    p.head(smile=1.3)
    cropped(p, thick=.009)
    brimmed(p, "thatch", band="wood_dark", brim=.080, dip=.012, high=.028, base=.018)
    p.legs(p.skin, low=.30, ease=0, high=.66)
    p.legs("cream", low=.13, ease=.019, high=.42)
    p.legs("thatch", low=.565, ease=.030)
    p.seat("thatch", ease=.004, under=.89)
    p.shoes("wood", "wood_dark", high=.165)
    p.trunk("sand", low=.89, high=1.43, ease=.020, bands={.89: "sand", 1.35: neckline(p.skin, "sand"), 1.385: front(20, p.skin, "sand")})
    p.arms("sand", to=.240, ease=.019, flare=.012, cuff="thatch")
    collar(p, "thatch", r=.014)
    belt(p, "wood_dark", y=.950, r=.015, off=.026)
    k = p.k
    for s in (1, -1):                                         # two chest pockets with flaps
        rows = [([on_chest(p, s * 30 + a, y, .038) for a in (-12, 0, 12)] + [on_chest(p, s * 30 + a, y, .014) for a in (12, 0, -12)], p.trunk_follows(y), None) for y in (1.215, 1.268)]
        p.loft(rows, "sand")
        rows = [([on_chest(p, s * 30 + a, y, .060) for a in (-13, 0, 13)] + [on_chest(p, s * 30 + a, y, .014) for a in (13, 0, -13)], {"Chest": 1.0}, None) for y in (1.262, 1.290)]
        p.loft(rows, "thatch")
        p.on("Chest", m.path_tube([m.mul((s * .064, 1.425, -.060), k), m.mul((s * .080, 1.402, .030), k), on_chest(p, s * 20, 1.320, .038), on_chest(p, s * 9, 1.205, .054)], .0062 * k, "black", sides=6))
    z = on_chest(p, 0, 1.17, .030)[2] / k                     # field glasses on a cord
    g = []
    for s in (1, -1):
        g += m.lathe([(0, -.050), (.022, -.050), (.024, -.044), (.024, .012), (.030, .030), (.030, .056), (.024, .056), (.024, .050), (0, .050)], 9, "black", at=(s * .034, 0, 0), axis="y", colours=["charcoal"] + ["black"] * 6 + ["glass"])
    g += m.box(-.016, .016, -.026, .022, -.012, .012, "charcoal", bevel=.004) + m.tube((0, .018, 0), (0, .034, 0), .009, "black", segments=7)
    scaled(p, "Chest", m.move(m.rotate(g, "x", 172), 0, 1.165, z + .024))
    c = on_chest(p, 96, .905, .052)                           # a water bottle on the belt
    p.on("Hips", m.lathe([(0, -.095 * k), (.036 * k, -.095 * k), (.038 * k, -.088 * k), (.038 * k, .050 * k), (.020 * k, .070 * k), (.020 * k, .090 * k), (0, .090 * k)], 10, "tank_green", at=c, colours=["tank_green"] * 4 + ["black", "black"]))
    return p


def shopkeeper():
    p = Person("people_shopkeeper_a", height=1.62, wide=1.10, deep=1.12, bust=.030, belly=.020, hips=1.10, limb=1.02, skin="skin_light")
    p.head(brows="ash", smile=1.5)
    cropped(p, "ash", thick=.016, brow=.74, side=.56)
    bun(p, "ash", r=.046, t=.78)
    earrings(p, "yellow")
    p.legs("charcoal", low=.05, ease=.018)
    p.seat("charcoal", ease=.004, under=.88)
    p.shoes("black", "sign_white")
    p.trunk("sky", low=.88, high=1.43, ease=.017, bands={.88: "sky", 1.35: neckline(p.skin, "sky"), 1.385: front(20, p.skin, "sky")})
    p.arms("sky", to=.330, ease=.016, flare=.006, cuff="cream")
    collar(p, "cream", r=.012)
    apron(p, "maroon", "wood")
    k = p.head_high / .255                                    # a pencil behind the ear, a small order book in the pocket
    a, b = m.add(p.skull(-66, .640, .017 * k), (0, 0, .018 * k)), m.add(p.skull(-128, .545, .016 * k), (0, 0, -.012 * k))
    d = m.norm(m.sub(b, a))
    on = lambda q: m.add(a, m.mul(d, q * k))
    p.on("Head", m.tube(on(0), on(-.018), .0062 * k, "cream", segments=6, r1=.0008 * k), m.tube(on(-.001), on(.125), .0062 * k, "orange", segments=6), m.tube(on(.124), on(.140), .0066 * k, "pink", segments=6))
    c = on_chest(p, -18, .992, .060)
    p.on("Hips", m.box(c[0] - .034, c[0] + .034, c[1] - .040, c[1] + .036, c[2] - .030, c[2] - .012, "teal", bevel=.002))
    return p


def lifeguard():
    p = Person("people_lifeguard_a", height=1.80, wide=1.02, deep=.98, shoulders=1.08, limb=1.03, skin="skin_dark")
    p.head(smile=1.3)
    cropped(p, thick=.008)
    hands(p, Left=dict(r=.011))
    p.legs(p.skin, low=.060, ease=.0, high=.70)
    p.legs("red", low=.560, ease=.030)
    p.seat("red", ease=.006, under=.87)
    p.shoes(p.skin, p.skin, high=.075, wide=.96)
    p.trunk("sign_white", low=.88, high=1.43, ease=.017, bands={.88: "red", .905: "sign_white", 1.35: neckline(p.skin, "sign_white"), 1.385: p.skin}, extra=(.905,))
    p.arms("sign_white", to=.075, ease=.014)
    k = p.k
    for s in (1, -1):                                         # a whistle on a cord
        p.on("Chest", m.path_tube([m.mul((s * .060, 1.425, -.060), k), m.mul((s * .076, 1.402, .030), k), on_chest(p, s * 17, 1.30, .024), on_chest(p, s * 3, 1.215, .024)], .0055 * k, "blue", sides=6))
    c = on_chest(p, 0, 1.198, .018)
    p.on("Chest", m.tube(m.add(c, (-.020, .0, 0)), m.add(c, (.012, 0, 0)), .012, "yellow", segments=8), m.box(c[0] + .004, c[0] + .036, c[1] + .001, c[1] + .012, c[2] - .008, c[2] + .008, "yellow", bevel=.002))
    # a rescue float: a long buoy with three grips and its line
    y = -.115
    g = m.lathe([(0, -.345), (.030, -.340), (.058, -.315), (.082, -.255), (.092, -.170), (.092, -.110), (.092, .110), (.092, .170), (.082, .255), (.058, .315), (.030, .340), (0, .345)], 12, "orange", at=(0, y, 0), axis="z", colours=["orange"] * 4 + ["sign_white", "orange", "sign_white"] + ["orange"] * 4)
    g += m.path_tube([(0, y + .085, -.085), (0, -.006, -.066), (0, 0, -.050), (0, 0, .050), (0, -.006, .066), (0, y + .085, .085)], .0105, "charcoal", sides=8, up=(1, 0, 0))
    for s in (1, -1):
        g += m.path_tube([(s * .083, y, -.075), (s * .118, y, -.062), (s * .118, y, .062), (s * .083, y, .075)], .0095, "charcoal", sides=6, up=(0, 1, 0))
    held(p, "Left", g)
    carried(p, out=.095, ahead=.03, seated=(.365, .400, .06))
    spread(p, 5)
    return p


def graduate():
    p = Person("people_graduate_a", height=1.70, wide=1.0, bust=.022, hips=1.04, limb=.97, skin="skin_dark")
    p.head(smile=1.8)
    braids(p, "black")
    earrings(p)
    k = p.head_high / .255
    low = lambda a: .735 - .10 * (1 - math.cos(math.radians(a))) / 2
    p.shell(low, lambda t: .018, "black")                     # the cap: a close crown and a square board with a tassel
    top = p.skull(0, 1.0)[1] + .020 * k
    p.on("Head", m.move(m.rotate(m.rotate(m.box(-.118 * k, .118 * k, -.006 * k, .006 * k, -.118 * k, .118 * k, "black", bevel=.002), "y", 45), "x", 4), 0, top, -.006 * k))
    p.on("Head", m.lathe([(0, .002), (.012 * k, .002), (.010 * k, .016 * k), (0, .018 * k)], 8, "yellow", at=(0, top, -.006 * k)))
    p.on("Head", m.path_tube([(0, top + .013 * k, -.006 * k), (.060 * k, top + .011 * k, .030 * k), (.116 * k, top + .008 * k, .052 * k), (.126 * k, top - .014 * k, .056 * k), (.127 * k, top - .060 * k, .056 * k)], .0042 * k, "yellow", sides=6))
    p.on("Head", m.lathe([(0, 0), (.009 * k, 0), (.009 * k, -.012 * k), (.014 * k, -.060 * k), (0, -.062 * k)], 8, "yellow", at=(.127 * k, top - .052 * k, .056 * k)))
    hands(p, Left=dict(r=.017))
    p.legs(p.skin, low=.08, ease=.004, high=.50)
    p.shoes("maroon", "black", high=.085)
    p.skirt("teal", low=.40, high=1.02, hem=.176, ease=.006, under=.90)
    # the gown: open in front, wide at the hem, with wide sleeves
    gown = lambda i: "teal" if i in (0, 13) else "black"
    p.trunk("black", low=.88, high=1.43, ease=.028, bands={.88: gown, 1.385: p.skin})
    robe(p, "black")
    p.arms("black", to=.420, ease=.022, flare=.052)
    hood(p, "cream")
    held(p, "Left", m.lathe([(0, -.150), (.0165, -.150), (.0165, .150), (0, .150)], 10, "sign_white", axis="z", colours=["ash", "sign_white", "ash"]) + m.lathe([(.012, .060), (.031, .060), (.031, .078), (.012, .078)], 10, "red", axis="z"))
    carried(p, out=.075, ahead=.03, seated=None)
    for pose in p.clips["sit"]["frames"]:
        grab(p, pose, "Left", m.mul((.140, .690, .250), p.k), frame(THUMB_UP, ((-.75, .15, .6), (.45, -.5, .7))), (.8, -.3, -.6))
    return p


def robe(p, sw, low=.235, high=.98, open_=27.0):
    """The lower part of a gown: a thick cloth round the legs, open in front."""
    rows, ys = [], (low, .33, .42, .49, .56, .66, .76, .86, .93, high)
    turns = [open_ + (360 - 2 * open_) * i / 20 for i in range(21)]
    from kit.body import _key
    at = []
    for y in ys:
        q = max(0.0, min(1.0, (.93 - y) / (.93 - low)))
        w, f, b = p.trunk_at(max(y, .88))
        w, f, b = (v + (h - v) * q for v, h in ((w + .024, .250), (f + .024, .185), (b + .024, .205)))
        fold = lambda i: 1 + .035 * q * math.cos(i * math.pi)
        out = [around(a, w * fold(i), f * fold(i), b * fold(i), 2.1) for i, a in enumerate(turns)]
        inside = [around(a, (w - .012) * fold(i), (f - .012) * fold(i), (b - .012) * fold(i), 2.1) for i, a in enumerate(turns)]
        pts = [m.mul((x, y, z - .004), p.k) for x, z in out + inside[::-1]]
        rows.append((pts, {"Hips": 1.0}, None))
        at.append(y)
    faces = p.loft(rows, sw)
    part = faces[0].part
    n = len(rows[0][0])
    caps = faces[-2:]                                         # the two rims are strips, not lids
    p.nodes[p.name] = [f for f in p.nodes[p.name] if not (f is caps[0] or f is caps[1])]
    extra = []
    for row, turned in ((rows[0][0], True), (rows[-1][0], False)):
        for j in range(len(turns) - 1):
            q = [row[j], row[j + 1], row[n - 2 - j], row[n - 1 - j]]
            extra.append(m.Face(q[::-1] if turned else q, sw, 0.0, "main", True, part))
    want = m.newell(caps[0].pts)[1]
    if m.newell(extra[0].pts)[1] * want < 0:
        m.flip(extra)
    p.add(extra)
    soft = p.soft[part]
    for (pts, _, _), y in zip(rows, at):
        half = max(abs(v[0]) for v in pts)
        for v in pts:
            left = .5 + .5 * max(-1.0, min(1.0, v[0] / (half * .55)))
            out = {}
            for side, share in (("Left", left), ("Right", 1 - left)):
                if share <= .001:
                    continue
                follows = p.leg_follows(max(y, .13), side) if y < .94 else {"Hips": 1.0}
                if .62 < y < .94:
                    hip = (y - .62) / .32
                    follows = {"Hips": hip, side + "UpperLeg": 1 - hip}
                for bone, w in follows.items():
                    out[bone] = out.get(bone, 0.0) + w * share
            soft[_key(v)] = out


def hood(p, sw, out=.052, under=.018):
    """A flat band on the gown: it meets in a V on the chest, widens over the shoulders and becomes the hood on the back."""
    k, e = p.k, 2.35

    def face(x, y, off, way):                                 # on the front (way 1) or the back (-1) of the gown
        w, f, b = p.trunk_at(y)
        return (x, y, way * ((f if way > 0 else b) + off) * max(0.0, 1 - abs(x / (w + off)) ** e) ** (1 / e))

    def top(x, z, off):                                       # on the shoulder: the height of the gown there
        lo, hi = 1.20, 1.43
        for _ in range(24):
            y = (lo + hi) / 2
            w, f, b = p.trunk_at(y)
            lo, hi = (y, hi) if abs(x / w) ** e + abs(z / (f if z > 0 else b)) ** e < 1 else (lo, y)
        return (x, lo + off, z)

    def follows(y):
        c = table([(1.165, 0), (1.225, .6), (1.31, 1)], y)
        return {"Chest": c, "Spine": 1 - c} if c < 1 else {"Chest": 1.0}

    n = 5
    for s in (1, -1):
        rows = []
        for kind, a, b, more in ((1, (0, 1.150), (0, 1.085), 0), (1, (.022, 1.205), (.052, 1.160), 0), (1, (.044, 1.270), (.088, 1.235), 0), (1, (.060, 1.335), (.112, 1.310), .006), (1, (.066, 1.368), (.120, 1.345), .012),
                                 (0, (.070, .052), (.126, .040), .022), (0, (.074, -.010), (.130, -.010), .016), (0, (.072, -.064), (.134, -.052), .026),
                                 (-1, (.054, 1.360), (.126, 1.338), .022), (-1, (.032, 1.300), (.116, 1.250), .010), (-1, (0, 1.235), (.092, 1.175), .022), (-1, (0, 1.130), (.060, 1.105), .018), (-1, (0, 1.060), (.018, 1.062), 0)):
            up, low = [], []
            for i in range(n):
                q = i / (n - 1)
                u, v = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
                lift = more * (1 - q * q) if kind < 0 else more
                spot = (lambda off: top(s * u, v, off)) if kind == 0 else (lambda off: face(s * u, v, off, kind))
                rim = .003 if i in (0, n - 1) and not (u == 0) else 0.0
                up.append(spot((.014 if kind == 0 else out) + lift - rim))
                low.append(spot((-.016 if kind == 0 else under)))
            pts = [m.mul(v, k) for v in up + low[::-1]]
            rows.append((pts, follows(sum(v[1] for v in up) / n), None))
        p.loft(rows, sw)


THINGS = {
    "people_parent_baby_a": parent_baby, "people_toddler_a": toddler, "people_pregnant_a": expectant, "people_health_worker_a": health_worker,
    "people_paramedic_a": paramedic, "people_roadworker_a": road_worker, "people_collector_refuse_a": refuse_collector, "people_reclaimer_a": reclaimer,
    "people_electrician_a": electrician, "people_game_guide_a": game_guide, "people_shopkeeper_a": shopkeeper, "people_lifeguard_a": lifeguard,
    "people_graduate_a": graduate,
}
