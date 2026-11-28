"""Original coated breeds. All coordinates are in native 48-pixel cells."""
from functools import lru_cache, partial

from PIL import ImageDraw, ImageOps

INK = "#513648"
EYE = "#392b3b"
GLINT = "#fff3dd"
BLUE = "#93cfdb"


@lru_cache(maxsize=None)
def vertices(value):
    values = iter(map(int, value.split()))
    return tuple(zip(values, values))


def wet_color(color, amount):
    if isinstance(color, str):
        color = tuple(int(color[index:index + 2], 16) for index in (1, 3, 5))
    return tuple((component * (100 - amount) + blue * amount) // 100
                 for component, blue in zip(color, (48, 88, 109)))


class Layer:
    def __init__(self, sprite, offset, center, fur):
        self.sprite = sprite
        self.dx, self.dy = offset
        self.cx, self.cy = center
        self.fur = fur

    def at(self, x, y):
        if self.fur:
            width, height = self.sprite.coat
            if self.sprite.look == "trimming":
                width = 110 if x < self.cx else 86
            x = self.cx + round((x - self.cx) * width / 100)
            y = self.cy + round((y - self.cy) * height / 100)
        return x + self.dx, y + self.dy

    def path(self, points):
        return [self.at(*point) for point in vertices(points)]

    def shape(self, points, color="mid"):
        self.sprite.pen.polygon(self.path(points), fill=self.sprite.colors[color], outline=INK)

    def patch(self, points, color):
        self.sprite.pen.polygon(self.path(points), fill=self.sprite.colors[color])

    def line(self, points, color):
        self.sprite.pen.line(self.path(points), fill=self.sprite.colors[color])

    def points(self, points, color):
        self.sprite.pen.point(self.path(points), fill=self.sprite.colors[color])

    def oval(self, x0, y0, x1, y1, color):
        self.sprite.pen.ellipse((self.at(x0, y0), self.at(x1, y1)), fill=self.sprite.colors[color], outline=INK)

    def box(self, x0, y0, x1, y1, color):
        self.sprite.pen.rectangle((self.at(x0, y0), self.at(x1, y1)), fill=self.sprite.colors[color])


class Sprite:
    def __init__(self, image, palette, direction, look, motion, frame):
        self.pen = ImageDraw.Draw(image)
        self.direction = direction
        self.look = look
        self.motion = motion
        self.frame = frame
        self.colors = {key: palette[key] for key in ("dark", "mid", "light", "accent")}
        if look == "wet":
            self.colors = {key: wet_color(color, 36) for key, color in self.colors.items()}
        self.colors.update(ink=INK, eye=EYE, glint=GLINT, blue=BLUE, drip="#5c98ad", gold="#eabc69")
        self.coat = {"normal": (100, 100), "overgrown": (113, 112),
                     "trimming": (100, 98), "trimmed": (88, 90), "wet": (91, 91)}[look]
        self.bounce = {"idle": (0, 0, -1, 0), "walk": (0, -1, 0, -1),
                       "reaction": (0, -2, -1, 0)}[motion][frame]
        self.jolt = (0, -1, 1, 0)[frame] if motion == "reaction" else 0
        self.swish = (0, 1, 0, -1)[frame]

    def layer(self, center=(24, 27), fur=False, horizontal=0, vertical=0, grounded=False):
        offset = (horizontal + self.jolt, vertical + (0 if grounded else self.bounce))
        return Layer(self, offset, center, fur)

    def paw(self, x, y, phase, tone="mid", width=5, cuff=False):
        step = (self.frame + phase) % 4
        if self.motion == "walk":
            x += (-2, -1, 2, 1)[step] if self.direction == "west" else 0
            y += (0, -2, -1, 0)[step] if self.direction == "west" else (0, -3, -1, 0)[step]
        if self.motion == "reaction":
            y += (0, -1, -1, 0)[self.frame]
        layer = self.layer(grounded=True)
        far = x + width - 1
        thigh = x + (1 if self.direction != "west" else (0, 1, -1, -1)[step])
        layer.shape(f"{thigh} {y-9} {thigh+width-3} {y-9} {far-1} {y-4} {x+1} {y-4}", tone)
        if cuff:
            layer.oval(x, y - 5, far, y, tone)
        else:
            layer.shape(f"{x} {y-5} {far-1} {y-5} {far} {y-3} {far} {y-1} "
                        f"{far-1} {y} {x+1} {y} {x} {y-1}", tone)
        if tone != "dark":
            layer.points(f"{x+1} {y-1}", "light")
            layer.points(f"{far-1} {y-1}", "dark")

    def eyes(self, layer, left, right=None, wide=False):
        for x, y in (left,) if right is None else (left, right):
            if self.motion == "idle" and self.frame == 3:
                layer.line(f"{x} {y+1} {x+1} {y+1}", "eye")
            elif self.motion == "reaction" and self.frame in (1, 2):
                layer.line(f"{x-1} {y+1} {x} {y} {x+1} {y+1}", "eye")
            elif wide:
                eye_x, eye_y = layer.at(x, y)
                self.pen.polygon(
                    ((eye_x, eye_y + 1), (eye_x + 1, eye_y), (eye_x + 2, eye_y),
                     (eye_x + 2, eye_y + 2), (eye_x + 1, eye_y + 3), (eye_x, eye_y + 2)),
                    fill=EYE,
                )
                self.pen.point((eye_x + 1, eye_y + 1), fill=GLINT)
            else:
                layer.box(x, y, x+1, y+2, "eye")
                layer.points(f"{x} {y}", "glint")

    def effect(self, x, y, cheek):
        layer = self.layer(grounded=True)
        if self.look == "wet":
            layer.line(f"{x} {y} {x-1} {y+2} {x} {y+3} {x+1} {y+2} {x} {y}", "drip")
            wet = self.layer()
            cx, cy = cheek
            wet.line(f"{cx-1} {cy+1} {cx} {cy} {cx} {cy-2}", "blue")
            layer.points(f"{x} {y+2}", "blue")
        if self.motion == "reaction" and self.frame in (1, 2):
            if self.frame == 1:
                layer.line("33 10 33 14", "gold")
                layer.line("31 12 35 12", "gold")
                layer.points("33 12 37 17", "glint")
            else:
                layer.points("35 9 38 13 32 16", "gold")


