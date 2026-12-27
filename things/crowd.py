"""More people, invented, on the same body as things/people.py. Any body, age and skin can do any job."""
import math

from kit import mesh as m
from kit.body import Person
from things.people import (afro, apron, beanie, beard, braids, brimmed, bun, collar, cropped, flat_cap, front, glasses, hard_hat,
                           long_hair, neckline, on_chest, reflect_vest, ring)


def outfit(p, top, trousers, shoes, sole="sign_white", sleeve=.225, neck=None, hem=None, cuff=None, bands=None, shoe_high=.115, tight=.020, open_neck=False):
    """Trousers, a shirt with a V or a closed neck, and shoes."""
    p.legs(trousers, low=.05, ease=.018)
    p.seat(trousers, ease=.004, under=.88)
    p.shoes(shoes, sole, high=shoe_high)
    rows = {.88: hem or top, .90: top}
    rows.update(bands or {})
    if neck:
        rows.update({1.35: neckline(neck, top), 1.385: neck if open_neck else front(20, neck, top)})
    p.trunk(top, low=.88, high=1.43, ease=tight, bands=rows, extra=tuple(k for k in rows if k not in (.88, 1.35, 1.385)))
    p.arms(top, to=sleeve, ease=.017 if sleeve < .4 else .014, flare=.012 if sleeve < .4 else 0.0, cuff=cuff)
    return p


def teacher():
    p = Person("people_teacher_a", height=1.65, wide=1.06, deep=1.06, bust=.026, hips=1.10, skin="skin_light")
    p.head(smile=1.2)
    braids(p, "black")
    glasses(p, "maroon")
    p.legs(p.skin, low=.08, ease=.004, high=.50)
    p.skirt("ochre", low=.33, high=1.06, hem=.225, ease=.014, under=.88, wave=.030)
    p.shoes("maroon", "charcoal", high=.085)
    p.trunk("teal", low=.88, high=1.43, ease=.020, bands={.88: "teal", 1.35: neckline("skin_light", "teal"), 1.385: "skin_light"})
    p.arms("teal", to=.330, ease=.015, flare=.006, cuff="ochre")
    k = p.k                                                   # a string of beads in one plain colour
    p.on("Chest", ring([on_chest(p, 360.0 * i / 18, 1.372 - .030 * math.cos(math.tau * i / 18), .016) for i in range(18)], .011 * k, "yellow", 5))
    return p


def doctor():
    p = Person("people_doctor_a", height=1.77, wide=.98, deep=.98, skin="skin_deep", shoulders=1.02)
    p.head(smile=1.0)
    cropped(p, thick=.009)
    glasses(p)
    p.legs("navy", low=.05, ease=.016)
    p.seat("navy", ease=.004, under=.88)
    p.shoes("black", "charcoal")
    p.skirt("sign_white", low=.72, high=1.05, hem=.212, ease=.026, under=.88)
    p.trunk("sign_white", low=.88, high=1.43, ease=.028, bands={.88: front(13, "sky", "sign_white"), 1.31: front(26, "sky", "sign_white"), 1.385: front(20, "sky", "sign_white")})
    p.arms("sign_white", to=.480, ease=.016)
    collar(p, "sign_white", r=.013)
    k = p.k                                                   # a stethoscope round the neck
    for s in (1, -1):
        p.on("Chest", m.path_tube([m.mul((s * .060, 1.425, -.062), k), m.mul((s * .080, 1.400, .030), k), on_chest(p, s * 24, 1.30, .042), on_chest(p, s * 13, 1.20, .044), on_chest(p, 0, 1.16, .046)], .0065 * k, "charcoal", sides=5))
    c = on_chest(p, 0, 1.12, .048)
    p.on("Chest", m.tube(on_chest(p, 0, 1.165, .046), c, .006 * k, "charcoal", segments=5), m.lathe([(0, -.006), (.022 * k, -.006), (.024 * k, 0), (.018 * k, .008), (0, .008)], 10, "steel", at=c, axis="z"))
    return p


