"""Large and hound silhouettes for the salon, drawn on the shared pixel grid."""

from PIL import ImageDraw, ImageOps

INK = "#513648"
EYE = "#352633"
GLINT = "#fff2d7"


def colors(name, dark, mid, light, accent):
    return dict(name=name, dark=dark, mid=mid, light=light, accent=accent)


BREEDS = {
    "golden-retriever": {
        "name": "Zlatý retrívr", "description": "Měkké uši, hustý límec a dlouhý prapor na ocase.",
        "palettes": [
            colors("Zlatá", "#aa6448", "#d38d51", "#f3ba75", "#ffdaa4"),
            colors("Smetanová", "#bb8a6e", "#e0b990", "#f8d9ac", "#ffe9ce"),
            colors("Měděná", "#844a44", "#b7674b", "#db915a", "#f1b16e"),
        ],
        "front": (15, 33, 17, 10, 16, 32, 26),
        "side": (18, 36, 20, 29, 8, 12, 24, 29),
        "ear": "flop", "tail": "plume", "coat": "long",
    },
    "doberman": {
        "name": "Dobrman", "description": "Úzký atletický trup, vysoké uši a rezavé obočí.",
        "palettes": [
            colors("Černá s pálením", "#48343e", "#5c4851", "#7d6465", "#da9365"),
            colors("Hnědá s pálením", "#654044", "#89564e", "#ad7460", "#edaa70"),
            colors("Modrá s pálením", "#485060", "#606d79", "#879199", "#d99e78"),
        ],
        "front": (17, 31, 19, 9, 17, 31, 26),
        "side": (19, 34, 19, 28, 9, 11, 24, 27),
        "ear": "point", "tail": "whip", "coat": "short",
    },
    "basset": {
        "name": "Baset", "description": "Dlouhé visící uši, nízké nohy a protáhlý hřbet.",
        "palettes": [
            colors("Trikolorní", "#70454c", "#bb794f", "#e9ba8d", "#fae2ba"),
            colors("Citronová", "#ab765c", "#d49d6a", "#efc696", "#fce9bf"),
            colors("Červenobílá", "#93564a", "#e6bd9a", "#f9dbc0", "#fff0d4"),
        ],
        "front": (16, 32, 24, 14, 16, 32, 29),
        "side": (17, 37, 25, 35, 7, 15, 23, 31),
        "ear": "long", "tail": "high", "coat": "short",
    },
    "bernese": {
        "name": "Bernský salašnický pes", "description": "Široké tlapy, bílá lysina a huňatý černý kožich.",
        "palettes": [
            colors("Uhlově černá", "#45343f", "#5a4650", "#80646a", "#f4d5b0"),
            colors("Kouřově hnědá", "#583c40", "#74514c", "#93716a", "#fce0b9"),
            colors("Břidlicová", "#474452", "#5f6376", "#85869b", "#f2d3bc"),
        ],
        "front": (12, 36, 16, 9, 14, 34, 27),
        "side": (16, 37, 16, 31, 6, 10, 25, 28),
        "ear": "flop", "tail": "plume", "coat": "long",
    },
    "bull-terrier": {
        "name": "Bulteriér", "description": "Vejčitá hlava, drobné oči a vztyčené trojúhelníkové uši.",
        "palettes": [
            colors("Bílá s plotnou", "#ad7e6c", "#d2ac92", "#f2d8b8", "#8b5752"),
            colors("Plavá", "#a3634c", "#cc8b5c", "#ebba8b", "#fce0b7"),
            colors("Žíhaná", "#6e4545", "#a3654d", "#c48a65", "#f6d7ab"),
        ],
        "front": (16, 32, 19, 8, 17, 31, 29),
        "side": (19, 35, 21, 30, 7, 9, 24, 30),
        "ear": "point", "tail": "whip", "coat": "short",
    },
}


def shade(color, multiplier):
    value = color.lstrip("#")
    return tuple(round(int(value[i:i + 2], 16) * channel) for i, channel in zip((0, 2, 4), multiplier))