def poodle(s):
    """High topknot, long shaven muzzle, ankle cuffs and tail pom."""
    shag = s.look in ("overgrown", "trimming")
    if s.direction == "west":
        s.paw(13, 36, 2, "dark", 5, True)
        s.paw(28, 35, 0, "dark", 5, True)
        tail = s.layer(vertical=s.swish)
        if shag:
            tail.shape("32 27 34 25 35 22 37 21 37 19 35 18 33 19 33 16 35 14 36 12 39 12 "
                       "40 13 42 13 43 15 43 17 44 19 42 20 42 22 40 22 39 25 37 25 36 28", "mid")
            tail.patch("34 16 36 14 37 13 39 14 41 14 42 16 41 17 40 16 38 16 36 17 35 17", "light")
            tail.line("35 17 37 16 39 17 40 19 39 21 37 22", "dark")
        else:
            tail.shape("32 26 36 23 37 19 39 19 39 23 36 28", "dark")
            tail.oval(35, 14, 41, 20, "mid")
            tail.line("37 16 39 16 40 17", "light")
        body = s.layer((24, 28), True)
        if s.look == "overgrown":
            body.shape("12 25 13 22 17 22 19 19 21 20 24 18 26 21 29 20 31 21 34 20 36 23 "
                       "35 25 37 27 35 29 36 32 34 31 34 34 31 33 30 35 28 34 25 36 23 34 "
                       "21 36 19 34 17 36 16 33 13 34 13 31 11 31 12 28")
            body.patch("13 28 16 28 16 30 20 29 22 31 26 30 28 31 31 28 33 30 35 29 34 31 33 33 "
                       "31 32 30 34 28 33 25 35 23 33 21 35 19 33 17 35 16 32 14 33", "dark")
            body.patch("15 24 18 23 20 21 22 22 24 20 26 22 29 22 32 23 34 22 35 24 32 25 "
                       "30 24 27 25 26 24 23 25 21 24 19 26 16 27", "light")
            body.line("17 26 18 27 17 29 15 29", "accent")
            body.line("23 26 24 27 24 28 22 30 21 30", "light")
            body.line("31 25 32 26 31 28 29 28", "dark")
            body.patch("24 24 25 23 27 23 28 25 27 27 25 27 24 26", "accent")
            body.points("22 24 29 27 29 24 26 26", "dark")
        else:
            vertices = ("14 24 17 21 22 20 26 22 31 21 35 23 36 27 33 31 28 32 25 33 "
                        "20 32 17 34 14 32 12 28")
            if s.look == "trimming":
                vertices = ("13 24 16 21 19 22 21 19 23 21 26 22 31 21 35 23 36 27 33 31 28 32 "
                            "25 33 22 33 20 35 18 34 16 35 15 33 13 33 12 30 11 28")
            body.shape(vertices)
            body.patch("14 27 16 29 23 30 27 29 33 28 34 28 32 30 24 32 20 31 16 32", "dark")
            body.line("16 24 19 23 22 22 24 23 28 23 31 22 33 24", "light")
            if s.look == "trimming":
                body.line("21 24 22 26 21 29 19 31", "dark")
                body.line("24 26 27 25 32 25", "accent")
        s.paw(15, 40, 0, "mid", 6, True)
        s.paw(29, 39, 2, "mid", 6, True)
        head = s.layer((15, 20), True)
        head.shape("14 15 18 15 21 18 21 24 19 28 15 27 12 24 6 25 4 23 4 21 8 19 10 16")
        head.patch("6 22 11 21 15 23 16 25 13 24 7 24", "dark")
        head.patch("6 21 10 19 13 20 11 22 7 22", "accent")
        head.box(4, 21, 5, 22, "ink")
        head.line("10 23 12 23", "ink")
        ear = s.layer((18, 21), True, vertical=s.swish // 2)
        if shag:
            ear.shape("16 15 20 16 22 18 22 20 24 21 23 23 24 26 22 27 22 29 "
                      "20 30 18 29 16 30 15 28 14 29 13 27 14 24 13 22 14 19", "mid")
            ear.patch("15 24 17 25 18 27 20 26 21 24 23 25 22 27 21 27 21 28 20 29 18 28 16 29 15 27 14 27", "dark")
            ear.line("17 17 19 17 21 19 20 21 18 21", "light")
            ear.line("16 22 18 23 18 25 17 26", "light")
            ear.line("22 22 21 22 21 24 19 25", "accent")
            head.shape("7 17 6 15 8 13 7 12 10 11 10 10 8 9 10 8 12 9 14 11 16 10 17 8 19 8 18 10 "
                       "20 11 21 13 23 12 23 14 24 15 22 17 20 17 19 19 17 18 15 20 13 18 11 20 10 18 8 19")
            head.patch("8 15 11 13 12 14 14 12 16 12 18 11 19 12 20 14 18 15 17 14 15 16 "
                       "13 15 12 17 11 16 9 17", "light")
            head.line("9 16 11 15 12 16 11 18", "dark")
            head.line("14 17 14 15 16 14 17 15 16 17", "dark")
            head.points("12 12 18 13 21 15", "accent")
            head.points("7 20", "eye")
        else:
            ear.shape("16 15 20 17 21 20 22 25 20 28 16 28 15 26 14 27 14 23 15 20", "dark")
            ear.line("18 18 19 20 19 24 18 25", "mid")
            ear.points("17 24 20 26", "light")
            if s.look == "trimmed":
                head.shape("8 17 8 14 10 12 13 11 16 11 19 12 21 14 20 17 18 18 16 17 14 19 11 18 9 18")
                head.line("9 15 11 13 14 12 17 13 19 14", "light")
                head.points("12 15 15 14 17 15", "accent")
            else:
                head.shape("8 17 7 15 8 13 10 12 10 10 12 9 14 10 16 9 18 10 19 12 "
                           "21 13 21 16 19 18 17 17 15 19 12 17 10 18")
                head.line("9 15 10 13 12 13 12 11 14 12 16 11 18 12", "light")
                head.line("11 16 12 15 14 15 15 16 17 14 19 15", "dark")
        s.eyes(head, (10, 20))
        s.effect(25, 18, (20, 23))
        return
    tail = s.layer(vertical=s.swish)
    body = s.layer((24, 27), True)
    if s.direction == "south":
        tail.shape("27 24 30 21 31 18 34 18 33 22 30 26", "dark")
        tail.oval(30, 14, 36, 20, "mid")
        tail.line("32 16 34 16", "light")
    else:
        s.paw(16, 36, 2, "dark", 5, True)
        s.paw(28, 36, 0, "dark", 5, True)
    body.shape("19 17 28 17 31 22 32 27 31 31 29 34 26 35 21 35 17 34 15 31 15 27 16 22")
    body.patch("16 26 18 30 22 32 27 32 30 29 30 32 28 34 20 34 16 32", "dark")
    body.line("17 26 17 23 19 20 21 20", "light")
    s.paw(16, 40, 0, "mid", 6, True)
    s.paw(27, 40, 2, "mid", 6, True)
    head = s.layer((23, 23), True)
    ears = s.layer((23, 23), True, vertical=s.swish // 2)
    ears.shape("18 17 20 20 19 24 18 28 19 30 17 32 14 31 13 29 13 24 14 21 14 19", "dark")
    ears.shape("28 20 29 17 33 19 34 23 35 27 34 31 31 32 29 31 29 28 28 26", "dark")
    ears.line("15 24 15 28 16 29", "mid")
    ears.line("32 22 33 24 33 28", "mid")
    if s.direction == "south":
        head.shape("17 20 20 17 26 17 30 20 30 27 28 30 26 32 21 32 18 29 16 25")
        head.patch("19 26 22 24 25 24 28 26 28 29 25 31 22 30 19 29", "accent")
        head.line("20 29 23 30 26 29", "dark")
        head.patch("21 26 25 26 25 27 23 28 22 27", "ink")
    else:
        head.shape("18 17 21 15 27 15 31 19 31 24 28 27 25 28 20 28 17 26 16 22")
        head.patch("17 22 23 24 30 22 30 24 28 26 24 27 20 26 18 25", "dark")
        tail.shape("24 34 24 32 25 30 27 30 27 32 26 35", "dark")
        tail.oval(24, 26, 30, 32, "mid")
        tail.line("25 28 27 27 28 28", "light")
    if shag:
        head.shape("16 21 14 20 12 18 15 16 14 14 17 13 18 11 16 9 18 8 20 9 22 11 25 11 "
                   "27 8 29 8 28 10 30 11 31 13 34 13 33 15 35 17 33 18 33 20 30 21 29 20 "
                   "27 23 25 21 23 23 21 21 18 23")
        head.patch("15 18 18 16 18 14 20 13 22 14 24 12 25 13 28 12 30 13 30 15 32 16 31 18 "
                   "29 16 27 15 25 16 24 15 22 17 21 16 19 17 19 19 17 20", "light")
        head.line("16 19 18 18 19 19 18 21", "dark")
        head.line("21 20 22 18 24 17 25 18 24 20", "dark")
        head.line("27 18 29 17 31 18 30 19", "dark")
        head.points("20 15 26 15 28 13 32 17", "accent")
    elif s.look == "trimmed":
        head.shape("17 20 16 18 17 16 19 14 22 13 26 13 29 14 31 16 31 18 29 20 "
                   "27 19 24 21 22 20 20 21")
        head.patch("18 17 20 15 23 14 26 14 29 16 28 17 25 16 23 16 21 17 19 18", "light")
        head.points("23 18 27 17 29 18", "accent")
    else:
        head.shape("16 20 14 18 15 15 17 14 18 11 20 10 22 11 25 10 28 11 "
                   "29 13 32 15 32 18 30 20 28 19 26 21 24 20 21 22 19 20")
        head.line("16 17 17 16 19 16 19 13 21 12 22 13 25 12 27 13 28 15", "light")
        head.line("18 19 20 18 22 19 24 17 26 18 28 17 30 17", "dark")
        head.points("20 15 25 15 29 16", "light")
    if s.direction == "south":
        s.eyes(head, (18, 23), (27, 23))
    s.effect(37, 23, (31, 26))


def shih_tzu(s):
    """Low curtain coat, hanging ears, split fringe and tiny flat nose."""
    if s.direction == "west":
        s.paw(12, 37, 2, "dark")
        s.paw(30, 36, 0, "dark")
        tail = s.layer((34, 21), True, vertical=-s.swish)
        tail.shape("28 27 32 23 33 20 30 17 30 15 33 14 37 15 40 18 41 22 39 26 35 28 34 26 32 29")
        tail.patch("32 17 33 16 37 17 39 19 39 23 37 25 35 25 36 22 35 20", "accent")
        tail.line("33 16 36 16 39 18", "light")
        body = s.layer((23, 29), True)
        body.shape("11 24 16 21 25 21 28 22 34 22 37 25 38 28 38 33 36 35 36 37 "
                   "33 36 31 38 28 37 25 38 24 36 21 38 18 36 15 37 13 35 10 35 9 31")
        body.patch("16 23 26 22 28 25 27 29 28 31 27 37 25 37 24 35 21 37 19 34 19 29", "accent")
        body.patch("30 29 34 27 36 29 37 33 35 35 33 34 31 37 30 36", "dark")
        body.line("21 24 22 27 22 32 21 34", "light")
        body.line("25 24 24 27 24 30 25 32", "light")
        body.line("31 24 33 24 35 26", "light")
        s.paw(13, 40, 0, "accent", 5)
        s.paw(30, 39, 2, "accent", 6)
        head = s.layer((13, 23), True)
        crown = "5 20 8 17 11 15 14 15 16 13 19 15 22 16 24 19 25 24 "
        if s.look == "trimming":
            head.shape(crown + "24 28 25 32 24 34 23 38 21 37 20 35 19 36 18 33 17 31 "
                       "13 31 11 32 9 31 6 31 5 29 3 27 3 23")
            head.patch("17 17 21 17 23 20 24 24 23 28 24 31 22 36 21 35 20 33 19 34 18 31 17 28 17 25 16 22", "dark")
            head.line("21 27 21 31 22 34", "light")
        elif s.look == "trimmed":
            head.shape(crown + "24 27 22 30 19 30 16 29 13 30 11 31 7 30 5 29 3 27 3 23")
            head.patch("17 17 21 17 23 20 24 24 23 27 21 29 19 29 18 28 17 26 17 24 16 22", "dark")
        else:
            head.shape(crown + "24 29 25 33 22 33 21 35 19 33 17 34 16 31 12 32 10 31 7 32 5 29 3 27 3 23")
            head.patch("17 17 21 17 23 20 24 24 23 29 23 32 22 32 21 33 19 31 18 32 "
                       "17 29 17 25 16 22", "dark")
            head.line("22 21 22 26 22 30", "mid")
        head.patch("5 22 8 20 11 20 13 23 12 26 14 29 12 30 8 29 6 29 4 27", "accent")
        head.patch("7 18 11 16 14 16 15 15 17 16 16 18 13 18 11 21 9 22 8 20 6 21", "light")
        head.line("19 18 21 21 21 26 20 28", "mid")
        head.line("14 18 13 21 13 24", "dark")
        head.box(4, 24, 6, 25, "ink")
        head.line("6 27 8 28 11 27", "dark")
        s.eyes(head, (8, 21), wide=True)
        s.effect(27, 34, (18, 29))
        return
    tail = s.layer((32, 21), True, vertical=s.swish)
    if s.direction == "south":
        tail.shape("29 26 31 23 33 20 32 17 33 15 36 15 38 17 39 20 38 24 35 26 33 28")
        tail.patch("34 16 36 16 38 19 37 23 35 24 35 20 33 18", "accent")
        tail.line("35 17 36 18 37 20", "light")
    body = s.layer((24, 30), True)
    body.shape("18 20 29 20 33 23 36 27 36 34 35 37 34 36 32 38 29 37 27 39 24 37 "
               "21 39 19 37 17 38 15 36 13 37 12 34 12 30 14 25")
    body.patch("16 23 19 24 18 29 19 34 21 37 19 36 17 37 16 35 14 36 13 34 14 27", "dark")
    body.patch("23 23 27 24 31 27 29 30 31 36 29 36 27 38 24 36 21 38 22 34", "accent")
    body.line("16 29 15 33 15 35", "light")
    body.line("31 27 32 31 32 35", "light")
    body.line("22 32 22 35 21 36", "mid")
    s.paw(15, 40, 0, "accent", 6)
    s.paw(28, 40, 2, "accent", 6)
    head = s.layer((24, 23), True)
    crown = "12 20 15 17 17 17 19 15 22 15 23 13 25 13 27 15 30 15 34 17 37 20 38 25 "
    if s.look == "trimming":
        head.shape(crown + "37 28 36 30 33 31 31 30 29 32 26 33 23 32 21 34 18 33 16 37 14 38 "
                   "13 36 11 37 11 33 10 31 11 28 10 26 11 23")
        head.patch("15 19 17 19 18 22 16 25 16 29 17 32 15 36 14 37 13 34 12 35 "
                   "12 32 11 31 12 28 11 26 12 22", "dark")
        head.line("14 30 14 33 15 35", "light")
    elif s.look == "trimmed":
        head.shape(crown + "37 28 35 30 33 31 30 30 27 32 24 33 21 32 18 31 15 32 12 31 11 29 10 26 11 23")
        head.patch("15 19 17 19 18 22 16 25 17 28 15 31 13 30 12 29 11 26 12 22", "dark")
    else:
        head.shape(crown + "37 30 38 32 35 33 33 32 32 34 29 32 27 33 24 32 21 34 18 32 15 34 13 32 10 33 "
                   "11 29 10 26 11 23")
        head.patch("15 19 17 19 18 22 16 25 16 29 15 32 13 31 11 31 12 28 11 26 12 22", "dark")
    if s.look in ("trimmed", "trimming"):
        head.patch("31 18 34 18 36 20 37 24 36 28 35 29 33 30 31 28 31 24 29 22", "dark")
    else:
        head.patch("31 18 34 18 36 20 37 24 36 28 37 31 35 32 33 30 32 32 31 28 31 24 29 22", "dark")
        head.line("35 27 34 30", "mid")
    head.line("14 22 14 25 13 28", "mid")
    head.line("35 22 35 27", "mid")
    if s.direction == "south":
        head.patch("19 21 21 17 23 16 24 14 27 17 28 21 28 24 31 27 31 30 28 32 25 31 "
                   "23 32 20 32 18 31 16 29 17 26 19 24", "accent")
        head.line("21 18 21 21 19 23 18 24", "light")
        head.line("25 17 26 20 26 22 28 24", "light")
        head.line("23 17 23 21 22 23", "dark")
        head.patch("22 26 26 26 27 27 25 28 23 28 22 27", "ink")
        head.line("24 28 24 29 22 30 20 29", "dark")
        head.line("24 29 26 30 28 29", "dark")
        s.eyes(head, (17, 23), (29, 23))
    else:
        head.patch("19 18 22 16 24 14 27 16 29 18 29 22 32 25 30 28 29 31 27 32 24 31 "
                   "22 32 20 30 19 31 17 29 18 26 18 22", "accent")
        head.line("21 18 20 22 20 25 19 28", "light")
        head.line("24 17 23 21 24 26 23 29", "light")
        head.line("27 19 27 23 28 27 27 30", "mid")
        tail = s.layer((24, 32), True, horizontal=s.swish)
        tail.shape("20 37 19 34 20 31 23 28 26 29 27 31 26 33 28 34 26 36 25 38 23 36 22 38")
        tail.patch("20 34 21 31 23 29 25 30 26 31 24 32 24 34 26 35 25 36 23 35 22 37", "accent")
        tail.line("21 34 22 32 24 31", "light")
    s.effect(40, 28, (33, 27))


def bichon(s):
    """White cloud with a round head, small licorice eyes and plume."""
    if s.direction == "west":
        s.paw(13, 37, 2, "dark", 6, True)
        s.paw(28, 36, 0, "dark", 6, True)
        tail = s.layer((34, 22), True, vertical=s.swish)
        tail.shape("29 26 33 23 32 21 29 21 28 19 29 16 32 15 33 14 36 15 38 15 40 18 "
                   "40 22 38 24 35 26 33 28")
        tail.patch("30 18 32 16 34 16 36 16 38 18 37 19 35 18 33 19 31 19", "light")
        tail.line("32 21 35 20 37 21 36 23", "dark")
        body = s.layer((24, 29), True)
        body.shape("12 22 15 21 18 22 21 21 23 22 27 21 30 22 32 22 35 24 35 26 36 28 35 30 "
                   "35 32 33 34 30 34 28 35 26 33 23 34 20 34 18 33 16 34 13 33 11 31 10 28")
        body.patch("12 27 15 28 17 30 21 30 23 31 26 30 28 30 31 29 34 28 34 31 32 33 30 33 28 34 "
                   "26 32 24 33 20 33 18 32 16 33 13 32 12 30", "dark")
        body.patch("16 23 18 24 21 22 23 24 26 23 29 23 31 24 29 25 27 25 26 26 23 25 20 26 16 25", "light")
        body.line("24 28 25 27 27 27", "dark")
        s.paw(13, 40, 0, "mid", 7, True)
        s.paw(28, 40, 2, "mid", 7, True)
        head = s.layer((14, 22), True)
        if s.look == "trimming":
            head.shape("14 26 17 25 20 25 22 27 23 29 22 31 22 33 19 35 17 34 "
                       "15 36 12 35 11 33 10 31 11 29 13 29")
            head.patch("13 31 15 30 16 31 18 31 20 29 22 30 21 32 21 33 19 34 17 33 "
                       "15 35 13 34 12 32", "dark")
            head.line("13 32 15 32 16 33 15 34", "light")
        head.shape("5 17 7 16 7 14 10 13 11 11 14 11 15 12 18 11 20 13 22 13 24 15 24 17 "
                   "26 19 25 21 26 23 25 26 23 27 23 29 20 31 17 30 15 32 12 31 10 31 8 29 6 29 "
                   "4 27 4 25 3 23 4 21 3 19")
        head.patch("4 22 7 21 9 22 10 21 13 21 15 24 17 25 17 28 15 29 12 28 10 29 8 27 6 27 5 26", "accent")
        head.patch("16 18 18 16 21 17 23 19 23 24 24 25 22 26 22 28 20 29 18 28 18 25 16 23", "dark")
        head.patch("5 19 8 17 8 15 11 14 12 13 14 13 16 14 17 13 20 14 20 16 17 15 15 17 12 16 10 18 8 18 7 20", "light")
        head.line("18 19 20 18 21 19", "mid")
        head.line("12 18 13 17 15 18", "dark")
        head.points("18 15 22 16 20 23 19 26 11 20 8 26", "light")
        head.box(4, 23, 6, 24, "ink")
        head.line("6 26 8 27 10 26", "dark")
        s.eyes(head, (8, 20), wide=True)
        s.effect(27, 25, (21, 24))
        return
    if s.direction == "south":
        tail = s.layer((33, 19), True, horizontal=s.swish)
        tail.shape("28 22 31 19 31 16 33 14 36 14 38 15 39 18 38 20 38 22 35 23 34 21 31 23")
        tail.patch("32 17 33 15 36 15 37 16 38 18 36 18 35 17 33 18", "light")
    body = s.layer((24, 29), True)
    body.shape("16 24 19 21 22 21 24 19 28 20 31 21 31 23 34 24 35 26 34 28 36 30 "
               "35 33 33 34 32 36 29 37 26 36 24 37 21 36 18 36 16 34 14 34 12 31 13 28 12 27")
    body.patch("14 28 16 29 16 31 19 32 21 33 24 33 27 33 30 31 32 31 34 30 34 32 32 33 "
               "31 35 29 36 26 35 24 36 21 35 18 35 17 33 15 33 13 31", "dark")
    body.patch("16 26 18 24 20 24 22 22 24 23 26 21 29 22 31 24 29 25 27 24 24 26 21 25 19 27", "light")
    s.paw(14, 40, 0, "mid", 7, True)
    s.paw(27, 40, 2, "mid", 7, True)
    head = s.layer((24, 22), True)
    if s.look == "trimming":
        head.shape("12 26 15 25 17 26 19 26 20 29 20 31 21 33 19 35 17 35 15 37 "
                   "13 36 11 36 10 34 8 33 9 31 8 29 10 27")
        head.patch("9 32 11 31 13 32 14 34 16 34 18 32 20 33 18 34 17 34 15 36 13 35 11 35", "dark")
        head.line("11 31 13 32 13 34", "light")
    head.shape("11 18 13 16 15 15 16 13 18 13 20 11 23 12 25 11 28 12 30 13 33 13 34 16 "
               "37 17 37 20 39 22 38 24 39 27 37 29 35 29 33 32 30 31 28 33 25 33 23 34 "
               "20 32 17 33 15 31 12 31 11 29 9 28 9 25 10 23 9 21")
    head.patch("11 21 14 18 17 17 19 15 21 13 23 14 25 12 28 13 31 15 33 15 34 17 "
               "32 17 30 16 28 17 25 15 23 17 21 16 19 18 17 18 15 20 13 20", "light")
    head.patch("10 24 13 23 15 25 14 28 15 30 12 30 12 28 10 27", "dark")
    head.patch("33 22 35 20 37 22 37 24 38 27 36 28 34 28 33 30 31 29 33 27", "dark")
    head.line("14 23 15 21 17 20 18 21", "dark")
    head.line("27 18 29 17 32 19", "dark")
    head.line("20 18 22 18 23 19 25 18", "dark")
    head.points("13 22 17 15 25 14 32 20 35 24", "light")
    if s.direction == "south":
        head.patch("18 27 20 25 23 25 24 24 27 25 29 25 31 27 30 30 28 31 25 31 23 32 21 31 19 31 17 29", "accent")
        head.patch("22 26 25 25 27 26 26 28 24 29 22 28", "ink")
        head.points("23 26", "light")
        head.line("24 29 24 30 22 30 21 29", "dark")
        head.line("24 30 26 30 28 29", "dark")
        head.points("15 27 16 28 32 26 32 27", "accent")
        s.eyes(head, (16, 23), (30, 23))
    else:
        head.patch("17 25 19 23 22 23 24 22 26 23 29 23 32 25 32 27 30 29 28 29 26 31 "
                   "24 30 21 31 19 29 16 28", "dark")
        head.line("18 26 20 24 22 25 24 24 26 25", "mid")
        head.line("24 27 26 27 28 26 30 27", "mid")
        head.points("17 22 22 20 26 21 28 20 21 28", "light")
        tail = s.layer((25, 33), True, horizontal=s.swish)
        tail.shape("21 36 20 34 21 32 22 31 22 29 24 28 27 28 29 30 29 32 27 34 26 33 24 34 24 36")
        tail.patch("22 32 23 31 24 29 27 29 28 30 28 31 26 31 25 30 24 32", "light")
        tail.points("23 34 27 32", "dark")
    s.effect(40, 31, (34, 26))


def pomeranian(s):
    """Fox face, sharp ruff, small pointed ears, oversized curled brush."""
    if s.direction == "west":
        s.paw(13, 37, 2, "dark", 5)
        s.paw(29, 35, 0, "dark", 5)
        tail = s.layer((33, 22), True, vertical=s.swish)
        tail.shape("27 29 29 25 33 23 32 21 27 20 29 18 27 15 32 16 34 13 36 16 39 15 "
                   "40 18 43 19 42 21 44 23 41 24 42 26 38 27 36 29 33 28 30 31")
        tail.patch("29 18 32 17 34 15 36 18 38 17 39 19 41 20 39 21 41 23 38 24 37 26 "
                   "35 26 36 23 35 21 33 20 31 20", "light")
        tail.line("34 18 37 20 38 22 37 24", "accent")
        body = s.layer((24, 28), True)
        body.shape("12 22 18 22 25 20 30 22 32 22 35 24 35 26 37 28 35 29 36 32 33 33 32 35 "
                   "29 34 27 36 25 34 22 35 19 33 17 35 14 33 12 34 10 31 9 27")
        body.patch("16 26 21 29 25 27 29 28 32 26 34 28 33 29 34 31 32 32 31 34 29 33 27 35 "
                   "25 33 23 34 20 32 18 33 15 31", "dark")
        body.line("22 23 25 22 28 23 31 24", "light")
        body.line("23 26 28 24 30 25", "light")
        s.paw(13, 40, 0, "accent", 6)
        s.paw(29, 39, 2, "accent", 6)
        head = s.layer((13, 22), True)
        head.shape("8 17 8 12 9 10 13 15 16 14 18 11 20 10 22 13 23 18 25 20 24 23 26 26 "
                   "23 27 25 30 21 30 22 33 18 32 16 35 13 32 10 33 10 30 7 30 7 27 4 25 3 23 "
                   "6 21 7 19")
        head.patch("9 13 11 16 9 17", "accent")
        head.patch("20 12 21 14 22 17 18 16 18 15", "dark")
        head.patch("5 23 8 21 10 22 12 20 14 22 16 21 15 24 18 24 17 27 20 26 20 29 22 29 "
                   "19 31 17 31 16 34 13 31 11 32 11 29 8 29 8 26 6 25", "accent")
        head.patch("8 19 11 17 13 16 16 16 19 17 21 19 20 21 18 19 16 20 14 19 13 21 10 20", "light")
        head.line("20 24 22 23 22 25", "dark")
        head.line("17 27 16 29 14 28", "mid")
        head.box(3, 23, 5, 24, "ink")
        head.line("6 25 8 26 10 25", "dark")
        s.eyes(head, (10, 20))
        s.effect(24, 35, (20, 27))
        return
    if s.direction == "south":
        tail = s.layer((32, 19), True, horizontal=s.swish)
        tail.shape("28 24 30 21 29 19 26 16 30 16 31 14 34 14 35 12 38 15 40 16 40 18 "
                   "42 20 40 22 41 24 37 24 35 26 32 25 31 26")
        tail.patch("30 17 32 15 34 16 35 14 37 16 39 17 38 19 40 21 38 22 36 22 35 24 "
                   "33 23 34 20 32 19", "light")
        tail.line("34 17 36 19 36 21", "accent")
    body = s.layer((24, 30), True)
    body.shape("16 23 19 22 23 23 28 22 31 24 34 24 33 27 36 29 34 31 36 34 "
               "32 34 31 37 28 36 26 38 24 37 21 38 19 36 16 37 15 35 12 34 14 31 12 29 15 27")
    body.patch("14 30 17 29 18 32 21 34 24 33 27 34 30 31 34 30 33 32 34 33 31 33 30 36 "
               "28 35 26 37 24 36 21 37 19 35 17 36 16 34 14 34 15 31", "dark")
    body.line("16 28 17 30 18 31", "light")
    body.line("31 27 31 29 30 30", "light")
    s.paw(15, 40, 0, "accent", 6)
    s.paw(28, 40, 2, "accent", 6)
    head = s.layer((24, 22), True)
    head.shape("13 19 13 15 14 10 17 12 20 16 24 15 28 16 31 12 34 10 35 15 35 19 37 21 "
               "36 23 39 25 36 26 37 29 34 29 35 31 31 31 30 34 26 33 24 36 21 33 18 34 17 31 "
               "13 31 14 29 11 29 12 26 9 25 12 23 11 22")
    head.patch("14 14 15 12 18 15 18 17 15 18", "dark")
    head.patch("33 12 34 15 34 18 31 17 30 16", "dark")
    head.patch("15 14 16 15 17 16 15 17", "accent")
    head.patch("32 15 33 14 33 17 31 16", "accent")
    head.patch("13 21 16 19 20 17 24 16 27 17 31 18 34 20 32 21 29 19 26 19 24 21 "
               "21 19 18 20 16 22", "light")
    if s.direction == "south":
        head.patch("13 25 16 24 19 26 21 23 24 22 27 23 28 26 30 26 32 24 35 25 34 27 "
                   "36 28 32 28 33 30 30 30 29 32 26 31 24 34 21 32 19 33 18 30 15 30 16 28 13 28", "accent")
        head.line("20 26 22 25 24 25 26 25 28 27", "light")
        head.patch("22 26 26 26 26 27 24 29 22 27", "ink")
        head.line("24 29 22 30 20 29", "dark")
        head.line("24 29 26 30 28 29", "dark")
        s.eyes(head, (17, 22), (29, 22))
    else:
        head.patch("13 23 17 21 21 21 24 23 27 21 31 21 35 23 34 25 36 26 33 27 34 29 "
                   "31 29 30 32 26 31 24 34 21 32 19 33 18 30 15 30 15 28 13 28 14 26", "dark")
        head.line("17 23 20 23 23 25 27 23 31 23", "mid")
        head.line("19 26 22 27 24 29 27 26 30 25", "mid")
        tail = s.layer((24, 32), True, horizontal=s.swish)
        tail.shape("19 36 19 33 17 32 19 29 21 29 22 27 24 28 26 27 28 29 30 29 29 32 "
                   "31 33 28 35 26 35 25 37 23 36 22 38")
        tail.patch("19 32 21 30 22 30 23 29 24 30 26 28 28 30 27 32 28 33 26 34 25 35 "
                   "23 34 22 36 21 34", "light")
        tail.line("22 32 24 31 26 31 25 33 23 34", "accent")
    s.effect(40, 28, (33, 27))


def schnauzer(s):
    """Angular head, long rectangular beard, thick brows and lanky legs."""
    if s.direction == "west":
        s.paw(15, 37, 2, "dark", 5)
        s.paw(29, 36, 0, "dark", 5)
        tail = s.layer(vertical=s.swish)
        tail.shape("31 24 34 22 36 19 36 16 38 14 40 15 40 19 38 22 36 26 33 27")
        tail.line("38 16 38 19 36 22", "light")
        body = s.layer((24, 28), True)
        body.shape("12 23 16 21 22 22 27 21 32 21 35 23 36 27 36 31 33 33 28 33 "
                   "26 32 21 33 19 35 15 34 12 32 11 28")
        body.patch("13 27 17 29 22 30 27 28 31 28 34 27 35 28 35 30 33 32 28 32 26 31 21 32 19 34 15 33 13 31", "dark")
        body.line("16 24 20 24 22 25 26 23 30 23 32 24", "light")
        body.line("22 27 26 26 30 26", "mid")
        s.paw(15, 40, 0, "accent", 6)
        s.paw(29, 39, 2, "accent", 6)
        head = s.layer((13, 22), True)
        crown = "8 15 11 14 12 11 14 12 17 14 19 13 23 14 25 17 24 20 22 20 21 25 "
        beard_top = "4 23 7 21 11 22 13 20 16 23 18 23 17 27 "
        if s.look == "trimmed":
            head.shape(crown + "19 27 17 29 13 30 8 30 5 29 3 27 3 20 6 18")
            head.patch(beard_top + "15 28 13 29 8 29 5 28 4 27", "accent")
            head.line("8 24 9 26 9 28", "light")
            head.line("13 24 14 26 13 28", "light")
        elif s.look == "trimming":
            head.shape(crown + "20 27 18 29 17 34 15 33 13 35 11 33 9 34 8 31 5 30 4 28 3 27 3 20 6 18")
            head.patch(beard_top + "16 29 16 33 14 32 13 34 11 32 9 33 9 30 6 29 4 27", "accent")
            head.line("13 24 14 27 13 30 13 32", "light")
            head.line("8 24 9 26 9 28", "light")
            head.line("16 28 15 30", "mid")
        else:
            head.shape(crown + "20 27 19 31 16 34 14 32 12 34 10 32 8 33 7 31 5 31 4 28 3 27 3 20 6 18")
            head.patch(beard_top + "18 28 16 32 14 31 12 33 10 31 8 32 7 30 5 30 5 28 4 27", "accent")
            head.line("7 24 9 26 9 29 10 30", "light")
            head.line("12 24 13 26 12 29 12 31", "light")
            head.line("15 25 15 28 14 30", "mid")
        head.patch("18 15 22 14 24 17 23 19 21 18 21 21 19 23 17 20", "dark")
        head.line("20 16 22 17 22 18", "mid")
        head.patch("8 17 11 15 14 15 17 17 17 19 15 18 14 19 12 18 9 19 6 20", "light")
        head.box(3, 23, 5, 24, "ink")
        s.eyes(head, (10, 20))
        head.patch("8 18 11 17 14 18 13 19 9 19", "accent")
        s.effect(25, 29, (16, 25))
        return
    body = s.layer((24, 28), True)
    if s.direction == "south":
        tail = s.layer(horizontal=s.swish)
        tail.shape("27 24 31 20 32 16 34 15 35 16 35 19 33 22 30 26")
        tail.line("33 17 33 19 31 22", "light")
    body.shape("18 20 29 20 32 23 34 26 34 31 32 35 28 36 20 36 16 34 14 30 14 26 16 23")
    body.patch("15 27 17 30 21 33 26 33 31 29 33 28 33 31 31 34 28 35 20 35 17 33 15 30", "dark")
    body.line("16 27 17 24 19 22 22 22", "light")
    s.paw(15, 40, 0, "accent", 7)
    s.paw(27, 40, 2, "accent", 7)
    head = s.layer((24, 23), True)
    crown = "13 17 15 14 18 14 20 16 27 16 30 14 33 14 35 16 37 19 35 24 32 25 "
    short = s.direction == "south" and s.look == "trimmed"
    partial = s.direction == "south" and s.look == "trimming"
    if short:
        head.shape(crown + "31 28 29 30 26 31 23 31 20 31 17 30 15 28 15 25 12 24 11 21")
    elif partial:
        head.shape(crown + "31 28 29 30 27 31 25 31 23 35 20 34 18 36 16 34 15 31 15 25 12 24 11 21")
    else:
        head.shape(crown + "31 29 30 31 29 34 27 32 25 35 22 33 20 35 18 32 17 33 15 29 15 25 12 24 11 21")
    head.patch("12 20 15 16 17 15 19 17 18 19 18 22 15 23 13 23", "dark")
    head.patch("29 17 31 15 33 15 35 17 36 19 34 22 33 24 31 23 30 21", "dark")
    head.line("14 19 16 17 17 17", "mid")
    head.line("32 17 34 18 35 20", "mid")
    head.patch("19 18 21 17 27 17 29 18 30 21 27 20 24 21 21 20 18 22", "light")
    if s.direction == "south":
        beard_top = "16 26 18 23 21 24 24 22 27 24 30 23 31 25 "
        if short:
            head.patch(beard_top + "30 28 28 29 26 30 20 30 17 29 16 28", "accent")
            head.line("18 25 19 27 20 29", "light")
            head.line("29 25 29 27 27 29", "light")
            head.line("23 28 23 29 25 29", "mid")
        elif partial:
            head.patch(beard_top + "30 28 28 29 26 30 25 29 23 31 22 34 20 33 18 35 17 33 16 30", "accent")
            head.line("17 26 18 29 18 33", "light")
            head.line("27 26 28 28 26 29", "light")
            head.line("21 28 21 31 20 33", "mid")
        else:
            head.patch(beard_top + "30 29 30 31 29 33 27 31 25 34 22 32 20 34 18 31 17 32 16 29", "accent")
            head.line("18 25 19 28 20 29 20 32", "light")
            head.line("26 27 26 30 25 32", "light")
            head.line("29 25 30 26 29 28 28 30", "light")
            head.line("22 28 23 30 23 32", "mid")
        head.patch("22 25 26 25 27 26 25 28 23 28 21 26", "ink")
        head.points("23 25", "light")
        s.eyes(head, (17, 22), (29, 22))
        head.patch("16 21 18 19 21 19 22 20 19 21 17 21", "accent")
        head.patch("27 20 28 19 31 19 32 21 31 21 29 21", "accent")
    else:
        head.patch("16 24 19 21 22 22 25 22 28 21 31 24 30 28 28 31 25 31 21 31 18 30 17 28", "dark")
        head.line("18 25 20 24 23 25 26 24 29 24 30 25", "mid")
        head.line("20 27 22 28 25 27 28 27", "mid")
        head.points("21 19 23 18 24 19 27 19 28 20", "glint")
        tail = s.layer(horizontal=s.swish)
        tail.shape("23 37 22 34 24 33 24 29 26 28 28 29 28 32 26 35 25 37")
        tail.line("26 30 26 32 24 34", "light")
    s.effect(38, 28, (32, 25))


def draw_breed(breed, image, palette, direction, look, motion, frame):
    sprite = Sprite(image, palette, "west" if direction == "east" else direction, look, motion, frame)
    breed(sprite)
    if direction == "east":
        image.paste(ImageOps.mirror(image))


def palette(name, dark, mid, light, accent):
    return {"name": name, "dark": dark, "mid": mid, "light": light, "accent": accent}


def dog(identifier, name, description, breed, palettes):
    return {"id": identifier, "name": name, "description": description,
            "palettes": palettes, "draw": partial(draw_breed, breed)}


DOGS = [
    dog("toy-poodle", "Toy pudl", "Vysoká kudrnatá čupřina, bambulky na tlapkách a tenký čenich.", poodle, [
        palette("Meruňkový", "#bd8b70", "#e0b28d", "#f8d6ab", "#f5cfa8"),
        palette("Čokoládový", "#63404b", "#916052", "#be8e6f", "#bb8b76"),
        palette("Stříbrný", "#65596f", "#9d93a6", "#cfc5cc", "#bdb4be"),
    ]),
    dog("shih-tzu", "Shih-tzu", "Nízká postava, dlouhá splývavá srst a pěšinka nad plochým čenichem.", shih_tzu, [
        palette("Karamelem strakatý", "#855360", "#bc816a", "#eebc91", "#f3d6b0"),
        palette("Šedobílý", "#5a5271", "#8984a1", "#c3bed3", "#f1dee0"),
        palette("Černohnědý", "#4f3e4f", "#6c5766", "#b18883", "#d7a88e"),
    ]),
    dog("bichon-frise", "Bišonek", "Kulatá hlava jako obláček, drobné tmavé oči a huňatý zahnutý ocas.", bichon, [
        palette("Smetanový", "#baa2a6", "#ead7c6", "#fff1da", "#f4e5d4"),
        palette("Bílý s perleťovým stínem", "#a79bb7", "#ded4e0", "#fbf0f0", "#f0e1ea"),
        palette("Se šampaňskými odlesky", "#b99080", "#ddbb9f", "#ffe4c2", "#f0cdb0"),
    ]),
    dog("pomeranian", "Pomeranian", "Špičaté uši, liščí čenich, zubatá hříva a vysoko stočený ocas.", pomeranian, [
        palette("Zrzavý", "#9b5355", "#d28b61", "#f6b875", "#f4d19a"),
        palette("Černý s pálením", "#4f3d53", "#645064", "#9f7980", "#c88c69"),
        palette("Medově krémový", "#a97668", "#d5a67d", "#f8cf99", "#f6dfb8"),
    ]),
    dog("schnauzer", "Malý knírač", "Hranatá hlava, výrazné obočí, vousy a rovné tlapky.", schnauzer, [
        palette("Pepř a sůl", "#616077", "#8c8897", "#bcb3ba", "#d9cebf"),
        palette("Černostříbrný", "#433849", "#615768", "#928797", "#cec5cf"),
        palette("Smetanově plavý", "#a08989", "#c6ada0", "#ead6be", "#efdfc9"),
    ]),
]