def firefighter():
    p = Person("people_firefighter_a", height=1.74, wide=1.06, bust=.020, hips=1.04, limb=1.06, skin="skin_light")
    p.head(brows="wood_dark", smile=.9)
    cropped(p, "wood_dark", thick=.012)
    bun(p, "wood_dark", r=.034, t=.40)
    hard_hat(p, "red")
    outfit(p, "charcoal", "charcoal", "black", "rubber", sleeve=.485, tight=.030, cuff="reflect", shoe_high=.14,
           bands={.885: "reflect", .925: "charcoal", 1.13: "reflect", 1.17: "charcoal"})
    p.legs("reflect", low=.20, high=.26, ease=.037)
    collar(p, "charcoal", r=.017)
    return p


def rider():
    p = Person("people_delivery_rider_a", height=1.72, wide=.98, deep=.98, skin="skin_dark")
    p.head(smile=1.1)
    hard_hat(p, "sign_white")
    outfit(p, "orange", "charcoal", "black", sleeve=.480, tight=.026, bands={1.12: "reflect", 1.16: "orange"})
    collar(p, "charcoal", r=.015)
    k = p.k                                                   # the insulated box on the back
    box = m.box(-.21, .21, .98, 1.40, -.48, -.135, "sign_white", bevel=.03) + m.box(-.23, .23, 1.28, 1.31, -.50, -.115, "charcoal") + m.box(-.15, .15, 1.05, 1.09, -.50, -.47, "reflect")
    for s in (1, -1):
        box += m.path_tube([(s * .090, 1.36, -.14), (s * .092, 1.415, -.05), (s * .096, 1.396, .055), (s * .104, 1.30, .132), (s * .118, 1.17, .122), (s * .150, 1.08, .02), (s * .12, 1.05, -.14)], .014, "charcoal", sides=5)
    for f in box:
        f.pts = [m.mul(q, k) for q in f.pts]
    p.on("Chest", box)
    return p


def guard():
    p = Person("people_security_guard_a", height=1.69, wide=1.08, deep=1.06, bust=.026, hips=1.08, limb=1.02, skin="skin_deep")
    p.head(smile=.8)
    cropped(p, thick=.010)
    flat_cap(p, "charcoal")
    outfit(p, "ash", "charcoal", "black", "black", sleeve=.225, cuff="maroon", bands={.90: "ash"}, tight=.020)
    collar(p, "maroon", r=.013)
    k = p.k                                                   # belt, torch and a radio on the shoulder
    p.on("Hips", ring([on_chest(p, 360.0 * i / 16, .955, .028) for i in range(16)], .018 * k, "black", 6))
    a = on_chest(p, 84, .955, .050)
    p.on("Hips", m.tube(a, m.add(a, (0, -.15 * k, .01)), .017 * k, "charcoal", segments=7))
    c = on_chest(p, 42, 1.29, .030)
    p.on("Chest", m.box(c[0] - .022, c[0] + .022, c[1] - .045, c[1] + .04, c[2] - .014, c[2] + .020, "charcoal", bevel=.006), m.tube((c[0] + .012, c[1] + .03, c[2]), (c[0] + .012, c[1] + .11, c[2]), .005, "black", segments=5))
    return p


def student():
    p = Person("people_student_a", height=1.73, wide=.92, deep=.94, skin="skin_mid", limb=.94)
    p.head(smile=1.2)
    afro(p, size=.052)
    glasses(p)
    outfit(p, "yellow", "blue", "sign_white", "red", sleeve=.225, neck="skin_mid", bands={1.10: "sign_white", 1.17: "yellow"})
    collar(p, "yellow", r=.010)
    k = p.k                                                   # headphones round the neck, a bag on one shoulder
    p.on("Chest", ring([m.mul((.094 * math.sin(math.tau * i / 16), 1.425 - .020 * math.cos(math.tau * i / 16), .092 * math.cos(math.tau * i / 16) - .012), k) for i in range(16)], .010 * k, "charcoal", 6))
    for s in (1, -1):
        p.on("Chest", m.blob(m.mul((s * .070, 1.398, .070), k), (.026 * k, .034 * k, .028 * k), "red", subdiv=1, smooth=True))
    bag = m.box(-.02, .22, 1.02, 1.34, -.235, -.122, "tank_green", bevel=.028) + m.box(.02, .18, 1.04, 1.17, -.272, -.225, "charcoal", bevel=.016)
    bag += m.path_tube([(.110, 1.33, -.14), (.108, 1.418, -.05), (.106, 1.402, .055), (.112, 1.30, .130), (.126, 1.17, .120), (.158, 1.08, .02), (.15, 1.05, -.14)], .014, "charcoal", sides=5)
    for f in bag:
        f.pts = [m.mul(q, k) for q in f.pts]
    p.on("Chest", bag)
    return p