def clip_palette(palette, look):
    if look != "wet":
        return palette
    return {**palette, **{
        key: shade(palette[key], (0.76, 0.78, 0.99)) for key in ("dark", "mid", "light", "accent")
    }}


def pose(motion, frame):
    if motion == "walk":
        return ((0, 2), (1, 0), (2, 0), (0, 1))[frame], -(frame % 2), 0
    if motion == "reaction":
        return ((0, 0), (1, 1), (0, 1), (0, 0))[frame], (0, -2, -1, 0)[frame], (0, -1, 1, 0)[frame]
    return (0, 0), (0, -1, 0, 0)[frame], 0


class Pixels:
    def __init__(self, image, palette):
        self.draw = ImageDraw.Draw(image)
        self.p = palette

    def poly(self, points, color="mid", outline=None):
        self.draw.polygon(points, fill=self.p.get(color, color), outline=outline)

    def line(self, points, color="dark"):
        self.draw.line(points, fill=self.p.get(color, color), width=1)

    def points(self, points, color="light"):
        self.draw.point(points, fill=self.p.get(color, color))

    def rect(self, box, color):
        self.draw.rectangle(box, fill=self.p.get(color, color))

    def paw(self, x, end, w, top, front=True, light=False):
        tone = "mid" if front else "dark"
        self.poly([(x, top), (x + w - 1, top), (x + w - 1, end - 1), (x + w - 2, end),
                   (x + 1, end), (x, end - 1)], tone, INK)
        if w >= 5:
            self.line([(x + 1, top + 2), (x + 1, end - 2)], "light" if front else "mid")
        if light:
            self.line([(x + 1, end - 1), (x + w - 2, end - 1)], "accent")
        if w >= 5:
            self.points([(x + 2, end - 1)], "dark")

    def eye(self, x, y, blink=False, small=False):
        if blink:
            self.line([(x - 1, y + 1), (x, y + 2), (x + 1, y + 1)], EYE)
        elif small:
            self.poly([(x - 2, y + 1), (x + 1, y), (x + 1, y + 2), (x - 1, y + 2)], EYE)
            self.points([(x, y + 1)], GLINT)
        else:
            self.poly([(x - 1, y), (x + 1, y), (x + 1, y + 2), (x, y + 3),
                       (x - 1, y + 2)], EYE)
            self.points([(x - 1, y)], GLINT)
            self.points([(x + 1, y + 2)], "#a67258")


def draw_tail(a, x, y, kind, stage, flick):
    y += flick
    if kind == "plume":
        fringe = {
            "normal": [(x + 9, y + 1), (x + 7, y + 5), (x + 6, y + 5), (x + 5, y + 8)],
            "overgrown": [(x + 9, y + 1), (x + 8, y + 5), (x + 6, y + 5),
                          (x + 6, y + 8), (x + 4, y + 7), (x + 3, y + 10)],
            "trimming": [(x + 8, y + 1), (x + 6, y + 5), (x + 5, y + 7), (x + 3, y + 8)],
            "trimmed": [(x + 7, y + 2), (x + 5, y + 5)],
            "wet": [(x + 7, y + 2), (x + 5, y + 6), (x + 3, y + 7)],
        }[stage]
        a.poly([(x - 2, y + 4), (x + 3, y + 1), (x + 5, y - 4), (x + 6, y - 8),
                (x + 8, y - 7), (x + 9, y - 4)] + fringe + [(x, y + 7)], "mid", INK)
        a.line([(x + 1, y + 5), (x + 4, y + 3), (x + 7, y - 2), (x + 7, y - 5)], "light")
    elif kind == "high":
        a.poly([(x - 2, y + 4), (x + 3, y - 1), (x + 4, y - 7), (x + 6, y - 9),
                (x + 7, y - 8), (x + 7, y - 3), (x + 6, y + 2), (x + 1, y + 7)],
               "dark", INK)
        a.points([(x + 6, y - 7), (x + 6, y - 6)], "accent")
    else:
        a.poly([(x - 2, y + 4), (x + 3, y + 1), (x + 6, y - 4), (x + 8, y - 6),
                (x + 9, y - 6), (x + 7, y - 2), (x + 6, y + 2), (x + 1, y + 6)],
               "mid", INK)