def runner():
    p = Person("people_runner_a", height=1.68, wide=.92, deep=.92, bust=.016, limb=.94, skin="skin_deep")
    p.head(smile=1.1)
    cropped(p, thick=.010)
    k = p.head_high / .255
    p.on("Head", ring([p.skull(360.0 * i / 18, .735 - .10 * (1 - math.cos(math.tau * i / 18)) / 2, .012) for i in range(18)], .012 * k, "orange", 6))
    p.arms()
    p.legs(p.skin, low=.085, ease=.002, bands={.085: "sign_white", .16: None}, high=.70)
    p.legs("purple", low=.63, ease=.026)
    p.seat("purple", ease=.006, under=.88)
    p.shoes("orange", "sign_white", high=.095)
    p.trunk("pink", low=.88, high=1.43, ease=.016, bands={.88: "pink", 1.35: neckline("skin_deep", "pink"), 1.385: "skin_deep"})
    for s in (1, -1):                                         # a blank race number front and back
        rows = [[on_chest(p, a if s > 0 else 180 + a, y, .024) for a in (-26, -13, 0, 13, 26)] + [on_chest(p, a if s > 0 else 180 + a, y, .008) for a in (26, 13, 0, -13, -26)] for y in (1.10, 1.17, 1.235)]
        p.loft([(r, {"Spine": .5, "Chest": .5}, None) for r in rows], "sign_white")
    return p


def schoolboy():
    p = Person("people_learner_b", height=1.42, head=.240, wide=.90, deep=.94, limb=.88, shoulders=.93, hips=.93, skin="skin_light")
    p.head(brows="ochre", smile=1.3)
    cropped(p, "ochre", thick=.013, brow=.74)
    p.legs(p.skin, low=.10, ease=.002, bands={.10: "charcoal", .40: "sign_white", .43: None}, high=.66)
    p.legs("ash", low=.56, ease=.027)
    p.seat("ash", ease=.004, under=.88)
    p.shoes("black", "black", high=.10)
    p.trunk("sign_white", low=.88, high=1.43, ease=.046)
    p.arms("sign_white", to=.225, ease=.018, flare=.012)
    collar(p, "sign_white", r=.014, off=.024)
    tie = []
    for y, half in ((1.12, 1.5), (1.16, 7), (1.22, 6.4), (1.28, 5.8), (1.33, 5.2), (1.375, 4.5), (1.392, 7), (1.415, 6)):
        tie.append(([on_chest(p, half, y, .036), on_chest(p, half, y, .068), on_chest(p, -half, y, .068), on_chest(p, -half, y, .036)], {"Chest": 1.0} if y > 1.2 else {"Spine": .6, "Chest": .4}, None))
    p.loft(tie, "teal")
    return p


def hairdresser():
    p = Person("people_hairdresser_a", height=1.70, wide=1.14, deep=1.12, bust=.034, belly=.014, hips=1.16, limb=1.08, skin="skin_dark")
    p.head(smile=1.5)
    long_hair(p, "maroon", to=.05, part=.72, thick=.020)
    outfit(p, "black", "pink", "sign_white", "pink", sleeve=.225, neck="skin_dark", open_neck=True)
    apron(p, "purple", "pink")
    c = on_chest(p, -20, 1.01, .072)                           # a comb in the pocket
    p.on("Hips", m.box(c[0] - .05, c[0] + .05, c[1] - .02, c[1] + .015, c[2] - .045, c[2] - .004, "yellow"))
    return p