def draw_ruff(a, left, right, top, bottom, stage, long):
    if stage == "overgrown" or (long and stage == "normal"):
        depth = 2 if stage == "overgrown" else 0
        a.poly([(left, top), (left - 2 - depth, top + 4), (left - 1, top + 5),
                (left - 3 - depth, top + 8), (left - 2, top + 10),
                (left + 1, bottom - 2), (left + 2, bottom - 3),
                (left + 3, bottom + depth), (left + 6, bottom - 2), (right - 6, bottom - 2),
                (right - 3, bottom + depth), (right - 2, bottom - 3), (right + 1, bottom - 2),
                (right + 3 + depth, top + 9), (right + 1, top + 6),
                (right + 2 + depth, top + 4), (right, top)],
               "dark", INK)
        a.line([(left - 1, top + 5), (left - 2 - depth, top + 8), (left, top + 11)], "light")
        a.line([(right + 1, top + 6), (right + 2 + depth, top + 9), (right, top + 11)], "light")
    elif stage == "trimming":
        a.poly([(left + 4, top), (left - 3, top + 4), (left - 1, top + 6), (left - 5, top + 8),
                (left - 2, bottom - 1), (left + 2, bottom - 3), (left + 4, bottom + 2),
                (left + 7, bottom - 2), (right - 3, bottom - 2), (right, top + 3)],
               "dark", INK)
        a.line([(left - 2, top + 5), (left - 3, top + 8), (left - 1, top + 10)], "light")


def drop(a, x, y):
    a.line([(x, y), (x - 1, y + 2), (x, y + 3)], "#6ea7ba")
    a.points([(x, y + 2)], "#cfe9e9")


def rump(a, center, y, kind, wag, reaction):
    x = center + wag + reaction
    curl = 3 if kind == "plume" else 1
    a.poly([(x - 3, y - 4), (x + 1, y - 5), (x + 3, y - 2),
            (x + 3 + curl, y + 1), (x + 2 + curl, y + 3),
            (x + 1, y + 2), (x - 1, y), (x - 4, y - 1)], "mid", INK)
    a.line([(x - 2, y - 3), (x + 1, y - 3), (x + 2, y - 1)], "light")


def texture(a, x, y, long, look):
    if look == "wet":
        a.line([(x, y - 1), (x - 1, y + 2), (x, y + 3)], "#b2dae3")
        a.line([(x + 7, y + 2), (x + 6, y + 4), (x + 7, y + 5)], "#79b2cd")
        a.points([(x + 2, y - 4), (x + 9, y)], "#d1e7df")
    elif look == "trimmed":
        a.line([(x, y + 1), (x + 2, y - 1), (x + 5, y - 1)], "light")
    elif long or look in ("overgrown", "trimming"):
        a.line([(x, y), (x + 1, y + 2), (x + 3, y + 3), (x + 4, y + 2)], "light")
        a.line([(x + 5, y - 2), (x + 6, y), (x + 8, y + 1), (x + 9, y)], "light")
        a.line([(x + 1, y + 5), (x + 3, y + 6), (x + 5, y + 5)], "dark")
    else:
        a.line([(x, y + 1), (x + 2, y), (x + 5, y)], "light")


def face_ears(a, left, right, top, bottom, kind, look, back):
    for x, side in ((left, -1), (right, 1)):
        def ear(coords):
            return [(x + side * dx, top + dy) for dx, dy in coords]
        if kind == "point":
            shrink = int(look == "wet")
            a.poly(ear([(-3, 5), (-1, -1), (1, -4 + shrink), (3, -5 + shrink),
                        (4, -2), (4, 6), (2, 10), (-2, 10)]), "mid", INK)
            if not back:
                a.poly(ear([(0, 4), (2, -1 + shrink), (3, -2 + shrink), (3, 4), (2, 6)]), "#b97872")
            a.line(ear([(1, 0), (2, -2), (3, -3)]), "light")
        else:
            width = 5 if kind == "long" else 4
            length = bottom - top + (6 if kind == "long" else 1)
            shaggy = look == "overgrown" or (look == "trimming" and side == -1)
            if shaggy:
                width += 2
                length += 1
            if look == "trimmed" and kind != "long":
                length -= 1
            if look == "wet":
                width -= 1
                length += 1
            edge = [(width - 1, length - 7), (width + 1, length - 4)] if shaggy else []
            a.poly(ear([(-2, 4), (0, 3), (3, 5), (width, 8)] + edge + [(width, length - 3),
                        (width - 1, length - 1), (width - 3, length), (-1, length - 1),
                        (-2, length - 3), (-3, 9)]), "dark" if kind == "long" else "mid", INK)
            a.line(ear([(2, 6), (width - 1, 9), (width - 1, length - 4),
                        (width - 2, length - 2)]), "mid" if kind == "long" else "light")