def fisher():
    p = Person("people_fisher_a", height=1.75, wide=1.08, deep=1.10, belly=.024, limb=1.05, skin="skin_mid")
    p.head(brows="ash", smile=.9)
    cropped(p, "ash", thick=.010)
    beard(p, "ash")
    beanie(p, "blue", "navy")
    p.legs("yellow", low=.10, ease=.030)
    p.seat("yellow", ease=.010, under=.88)
    p.shoes("tank_green", "black", high=.17)
    p.trunk("navy", low=.88, high=1.43, ease=.020, bands={.88: "navy", 1.385: "navy"})
    p.arms("navy", to=.480, ease=.016, cuff="blue")
    p.trunk("yellow", low=.86, high=1.17, ease=.043)
    collar(p, "navy", r=.017)
    k = p.k                                                   # the braces of the oilskin trousers
    for s in (1, -1):
        p.on("Chest", m.path_tube([on_chest(p, s * 28, 1.15, .040), on_chest(p, s * 30, 1.30, .034), m.mul((s * .100, 1.408, .030), k), m.mul((s * .095, 1.415, -.055), k), on_chest(p, 180 - s * 28, 1.30, .034), on_chest(p, 180 - s * 26, 1.15, .040)], .013 * k, "yellow", sides=5))
    return p


def miner():
    p = Person("people_miner_a", height=1.73, wide=1.04, bust=.018, hips=1.04, limb=1.04, skin="skin_warm")
    p.head(smile=1.0)
    cropped(p, thick=.012)
    hard_hat(p, "sign_white")
    k = p.head_high / .255
    c = p.skull(0, .80, .040 * k)
    p.on("Head", m.lathe([(0, -.02 * k), (.020 * k, -.02 * k), (.024 * k, .012 * k), (0, .012 * k)], 10, "charcoal", at=c, axis="z"), m.blob(m.add(c, (0, 0, .013 * k)), (.017 * k, .017 * k, .008 * k), "lamp_white", subdiv=1, smooth=True))
    p.legs("orange", low=.12, ease=.024, bands={.12: "orange", .42: "reflect", .47: None})
    p.seat("orange", ease=.004, under=.88)
    p.shoes("black", "rubber", high=.17)
    reflect_vest(p, "orange", "orange", sleeve=.485)
    p.on("Hips", ring([on_chest(p, 360.0 * i / 16, .945, .032) for i in range(16)], .020 * p.k, "black", 6))
    a = on_chest(p, 150, .95, .060)
    p.on("Hips", m.box(a[0] - .06, a[0] + .06, a[1] - .06, a[1] + .06, a[2] - .03, a[2] + .03, "charcoal", bevel=.012))
    return p


def waiter():
    p = Person("people_waiter_a", height=1.71, wide=.94, deep=.94, limb=.94, skin="skin_mid")
    p.head(brows="black", smile=1.4)
    cropped(p, "black", thick=.014, brow=.76)
    outfit(p, "sign_white", "black", "black", "black", sleeve=.480)
    collar(p, "sign_white", r=.012)
    c = on_chest(p, 0, 1.385, .026)
    k = p.k
    bow = m.prism([(.004 * k, -.008 * k), (.046 * k, -.022 * k), (.046 * k, .022 * k), (.004 * k, .008 * k)], c[2] - .012 * k, c[2] + .010 * k, "red")
    p.on("Chest", m.move(bow + m.mirror_x(bow) + m.box(-.010 * k, .010 * k, -.011 * k, .011 * k, c[2] - .014 * k, c[2] + .014 * k, "red"), 0, c[1], 0))      # a bow tie
    apron(p, "charcoal", "red", low=.44)
    return p


def gardener():
    p = Person("people_gardener_a", height=1.66, wide=1.0, deep=1.02, limb=.98, skin="skin_light", belly=.016)
    p.head(brows="ash", smile=1.2)
    long_hair(p, "ash", to=.18, part=.74)
    brimmed(p, "leaf", band="yellow", brim=.078, dip=.024, high=.024, base=.026)
    outfit(p, "pink", "leaf_dark", "yellow", "tank_green", sleeve=.330, neck="skin_light", shoe_high=.17)
    collar(p, "pink", r=.010)
    return p


def manager():
    p = Person("people_businesswoman_a", height=1.72, wide=.96, deep=.96, bust=.020, hips=1.02, limb=.95, skin="skin_deep", shoulders=.98)
    p.head(smile=1.0)
    cropped(p, "black", thick=.008)
    p.legs("maroon", low=.05, ease=.020)
    p.seat("maroon", ease=.004, under=.88)
    p.shoes("black", "black", high=.09)
    p.trunk("maroon", low=.86, high=1.43, ease=.026, bands={.86: "maroon", 1.165: neckline("cream", "maroon"), 1.225: front(20, "cream", "maroon"), 1.385: front(20, "cream", "maroon")}, extra=(1.10,))
    p.arms("maroon", to=.480, ease=.015)
    collar(p, "maroon", r=.014)
    k = p.head_high / .255
    for s in (1, -1):
        p.on("Head", m.blob(p.skull(s * 92, .30, .012 * k), (.009 * k, .013 * k, .009 * k), "lamp_amber", subdiv=1, smooth=True))
    p.on("Spine", m.blob(on_chest(p, 0, 1.075, .030), (.011, .011, .008), "lamp_amber", subdiv=1, smooth=True))
    return p


def musician():
    p = Person("people_musician_a", height=1.76, wide=1.0, deep=1.0, skin="skin_dark", limb=1.0)
    p.head(smile=1.6)
    cropped(p, thick=.008)
    beard(p, "black")
    brimmed(p, "teal", band="orange", brim=.050, dip=.010, high=.030)
    p.legs("cream", low=.05, ease=.018)
    p.seat("cream", ease=.004, under=.86)
    p.shoes("wood", "wood_dark")
    stripes = {.86: "orange"}
    for i in range(7):                                        # a loose shirt in our own plain stripes
        stripes[round(.93 + i * .06, 3)] = ("teal", "yellow", "teal", "orange")[i % 4]
    stripes[1.35] = neckline("skin_dark", "teal")
    stripes[1.385] = front(20, "skin_dark", "teal")
    p.trunk("teal", low=.86, high=1.43, ease=.028, bands=stripes, extra=tuple(k for k in stripes if k not in (.86, 1.35, 1.385)))
    p.arms("teal", to=.260, ease=.022, flare=.014, cuff="orange")
    collar(p, "orange", r=.014, off=.020)
    return p


def girl():
    p = Person("people_child_b", height=1.14, head=.222, wide=.90, deep=.98, limb=.90, shoulders=.90, belly=.010, skin="skin_deep")
    p.head(smile=1.7)
    cropped(p, "black", thick=.012, brow=.73)
    k = p.head_high / .255
    for i, (a, t) in enumerate(((58, .90), (-58, .90), (120, .80), (-120, .80), (180, .62))):       # little puffs with ties
        c = p.skull(a, t, .024 * k)
        p.on("Head", m.blob(c, (.034 * k,) * 3, "black", subdiv=1, jitter=.04, seed=i, smooth=True), m.blob(p.skull(a, t, .006 * k), (.020 * k,) * 3, ("yellow", "pink")[i % 2], subdiv=1, smooth=True))
    p.legs(p.skin, low=.085, ease=.003, bands={.085: "yellow", .15: None}, high=.62)
    p.shoes("pink", "sign_white", high=.095)
    p.skirt("yellow", low=.46, high=1.04, hem=.250, ease=.020, wave=.040, under=.90, bands={.46: "pink", .52: None})
    p.trunk("yellow", low=.90, high=1.43, ease=.024, bands={.90: "pink", .95: "yellow", 1.35: neckline("skin_deep", "yellow"), 1.385: "skin_deep"}, extra=(.95,))
    p.arms("yellow", to=.190, ease=.022, flare=.020, cuff="pink")
    return p


THINGS = {
    "people_teacher_a": teacher, "people_doctor_a": doctor, "people_firefighter_a": firefighter, "people_delivery_rider_a": rider,
    "people_security_guard_a": guard, "people_student_a": student, "people_runner_a": runner, "people_learner_b": schoolboy,
    "people_hairdresser_a": hairdresser, "people_fisher_a": fisher, "people_miner_a": miner, "people_waiter_a": waiter,
    "people_gardener_a": gardener, "people_businesswoman_a": manager, "people_musician_a": musician, "people_child_b": girl,
}