def frontal(a, dog_id, spec, back, look, motion, frame):
    feet, bob, jolt = pose(motion, frame)
    l, r, body_top, crown, hl, hr, chin = spec["front"]
    ll, rr = (l + jolt, r + jolt)
    hl += jolt
    hr += jolt
    center = 24 + jolt
    long = spec["coat"] == "long"
    paw_w = 7 if dog_id == "bernese" else 6
    if look == "wet":
        ll += 1
        rr -= 1
    a.paw(ll + 2, 41 - feet[0], paw_w, 30 + bob, not back, dog_id in ("basset", "bernese"))
    a.paw(rr - paw_w + 1, 41 - feet[1], paw_w, 30 + bob, not back, dog_id in ("basset", "bernese"))
    draw_ruff(a, ll, rr, body_top + bob + 3, 38 + bob, look, long)
    b = body_top + bob
    a.poly([(ll + 5, b), (rr - 5, b), (rr - 2, b + 4), (rr, 30 + bob),
            (rr - 1, 35 + bob), (rr - 3, 37 + bob), (ll + 3, 37 + bob),
            (ll + 1, 35 + bob), (ll, 30 + bob), (ll + 2, b + 4)], "mid", INK)
    a.poly([(rr - 2, 28 + bob), (rr - 2, 34 + bob), (rr - 4, 36 + bob),
            (ll + 4, 36 + bob), (ll + 2, 34 + bob), (ll + 2, 32 + bob),
            (ll + 7, 34 + bob), (rr - 6, 34 + bob)], "dark")
    if not back and dog_id in ("golden-retriever", "bernese", "doberman"):
        a.poly([(hl + 2, chin - 4 + bob), (hr - 2, chin - 4 + bob), (hr - 3, 30 + bob),
                (center, 35 + bob), (hl + 3, 31 + bob)], "accent")
    texture(a, center - 5, 30 + bob, long, look)
    if not back and dog_id in ("bernese", "doberman"):
        for toe_x in (ll + 3, rr - 4):
            a.line([(toe_x, 39), (toe_x + 2, 39)], "#c39873")
    if look == "wet":
        drop(a, ll - 2, 32 + bob)
        drop(a, rr + 3, 28 + bob)

    c = crown + bob + int(look == "wet")
    end = chin + bob
    face_ears(a, hl, hr, c, end, spec["ear"], look, back)
    rough = look == "overgrown" or (look == "normal" and long)
    top = [(hl + 4, c + 2), (hl + 6, c), (center - 1, c - 2), (center + 4, c - 1),
           (hr - 3, c + 1)]
    if rough:
        top = [(hl + 3, c + 2), (hl + 5, c - 1), (center - 3, c - 1),
               (center - 2, c - 3), (center + 1, c - 2), (center + 2, c - 3),
               (center + 5, c - 1), (hr - 2, c + 2)]
    elif look == "trimming":
        top = [(hl + 3, c + 2), (hl + 4, c - 1), (center - 3, c - 2),
               (center - 2, c - 3), (center + 1, c - 1), (hr - 3, c + 1)]
    jaw = 4 if dog_id == "bull-terrier" else 2
    a.poly(top + [(hr, c + 6), (hr, end - 7), (hr - jaw, end - 3),
                  (center + 3, end), (center - 4, end), (hl + jaw, end - 3),
                  (hl, end - 7), (hl, c + 6)], "mid", INK)
    a.poly([(hl + 2, c + 7), (hl + 5, c + 3), (center - 2, c), (center + 4, c + 1),
            (hr - 3, c + 5), (hr - 4, c + 8), (center, c + 5), (hl + 3, c + 9)], "light")
    if back:
        texture(a, center - 5, c + 10, long, look)
        a.line([(hl + 3, end - 5), (hl + 5, end - 3), (center, end - 2), (hr - 4, end - 4)])
        if dog_id == "bernese":
            a.line([(hl + 3, end - 5), (center - 3, end - 3), (center, end - 2),
                    (center + 3, end - 3), (hr - 3, end - 4)], "accent")
        if dog_id == "basset":
            a.poly([(center - 4, c + 11), (center - 1, c + 9), (center + 2, c + 10),
                    (center + 3, c + 13), (center - 1, c + 14)], "accent")
        rump(a, center, 34 + bob, spec["tail"], (0, 1, 0, -1)[frame], jolt)
        if motion == "reaction" and frame in (1, 2):
            a.line([(hl - 6, c + 3), (hl - 4, c + 5)], "#c17f47")
            a.points([(hr + 6, c + 4), (hr + 4, c + 6)], "#c17f47")
        return

    if dog_id in ("bernese", "basset"):
        a.poly([(center - 2, c + 2), (center + 1, c + 4), (center + 2, end - 6),
                (center + 5, end - 4), (center + 3, end - 1), (center - 4, end - 1),
                (center - 5, end - 3), (center - 2, end - 7)], "accent")
    elif dog_id == "bull-terrier":
        a.poly([(hl + 2, c + 7), (hl + 3, c + 5), (hl + 6, c + 6),
                (hl + 6, c + 10), (hl + 4, c + 13), (hl + 1, c + 12)], "accent")
    elif dog_id == "golden-retriever":
        a.poly([(center - 4, end - 6), (center + 3, end - 6), (center + 5, end - 3),
                (center + 3, end - 1), (center - 3, end - 1), (center - 5, end - 3)], "accent")
        a.line([(hl + 1, c + 8), (hl + 3, c + 9), (hl + 4, c + 8)], "dark")
    if dog_id in ("bernese", "doberman"):
        brow = "#d39163" if dog_id == "bernese" else "accent"
        a.line([(hl + 3, end - 12), (hl + 5, end - 13), (hl + 6, end - 12)], brow)
        a.line([(hr - 6, end - 12), (hr - 4, end - 13), (hr - 3, end - 12)], brow)
        if dog_id == "doberman":
            a.poly([(center - 4, end - 7), (center + 4, end - 7), (center + 4, end - 3),
                    (center + 2, end - 1), (center - 3, end - 1), (center - 5, end - 3)], "accent")
    blink = (motion == "idle" and frame == 3) or (motion == "reaction" and frame == 1)
    eyes_y = end - (11 if dog_id in ("basset", "bull-terrier") else 10)
    a.eye(hl + 4, eyes_y, blink, dog_id == "bull-terrier")
    a.eye(hr - 4, eyes_y, blink, dog_id == "bull-terrier")
    a.poly([(center - 2, end - 6), (center + 2, end - 6), (center + 2, end - 5),
            (center, end - 4), (center - 2, end - 5)], EYE)
    a.points([(center - 1, end - 6)], "#c68c74")
    a.line([(center - 3, end - 3), (center, end - 2), (center + 3, end - 3)], "dark")
    if motion == "reaction" and frame in (1, 2):
        a.line([(hl - 6, c + 3), (hl - 4, c + 5)], "#c17f47")
        a.line([(hr + 5, c + 2), (hr + 4, c + 4)], "#c17f47")


def side(a, dog_id, spec, look, motion, frame):
    feet, bob, jolt = pose(motion, frame)
    l, r, top, bottom, nose, crown, head_back, chin = spec["side"]
    l += jolt
    r += jolt
    nose += jolt
    head_back += jolt
    b = top + bob + int(look == "wet")
    end = bottom + bob
    c = crown + bob + int(look == "wet")
    jaw = chin + bob
    long = spec["coat"] == "long"
    draw_tail(a, r - 2, b + (5 if spec["tail"] == "plume" else 4), spec["tail"], look, -int(frame == 1))
    toe = "accent" if dog_id in ("basset", "bernese", "bull-terrier") else "light"
    for x, y, shift, foreground in (
        (l + 2, 39, feet[1], False), (r - 5, 39, feet[0], False),
        (l, 41, feet[0], True), (r - 4, 41, feet[1], True),
    ):
        toe_x = x - shift if foreground else x + shift - 1
        w = 7 if dog_id == "bernese" else 6
        root_y = min(y - 5, end - 3)
        a.poly([(x + 1, root_y), (x + w - 1, root_y - 1), (toe_x + w - 2, y - 2),
                (toe_x + w - 3, y), (toe_x, y), (toe_x - 1, y - 2),
                (x, root_y + 3)], "mid" if foreground else "dark", INK)
        if foreground:
            a.line([(toe_x, y - 2), (toe_x + 1, y - 3), (toe_x + 2, y - 3)], toe)
            a.points([(toe_x + 1, y - 1)], "dark")
    draw_ruff(a, l, r, b + 2, end + 3, look, long)
    a.poly([(l, b + 4), (l + 4, b + 1), (l + 9, b), (r - 5, b),
            (r - 2, b + 2), (r, b + 5), (r, end - 1), (r - 3, end + 1),
            (r - 6, end - 1), (l + 8, end - 1), (l + 6, end + 1),
            (l + 1, end + 1), (l - 1, end - 1)], "mid", INK)
    a.poly([(l + 1, end - 4), (l + 8, end - 4), (r - 6, end - 4),
            (r - 2, end - 6), (r - 2, end - 2), (r - 4, end),
            (r - 6, end - 2), (l + 8, end - 2), (l + 5, end), (l + 2, end)], "dark")
    a.line([(l + 7, b + 3), (l + 11, b + 2), (r - 4, b + 2), (r - 2, b + 4)], "light")
    if dog_id == "basset":
        a.poly([(l + 8, b + 1), (r - 6, b + 1), (r - 3, b + 4), (r - 4, b + 6),
                (l + 9, b + 5), (l + 6, b + 3)], "dark")
    elif dog_id == "bernese":
        a.poly([(l + 2, b + 2), (l + 6, b + 3), (l + 5, b + 9), (l + 8, end - 3),
                (l + 3, end), (l + 1, end - 2), (l, end - 6)], "accent")
        a.line([(r - 4, end - 2), (r - 1, end - 4), (r - 1, end - 7)], "#ca885d")
        if look != "wet":
            a.line([(l + 9, b + 4), (l + 10, b + 6), (l + 12, b + 7), (l + 14, b + 6)], "light")
            a.line([(r - 4, b + 8), (r - 6, b + 11), (r - 7, b + 11), (r - 7, b + 12)], "light")
    elif dog_id == "doberman":
        a.line([(l + 2, b + 6), (l + 1, b + 8), (l + 3, end - 2)], "accent")
        a.line([(r - 6, end - 1), (r - 4, end), (r - 3, end - 2)], "accent")
    elif dog_id == "bull-terrier" and a.p["name"] == "Žíhaná":
        for mark in range(l + 8, r - 2, 4):
            a.line([(mark, b + 2), (mark - 1, b + 5), (mark + 1, b + 7)])
    texture(a, r - 11, b + 5, long, look)
    if long and look in ("normal", "overgrown", "trimming"):
        depth = 2 if look != "normal" else 0
        a.poly([(l + 2, end - 5), (l + 6, end - 5), (l + 7, end - 2), (l + 9, end),
                (l + 8, end + 1 + depth), (l + 6, end), (l + 4, end + 2 + depth),
                (l + 3, end), (l + 1, end + 1), (l + 1, end - 2)], "mid", INK)
        a.line([(l + 4, end - 4), (l + 5, end - 1), (l + 6, end - 1)], "light")
        if look == "overgrown":
            a.poly([(r - 10, end - 4), (r - 3, end - 5), (r - 3, end - 1),
                    (r - 1, end + 1), (r - 5, end + 1), (r - 7, end + 3),
                    (r - 9, end + 1), (r - 11, end + 1)], "mid", INK)
            a.line([(r - 8, end - 3), (r - 7, end), (r - 5, end - 2)], "light")

    ear = spec["ear"]
    if ear == "point":
        a.poly([(nose + 4, c + 8), (nose + 5, c - 1), (nose + 7, c - 4),
                (nose + 9, c - 1), (nose + 10, c + 7)], "dark", INK)
        a.points([(nose + 7, c - 2)], "#bb827a")
    elif ear == "long":
        a.poly([(nose + 5, c + 5), (nose + 2, c + 9), (nose + 2, jaw + 4),
                (nose + 5, jaw + 6), (nose + 7, jaw + 4), (nose + 8, c + 6)], "dark", INK)
        a.line([(nose + 3, jaw - 1), (nose + 3, jaw + 4), (nose + 5, jaw + 5)], "mid")

    egg = dog_id == "bull-terrier"
    profile = [(nose, jaw - 5), (nose, jaw - 8), (nose + 1, jaw - 10),
               (nose + 2, jaw - 12), (nose + 4, c + 8), (nose + 6, c + 4)] if egg else [
        (nose, jaw - 7), (nose + 2, jaw - 9), (nose + 5, jaw - 9), (nose + 6, c + 5)]
    top_line = [(nose + 8, c + 2), (nose + 11, c), (head_back - 3, c + 1)]
    if look == "overgrown" or (look == "normal" and long):
        top_line = [(nose + 7, c + 2), (nose + 9, c + 2), (nose + 9, c),
                    (nose + 12, c + 1), (nose + 14, c - 1), (head_back - 2, c + 1)]
    if look == "trimming":
        top_line = [(nose + 7, c + 2), (nose + 9, c), (nose + 11, c + 1), (head_back - 2, c + 1)]
    a.poly(profile + top_line + [(head_back, c + 5), (head_back, jaw - 5),
                                 (head_back - 4, jaw - 1), (nose + 6, jaw),
                                 (nose + 2, jaw - 2), (nose, jaw - 4)], "mid", INK)
    a.poly([(nose + 4, jaw - 9), (nose + 7, c + 5), (nose + 11, c + 2),
            (head_back - 4, c + 2), (head_back - 3, c + 4), (nose + 8, c + 8),
            (nose + 7, jaw - 8)], "light")
    if ear == "point":
        a.poly([(head_back - 6, c + 7), (head_back - 4, c), (head_back - 1, c - 5),
                (head_back + 1, c - 5), (head_back + 1, c + 1), (head_back, c + 7),
                (head_back - 2, c + 9)], "mid", INK)
        a.poly([(head_back - 4, c + 5), (head_back, c - 3), (head_back, c + 3),
                (head_back - 2, c + 7)], "#b97872")
    else:
        ear_end = jaw + (6 if ear == "long" else 1)
        ear_end += int(look in ("overgrown", "wet"))
        rough_ear = look == "overgrown" or (look == "trimming" and ear == "long")
        ear_back = head_back + (2 if rough_ear else 1)
        fur_edge = [(ear_back - 1, ear_end - 9), (ear_back + 1, ear_end - 6)] if rough_ear else []
        a.poly([(head_back - 7, c + 6), (head_back - 5, c + 4), (head_back - 2, c + 4),
                (ear_back, c + 8)] + fur_edge + [(ear_back, ear_end - 3),
                (head_back - 1, ear_end - 1), (head_back - 4, ear_end),
                (head_back - 6, ear_end - 2), (head_back - 8, ear_end - 6),
                (head_back - 8, c + 9)], "dark", INK)
        a.line([(head_back - 5, c + 6), (head_back - 6, c + 9),
                (head_back - 5, ear_end - 5), (head_back - 3, ear_end - 3)], "mid")
        if long and look != "wet":
            a.line([(head_back - 5, ear_end - 5), (head_back - 4, ear_end - 3),
                    (head_back - 2, ear_end - 4)], "light")

    if dog_id != "bull-terrier":
        a.poly([(nose + 1, jaw - 6), (nose + 6, jaw - 8), (nose + 9, jaw - 6),
                (nose + 7, jaw - 3), (nose + 4, jaw - 2), (nose + 2, jaw - 3)], "accent")
    elif a.p["name"] == "Bílá s plotnou":
        a.poly([(nose + 7, c + 7), (nose + 10, c + 6), (nose + 13, c + 8),
                (nose + 12, c + 12), (nose + 9, c + 13), (nose + 7, c + 11)], "accent")
    eye_y = jaw - (12 if egg or dog_id == "basset" else 11)
    eye_x = nose + (10 if egg else 9)
    if dog_id in ("doberman", "bernese"):
        a.line([(eye_x - 2, eye_y - 2), (eye_x - 1, eye_y - 3), (eye_x + 1, eye_y - 2)],
               "#d39163" if dog_id == "bernese" else "accent")
    blink = (motion == "idle" and frame == 3) or (motion == "reaction" and frame == 1)
    a.eye(eye_x, eye_y, blink, egg)
    a.poly([(nose, jaw - 7), (nose + 3, jaw - 7), (nose + 3, jaw - 6),
            (nose + 1, jaw - 5), (nose, jaw - 5)], EYE)
    a.points([(nose + 1, jaw - 7)], "#af7b68")
    a.line([(nose + 2, jaw - 4), (nose + 4, jaw - 3), (nose + 6, jaw - 4)], "dark")
    if look == "wet":
        a.points([(head_back - 6, c + 4), (nose + 4, jaw - 2)], "#c3dad7")
        drop(a, head_back - 4, jaw + (6 if ear == "long" else 2))
        drop(a, r + 3, end - 3)
    if motion == "reaction" and frame in (1, 2):
        a.line([(nose - 3, c + 3), (nose - 2, c + 3), (nose, c + 5)], "#c17f47")
        a.points([(nose - 2, c + 7)], "#c17f47")


def render(dog_id, image, palette, direction, look, motion, frame):
    spec = BREEDS[dog_id]
    a = Pixels(image, clip_palette(palette, look))
    if direction in ("south", "north"):
        frontal(a, dog_id, spec, direction == "north", look, motion, frame)
    else:
        side(a, dog_id, spec, look, motion, frame)
        if direction == "east":
            image.paste(ImageOps.mirror(image))


def draw_for(dog_id):
    def draw(image, palette, direction, look, motion, frame):
        render(dog_id, image, palette, direction, look, motion, frame)
    return draw


DOGS = [
    {**{key: spec[key] for key in ("name", "description", "palettes")}, "id": dog_id, "draw": draw_for(dog_id)}
    for dog_id, spec in BREEDS.items()
]
