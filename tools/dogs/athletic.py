"""Four-direction silhouettes and hand-placed markings for five PsoHra dogs."""

from dataclasses import dataclass
from functools import partial

from PIL import Image, ImageColor, ImageDraw, ImageOps


INK = "#513648"
EYE = "#392533"
CREAM = "#fff2d0"

Point = tuple[int, int]
Shape = tuple[Point, ...]


@dataclass(frozen=True)
class View:
    body: Shape
    head: Shape
    ears: tuple[Shape, ...]
    tail: Shape
    paws: tuple[Point, ...]
    leg_height: int
    leg_width: int


@dataclass(frozen=True)
class Breed:
    kind: str
    west: View
    south: View
    north: View


HUSKY = Breed(
    "husky",
    west=View(
        body=((11, 22), (17, 17), (25, 16), (33, 17), (38, 21), (39, 27),
              (36, 33), (30, 34), (25, 31), (19, 34), (14, 32), (11, 28)),
        head=((8, 16), (12, 12), (20, 13), (24, 18), (24, 23), (21, 27),
              (16, 29), (13, 27), (7, 27), (4, 24), (4, 21)),
        ears=(((8, 17), (7, 8), (8, 6), (13, 10), (15, 15)),
              ((15, 15), (15, 6), (17, 4), (21, 8), (23, 16), (21, 18))),
        tail=((34, 23), (38, 19), (40, 15), (39, 12), (36, 12), (35, 8),
              (39, 7), (43, 9), (45, 13), (44, 19), (41, 24), (38, 27)),
        paws=((17, 37), (33, 37), (15, 39), (35, 39)), leg_height=8, leg_width=5,
    ),
    south=View(
        body=((15, 20), (19, 16), (28, 16), (33, 20), (35, 27), (33, 34),
              (28, 37), (19, 37), (14, 33), (12, 27)),
        head=((13, 14), (18, 10), (28, 10), (34, 14), (36, 22), (32, 28),
              (27, 31), (21, 31), (15, 28), (11, 23)),
        ears=(((12, 18), (10, 8), (11, 5), (16, 7), (21, 13), (18, 19)),
              ((28, 14), (32, 7), (37, 5), (38, 8), (36, 18), (32, 20))),
        tail=((26, 21), (28, 15), (31, 10), (31, 8), (27, 7), (26, 5),
              (32, 4), (36, 7), (37, 12), (34, 19), (31, 22)),
        paws=((17, 36), (31, 36), (19, 40), (28, 40)), leg_height=7, leg_width=5,
    ),
    north=View(
        body=((16, 19), (22, 16), (28, 16), (33, 20), (35, 29), (33, 35),
              (28, 38), (20, 38), (14, 34), (13, 28)),
        head=((13, 15), (19, 10), (29, 10), (35, 16), (35, 22), (31, 26),
              (17, 26), (12, 22)),
        ears=(((13, 19), (10, 8), (11, 5), (15, 7), (21, 14), (18, 20)),
              ((28, 14), (32, 7), (37, 5), (38, 8), (35, 19), (32, 20))),
        tail=((23, 36), (24, 33), (28, 29), (32, 26), (32, 23), (29, 21),
              (29, 18), (34, 18), (38, 22), (38, 27), (34, 32), (29, 37), (25, 39)),
        paws=((18, 29), (30, 29), (17, 40), (31, 40)), leg_height=6, leg_width=5,
    ),
)

DALMATIAN = Breed(
    "dalmatian",
    west=View(
        body=((10, 20), (16, 17), (23, 18), (31, 18), (36, 20), (39, 24),
              (37, 30), (33, 33), (28, 29), (22, 29), (17, 33), (12, 32), (9, 26)),
        head=((7, 15), (10, 11), (17, 11), (22, 14), (24, 18), (21, 23),
              (17, 25), (9, 25), (4, 24), (3, 20), (5, 17)),
        ears=(((16, 12), (21, 13), (24, 15), (24, 20), (21, 26),
               (18, 27), (16, 25), (15, 18)),),
        tail=((34, 20), (38, 19), (41, 16), (42, 12), (44, 11), (45, 13),
              (44, 18), (41, 22), (38, 25), (35, 25)),
        paws=((16, 37), (33, 37), (14, 40), (36, 40)), leg_height=12, leg_width=4,
    ),
    south=View(
        body=((18, 17), (28, 17), (33, 22), (34, 29), (30, 35), (18, 35), (14, 30), (14, 22)),
        head=((16, 13), (20, 10), (28, 10), (32, 13), (33, 20), (31, 22),
              (30, 28), (27, 31), (21, 31), (18, 28), (17, 22), (15, 20)),
        ears=(((17, 13), (12, 13), (9, 17), (10, 22), (12, 27), (16, 25), (18, 19)),
              ((30, 13), (35, 13), (38, 17), (38, 21), (35, 27), (32, 24), (30, 19))),
        tail=((27, 22), (31, 18), (35, 15), (37, 11), (37, 7), (39, 6),
              (40, 10), (39, 15), (35, 20), (31, 24)),
        paws=((17, 36), (31, 37), (20, 40), (28, 40)), leg_height=10, leg_width=4,
    ),
    north=View(
        body=((19, 17), (27, 17), (31, 21), (31, 26), (34, 32), (32, 37),
              (27, 39), (20, 39), (15, 36), (14, 31), (17, 25), (17, 20)),
        head=((16, 13), (20, 9), (28, 9), (32, 13), (33, 19), (29, 26), (19, 26), (15, 21)),
        ears=(((16, 13), (12, 13), (10, 17), (10, 22), (13, 27), (16, 25), (18, 19)),
              ((30, 13), (35, 13), (38, 17), (37, 23), (35, 27), (32, 25), (30, 19))),
        tail=((22, 37), (25, 33), (30, 30), (34, 27), (35, 23), (37, 22),
              (38, 24), (36, 29), (33, 32), (27, 35), (26, 38)),
        paws=((18, 30), (30, 30), (17, 40), (31, 40)), leg_height=7, leg_width=4,
    ),
)

GREYHOUND = Breed(
    "greyhound",
    west=View(
        body=((11, 20), (16, 15), (22, 14), (29, 15), (35, 17), (39, 21),
              (38, 28), (34, 32), (31, 31), (28, 26), (23, 26), (18, 32),
              (13, 32), (12, 28), (9, 23)),
        head=((7, 13), (12, 8), (19, 9), (23, 13), (24, 19), (20, 23),
              (16, 22), (12, 19), (5, 18), (2, 16), (3, 13)),
        ears=(((17, 10), (20, 6), (25, 7), (27, 10), (23, 13), (20, 15), (18, 13)),),
        tail=((36, 20), (40, 22), (43, 28), (44, 34), (43, 37), (40, 39),
              (38, 38), (41, 35), (41, 31), (38, 26), (36, 26)),
        paws=((15, 37), (33, 38), (13, 40), (37, 40)), leg_height=15, leg_width=3,
    ),
    south=View(
        body=((19, 16), (28, 16), (31, 20), (32, 26), (29, 34), (25, 37),
              (21, 37), (17, 34), (15, 25), (16, 20)),
        head=((17, 12), (20, 8), (27, 8), (31, 12), (31, 18), (29, 23),
              (27, 28), (24, 31), (21, 28), (19, 23), (16, 18)),
        ears=(((18, 11), (15, 7), (10, 8), (10, 11), (13, 14), (17, 15)),
              ((29, 11), (32, 7), (37, 8), (37, 11), (34, 14), (30, 15))),
        tail=((29, 26), (34, 26), (38, 29), (39, 33), (37, 37), (35, 37),
              (36, 32), (34, 30), (30, 31)),
        paws=((17, 36), (30, 37), (20, 40), (27, 40)), leg_height=13, leg_width=3,
    ),
    north=View(
        body=((20, 15), (27, 15), (30, 19), (30, 26), (33, 32), (32, 35),
              (29, 38), (19, 38), (15, 34), (15, 31), (18, 25), (18, 20)),
        head=((17, 13), (20, 7), (27, 7), (30, 12), (32, 18), (28, 22), (19, 22), (16, 18)),
        ears=(((18, 11), (15, 7), (10, 8), (10, 11), (13, 14), (17, 15)),
              ((29, 11), (32, 7), (37, 8), (37, 11), (34, 14), (30, 15))),
        tail=((22, 36), (25, 36), (31, 37), (36, 35), (38, 31), (40, 32),
              (38, 37), (34, 40), (29, 40), (24, 39)),
        paws=((19, 29), (28, 29), (17, 40), (30, 40)), leg_height=8, leg_width=3,
    ),
)

JACK_RUSSELL = Breed(
    "jack-russell",
    west=View(
        body=((11, 24), (16, 19), (25, 18), (32, 19), (36, 23),
              (36, 30), (32, 34), (26, 33), (22, 31), (15, 34), (12, 31)),
        head=((8, 16), (13, 12), (20, 13), (24, 18), (24, 23),
              (20, 27), (14, 28), (8, 26), (5, 24), (5, 20)),
        ears=(((17, 13), (23, 12), (26, 15), (24, 19), (20, 22),
               (17, 20), (18, 16)),),
        tail=((32, 22), (35, 18), (37, 12), (40, 11), (42, 13),
              (40, 19), (37, 24), (34, 27)),
        paws=((16, 37), (32, 37), (14, 40), (34, 40)), leg_height=8, leg_width=4,
    ),
    south=View(
        body=((17, 20), (29, 20), (33, 24), (33, 31),
              (29, 37), (19, 37), (15, 32), (14, 25)),
        head=((15, 16), (19, 12), (29, 12), (33, 16), (34, 22),
              (32, 27), (28, 31), (20, 31), (16, 26), (13, 22)),
        ears=(((17, 14), (13, 12), (9, 14), (10, 18), (13, 22), (16, 20)),
              ((30, 14), (34, 12), (38, 14), (37, 18), (34, 22), (31, 20))),
        tail=((29, 23), (32, 19), (34, 14), (34, 11), (36, 9),
              (38, 11), (38, 15), (35, 21), (32, 24)),
        paws=((16, 36), (31, 36), (19, 40), (28, 40)), leg_height=6, leg_width=4,
    ),
    north=View(
        body=((18, 20), (28, 20), (32, 25), (34, 31),
              (31, 37), (27, 39), (20, 39), (15, 35), (14, 31), (15, 24)),
        head=((15, 16), (19, 12), (28, 12), (33, 16), (34, 21),
              (31, 26), (17, 26), (13, 22)),
        ears=(((17, 14), (13, 12), (9, 14), (10, 18), (13, 22), (16, 20)),
              ((30, 14), (34, 12), (38, 14), (37, 18), (34, 22), (31, 20))),
        tail=((22, 36), (24, 33), (25, 30), (25, 26), (27, 24),
              (30, 26), (29, 31), (27, 35), (26, 38)),
        paws=((17, 29), (30, 29), (17, 40), (31, 40)), leg_height=6, leg_width=4,
    ),
)

CORGI = Breed(
    "corgi",
    west=View(
        body=((10, 24), (16, 21), (24, 21), (32, 21), (38, 23), (41, 28),
              (40, 33), (36, 37), (17, 37), (12, 34), (9, 29)),
        head=((8, 18), (14, 15), (20, 16), (24, 20), (25, 27), (20, 32),
              (13, 32), (10, 30), (6, 29), (4, 25), (5, 21)),
        ears=(((9, 20), (6, 14), (5, 9), (7, 6), (10, 7), (14, 11), (16, 16), (15, 20)),
              ((16, 20), (15, 15), (16, 8), (19, 5), (22, 6), (25, 10),
               (25, 15), (23, 20), (20, 21))),
        tail=((38, 28), (41, 23), (44, 22), (45, 24), (44, 28), (41, 31)),
        paws=((17, 38), (35, 38), (14, 40), (38, 40)), leg_height=5, leg_width=6,
    ),
    south=View(
        body=((16, 22), (23, 19), (29, 20), (34, 24), (36, 31), (33, 36),
              (27, 38), (19, 38), (13, 35), (11, 31), (12, 26)),
        head=((13, 18), (18, 15), (28, 15), (34, 18), (36, 23), (35, 28),
              (30, 33), (18, 33), (13, 30), (11, 26)),
        ears=(((12, 23), (8, 19), (5, 12), (5, 8), (7, 5), (11, 5),
               (15, 8), (19, 15), (19, 21)),
              ((29, 17), (33, 9), (37, 5), (41, 5), (43, 8), (43, 12),
               (41, 18), (37, 23), (32, 23))),
        tail=((31, 28), (35, 23), (38, 23), (39, 26), (37, 29), (33, 31)),
        paws=((15, 37), (33, 37), (19, 40), (29, 40)), leg_height=5, leg_width=6,
    ),
    north=View(
        body=((17, 20), (29, 20), (34, 24), (36, 29), (36, 34),
              (32, 39), (26, 40), (22, 39), (18, 40), (12, 36), (11, 30), (13, 24)),
        head=((13, 17), (18, 14), (29, 14), (35, 18), (36, 23),
              (31, 28), (16, 28), (11, 23)),
        ears=(((12, 23), (8, 19), (5, 12), (5, 8), (7, 5), (11, 5),
               (15, 8), (19, 15), (19, 21)),
              ((29, 17), (33, 9), (37, 5), (41, 5), (43, 8), (43, 12),
               (41, 18), (37, 23), (32, 23))),
        tail=((21, 37), (22, 34), (25, 32), (27, 33), (27, 36), (25, 39), (22, 40)),
        paws=((15, 30), (33, 30), (15, 40), (32, 40)), leg_height=5, leg_width=6,
    ),
)


def palette(name, dark, mid, light, accent, *, marking=CREAM, iris=EYE):
    return dict(name=name, dark=dark, mid=mid, light=light, accent=accent, marking=marking, iris=iris)


def blend(color, toward, numerator, denominator=4):
    first = ImageColor.getrgb(color) if isinstance(color, str) else color
    second = ImageColor.getrgb(toward) if isinstance(toward, str) else toward
    return tuple((a * (denominator - numerator) + b * numerator) // denominator
                 for a, b in zip(first, second))


def position(points, dx=0, dy=0):
    return [(x + dx, y + dy) for x, y in points]


def paint(draw, points, fill, dx=0, dy=0, outline=None):
    draw.polygon(position(points, dx, dy), fill=fill, outline=outline)


def stroke(draw, points, fill, dx=0, dy=0):
    draw.line(position(points, dx, dy), fill=fill, width=1)


def dabs(draw, points, fill, dx=0, dy=0):
    draw.point(position(points, dx, dy), fill=fill)


def decorated(image, shape, color, dx, dy, decorate):
    """Paint a silhouette, then keep its shading and markings inside the outline."""
    paint(ImageDraw.Draw(image), shape, color, dx, dy, INK)
    details = Image.new("RGBA", image.size)
    decorate(ImageDraw.Draw(details))
    mask = Image.new("L", image.size)
    paint(ImageDraw.Draw(mask), shape, 255, dx, dy, 0)
    image.alpha_composite(Image.composite(details, Image.new("RGBA", image.size), mask))


def fitted(shape, amount):
    """Inset the outer points by a pixel while preserving distinct peaks and angles."""
    middle = (min(x for x, y in shape) + max(x for x, y in shape)) // 2
    return tuple((x + amount if x < middle - 3 else x - amount if x > middle + 3 else x, y)
                 for x, y in shape)


def tufts(draw, body, coat, look, dx, dy, is_side, direction):
    if look not in ("overgrown", "trimming"):
        return
    body_left = min(x for x, y in body)
    body_right = max(x for x, y in body)
    if is_side:
        shoulder = min(body, key=lambda point: point[1])
        rump = max(body, key=lambda point: point[0])
        positions = [(rump[0] - 1, rump[1] + 1, 1), (shoulder[0] + 2, shoulder[1], -1)]
        if look == "overgrown":
            belly = max(body, key=lambda point: point[1])
            positions += [(belly[0], belly[1] - 1, -1)]
    else:
        left = min(body, key=lambda point: point[0])
        right = max(body, key=lambda point: point[0])
        positions = [(right[0] - 1, right[1] - 2, 1)]
        if look == "overgrown":
            positions += [(left[0] + 1, left[1] - 2, -1)]
            if direction == "south":
                positions += [(body_left + 4, 24, -1), (body_right - 4, 24, 1)]
    for x, y, flip in positions:
        points = [(-3, 0), (-1, -3), (0, -2), (3, -4), (2, -1), (4, 0), (2, 3), (-2, 3)]
        paint(draw, [(px * flip + x, py + y) for px, py in points], coat["mid"], dx, dy, INK)


RUFF = {
    "husky": {
        "west": ((21, 18), (25, 19), (26, 23), (24, 27), (25, 28), (22, 29),
                 (21, 34), (19, 33), (17, 37), (16, 34), (13, 36), (14, 32),
                 (11, 32), (13, 28), (12, 26), (15, 22)),
        "south": ((15, 18), (19, 18), (21, 24), (20, 34), (16, 36), (14, 33),
                  (10, 35), (11, 31), (8, 30), (10, 27), (8, 26), (11, 24), (11, 21)),
        "north": ((16, 15), (21, 17), (21, 29), (17, 31), (15, 29), (11, 32),
                  (11, 28), (8, 28), (10, 25), (8, 24), (11, 22), (11, 19)),
    },
    "dalmatian": {
        "west": ((18, 18), (23, 18), (26, 21), (24, 25), (23, 27), (21, 26),
                 (20, 31), (17, 30), (15, 34), (13, 32), (11, 33), (12, 28), (11, 25)),
        "south": ((17, 19), (20, 21), (19, 30), (15, 34), (14, 32), (11, 34),
                  (12, 30), (10, 30), (12, 27), (12, 23)),
        "north": ((16, 17), (20, 22), (20, 30), (14, 31), (13, 29), (10, 30),
                  (12, 26), (10, 25), (13, 23), (13, 20)),
    },
    "greyhound": {
        "west": ((19, 17), (23, 17), (25, 20), (23, 23), (24, 24), (21, 25),
                 (19, 28), (17, 28), (15, 34), (13, 31), (10, 31), (11, 27), (11, 23)),
        "south": ((19, 18), (21, 22), (20, 31), (16, 34), (15, 31), (12, 32),
                  (13, 28), (11, 28), (13, 24), (14, 21)),
        "north": ((19, 14), (21, 18), (21, 27), (17, 30), (16, 28), (13, 29),
                  (14, 26), (12, 24), (15, 21), (15, 18)),
    },
    "jack-russell": {
        "west": ((16, 18), (22, 17), (25, 20), (24, 23), (26, 25), (23, 27),
                 (23, 30), (20, 30), (18, 34), (16, 31), (12, 35), (12, 30),
                 (9, 30), (11, 26), (8, 26), (11, 22)),
        "south": ((16, 17), (20, 20), (21, 28), (18, 35), (15, 32), (12, 35),
                  (12, 31), (9, 31), (11, 28), (8, 27), (11, 24), (11, 21)),
        "north": ((17, 16), (21, 20), (21, 26), (18, 32), (15, 29), (12, 31),
                  (12, 27), (9, 27), (11, 24), (10, 22), (13, 20)),
    },
}


def groomed_ruff(draw, kind, facing, coat, look, dx, dy):
    if kind not in RUFF or look not in ("overgrown", "trimming"):
        return
    shape = RUFF[kind][facing]
    color = coat["marking"] if kind in ("husky", "jack-russell") else coat["mid"]
    if facing == "west":
        if look == "trimming":
            # Keep an uneven lock above the clipped front edge of the neck.
            shape = tuple((max(x, 14), y if y < 28 else 28 + (y - 28) // 2) for x, y in shape)
        paint(draw, shape, color, dx, dy, INK)
        stroke(draw, ((20, 25), (18, 28), (18, 30)), blend(color, coat["dark"], 1), dx, dy)
        return
    right = tuple((47 - x, y) for x, y in shape)
    paint(draw, right, blend(color, coat["mid"], 1), dx, dy, INK)
    if look == "overgrown":
        paint(draw, shape, color, dx, dy, INK)
        x, y = min(shape)
        dabs(draw, ((x + 2, y), (x + 3, y + 1)), coat["light"], dx, dy)


def leg(draw, x, y, height, width, coat, back, step, lift, dx, breed):
    top_x = x + dx
    top_y = y - height
    x = top_x + step
    y -= lift
    fur = coat["dark"] if back else coat["mid"]
    toe = coat["light"] if breed == "greyhound" else coat["marking"]
    if back:
        toe = blend(toe, coat["dark"], 2)
    shape = ((top_x - width // 2, top_y), (top_x + width // 2 - 1, top_y),
             (x + width // 2, y - 2), (x + width // 2 + 1, y - 1),
             (x + width // 2, y), (x - width // 2, y), (x - width // 2 - 1, y - 1))
    paint(draw, shape, fur, outline=INK)
    if width >= 4:
        stroke(draw, ((x - width // 2 + 1, y - 2), (x + width // 2 - 1, y - 2)), toe)
    else:
        dabs(draw, ((x, y - 2),), toe)


def tail(image, view, coat, breed, dx, dy, wag):
    shape = view.tail
    base_x, _ = shape[0]
    wavy = [(x + (wag if abs(x - base_x) > 3 else 0), y) for x, y in shape]
    color = coat["dark"] if breed == "greyhound" else coat["mid"]
    if breed != "husky":
        paint(ImageDraw.Draw(image), wavy, color, dx, dy, INK)
        return

    def markings(draw):
        x, y = min(wavy, key=lambda point: point[1])
        paint(draw, ((x - 3, y - 1), (x + 5, y - 1), (x + 5, y + 3),
                     (x + 2, y + 5), (x, y + 4), (x - 3, y + 2)), coat["marking"], dx, dy)

    decorated(image, wavy, color, dx, dy, markings)


def ears(draw, view, coat, breed, dx, dy, flick, facing, wet):
    for index, points in enumerate(view.ears):
        ear_x = flick if index == 0 else -flick
        ear_y = 1 if wet and breed in ("husky", "corgi") else 0
        fill = coat["accent"] if breed in ("dalmatian", "jack-russell") else coat["dark"]
        paint(draw, points, fill, dx + ear_x, dy + ear_y, INK)
        if facing == "north":
            continue
        highest = min(y for x, y in points)
        center = sum(x for x, y in points) // len(points)
        inner = blend(fill, "#f1b09a", 2 if breed == "corgi" else 1)
        if breed == "corgi":
            shape = ((center - 3, highest + 3), (center - 1, highest + 2), (center + 2, highest + 5),
                     (center + 4, highest + 10), (center + 1, highest + 12), (center - 1, highest + 8))
            if index == 1:
                shape = tuple((2 * center - x, y) for x, y in shape)
            paint(draw, shape, inner, dx + ear_x, dy + ear_y)
        elif breed == "husky":
            paint(draw, ((center - 1, highest + 3), (center + 2, highest + 6),
                         (center + 2, highest + 9), (center - 2, highest + 8)), inner, dx + ear_x, dy + ear_y)
        else:
            dabs(draw, ((center - 1, highest + 2), (center, highest + 2),
                        (center + 1, highest + 3)), inner, dx + ear_x, dy + ear_y)


def body_color(draw, kind, facing, coat, x, y, look):
    light, dark, spot, cream = (coat[key] for key in ("light", "dark", "accent", "marking"))
    if facing == "west":
        if kind == "husky":
            paint(draw, ((17, 19), (25, 17), (32, 18), (37, 22), (35, 24),
                         (31, 23), (25, 22), (21, 23)), dark, x, y)
            paint(draw, ((16, 27), (21, 28), (26, 26), (30, 27), (33, 30),
                         (32, 32), (28, 31), (25, 29), (20, 32), (16, 31)), cream, x, y)
            if look == "trimmed":
                dabs(draw, ((25, 19), (29, 20)), blend(light, dark, 1), x, y)
            else:
                stroke(draw, ((23, 19), (27, 19), (30, 20)), light, x, y)
        elif kind == "dalmatian":
            paint(draw, ((17, 19), (24, 19), (29, 20), (31, 22), (22, 23), (17, 23)), light, x, y)
            paint(draw, ((23, 20), (25, 20), (26, 21), (25, 23), (23, 23), (22, 22)), spot, x, y)
            paint(draw, ((29, 25), (31, 24), (33, 25), (33, 27), (31, 28), (29, 27)), spot, x, y)
            paint(draw, ((34, 20), (36, 21), (35, 23), (33, 22)), spot, x, y)
            dabs(draw, ((19, 28), (20, 29), (35, 29), (27, 24), (37, 24)), spot, x, y)
        elif kind == "greyhound":
            paint(draw, ((19, 16), (24, 16), (31, 17), (35, 20), (29, 19), (25, 21), (20, 22)), light, x, y)
            paint(draw, ((25, 23), (31, 22), (36, 24), (36, 27), (34, 29),
                         (32, 28), (29, 25), (25, 25)), dark, x, y)
            stroke(draw, ((20, 18), (19, 21), (18, 23)), cream, x, y)
        elif kind == "jack-russell":
            paint(draw, ((25, 20), (31, 20), (34, 23), (32, 27), (29, 28), (25, 26),
                         (22, 22)), spot, x, y)
            stroke(draw, ((26, 22), (29, 21), (31, 22)), blend(spot, light, 1), x, y)
            dabs(draw, ((25, 29), (28, 30), (32, 31), (19, 31)), dark, x, y)
        else:
            paint(draw, ((20, 23), (27, 22), (32, 23), (37, 25), (35, 27), (27, 25),
                         (21, 26)), light, x, y)
            paint(draw, ((21, 33), (28, 34), (33, 33), (38, 31), (37, 34), (34, 35),
                         (21, 35), (17, 34)), cream, x, y)
            stroke(draw, ((29, 28), (34, 28), (36, 29)), spot, x, y)
    elif facing == "north":
        if kind == "husky":
            paint(draw, ((17, 21), (22, 20), (28, 20), (32, 23), (32, 27),
                         (29, 29), (24, 28), (19, 30), (16, 27)), dark, x, y)
            if look == "trimmed":
                dabs(draw, ((19, 28), (21, 31)), blend(cream, coat["mid"], 2), x, y)
            else:
                stroke(draw, ((18, 27), (19, 31), (22, 34)), cream, x, y)
            stroke(draw, ((20, 22), (24, 21), (27, 22)), light, x, y)
        elif kind == "dalmatian":
            paint(draw, ((19, 23), (21, 22), (23, 23), (22, 25), (20, 26), (18, 25)), spot, x, y)
            paint(draw, ((25, 27), (27, 26), (29, 27), (29, 29), (27, 30), (25, 29)), spot, x, y)
            paint(draw, ((17, 30), (19, 29), (21, 31), (21, 33), (18, 34), (16, 32)), spot, x, y)
            dabs(draw, ((24, 33), (31, 31), (30, 34), (22, 36)), spot, x, y)
        elif kind == "greyhound":
            paint(draw, ((21, 19), (24, 20), (27, 23), (27, 28), (23, 32),
                         (19, 33), (19, 29)), light, x, y)
            stroke(draw, ((18, 34), (21, 36), (29, 35), (31, 33)), dark, x, y)
        elif kind == "jack-russell":
            paint(draw, ((22, 23), (28, 23), (31, 26), (31, 30), (28, 33),
                         (23, 32), (22, 28), (19, 26)), spot, x, y)
            stroke(draw, ((23, 27), (25, 25), (28, 25)), blend(spot, light, 1), x, y)
        else:
            paint(draw, ((16, 24), (23, 22), (30, 23), (33, 27), (31, 31),
                         (25, 32), (19, 30), (15, 29)), light, x, y)
            paint(draw, ((13, 31), (18, 29), (22, 31), (24, 34), (26, 31),
                         (30, 29), (34, 31), (34, 34), (31, 37), (27, 38),
                         (23, 37), (18, 38), (14, 35)), cream, x, y)
            stroke(draw, ((23, 33), (23, 36), (24, 37)), dark, x, y)
    elif kind in ("husky", "corgi", "jack-russell"):
        paint(draw, ((18, 28), (22, 27), (27, 28), (31, 30), (29, 34), (26, 36),
                     (21, 36), (17, 33)), cream, x, y)
    elif kind == "dalmatian":
        paint(draw, ((16, 27), (18, 27), (19, 29), (18, 31), (16, 30)), spot, x, y)
        dabs(draw, ((30, 30), (31, 31), (21, 34), (29, 33)), spot, x, y)
    else:
        paint(draw, ((19, 27), (23, 26), (27, 28), (28, 32), (25, 35),
                     (22, 35), (20, 32)), cream, x, y)


def head_color(draw, kind, facing, coat, x, y):
    light, dark, spot, cream = (coat[key] for key in ("light", "dark", "accent", "marking"))
    if facing == "north":
        if kind == "husky":
            paint(draw, ((16, 15), (20, 12), (27, 12), (31, 14), (31, 17),
                         (27, 19), (20, 18), (16, 19)), dark, x, y)
            stroke(draw, ((16, 20), (18, 22), (21, 23)), cream, x, y)
            stroke(draw, ((29, 23), (32, 20)), cream, x, y)
        elif kind == "dalmatian":
            paint(draw, ((17, 16), (19, 14), (21, 15), (21, 17), (19, 18)), spot, x, y)
            dabs(draw, ((26, 12), (29, 18), (27, 21)), spot, x, y)
            stroke(draw, ((22, 20), (24, 20), (26, 21)), light, x, y)
        elif kind == "jack-russell":
            paint(draw, ((17, 16), (20, 14), (24, 14), (25, 18), (22, 22),
                         (18, 23), (15, 21)), spot, x, y)
            stroke(draw, ((25, 14), (26, 17), (25, 21), (23, 23)), cream, x, y)
        elif kind == "corgi":
            stroke(draw, ((16, 19), (21, 16), (27, 16), (31, 18)), light, x, y)
            paint(draw, ((15, 22), (20, 23), (23, 25), (27, 24), (32, 22),
                         (32, 25), (29, 26), (18, 26)), cream, x, y)
        else:
            paint(draw, ((20, 11), (23, 9), (26, 10), (28, 14), (27, 17),
                         (22, 17), (19, 15)), light, x, y)
        return
    if facing == "west":
        if kind == "husky":
            paint(draw, ((5, 22), (9, 20), (11, 17), (16, 17), (17, 19), (20, 18),
                         (21, 21), (19, 25), (15, 27), (12, 25), (7, 25)), cream, x, y)
            stroke(draw, ((10, 15), (13, 14), (17, 14)), light, x, y)
        elif kind == "dalmatian":
            paint(draw, ((7, 17), (10, 14), (15, 13), (17, 15), (16, 19), (11, 20)), light, x, y)
            paint(draw, ((6, 22), (10, 22), (13, 21), (17, 21), (19, 20),
                         (18, 23), (15, 24), (9, 24)), blend(dark, "#a77868", 1), x, y)
            paint(draw, ((18, 14), (21, 15), (20, 18), (19, 19), (17, 17)), spot, x, y)
            dabs(draw, ((11, 14), (7, 20), (15, 23), (16, 22)), spot, x, y)
        elif kind == "greyhound":
            paint(draw, ((4, 14), (9, 13), (13, 10), (17, 10), (19, 13),
                         (17, 15), (13, 15), (10, 17), (5, 16)), light, x, y)
            stroke(draw, ((11, 17), (15, 19), (19, 20)), dark, x, y)
        elif kind == "jack-russell":
            paint(draw, ((12, 15), (17, 14), (20, 16), (21, 21), (18, 25),
                         (14, 24), (12, 20)), spot, x, y)
            paint(draw, ((7, 21), (10, 20), (12, 21), (13, 24), (11, 26), (8, 24)), cream, x, y)
            stroke(draw, ((13, 17), (15, 16)), blend(spot, cream, 1), x, y)
        else:
            paint(draw, ((5, 24), (10, 23), (13, 24), (15, 26), (19, 25),
                         (22, 24), (21, 28), (18, 30), (12, 30), (7, 28)), cream, x, y)
            stroke(draw, ((10, 20), (13, 18), (17, 18)), light, x, y)
    elif kind == "husky":
        paint(draw, ((14, 21), (16, 16), (20, 16), (23, 20), (25, 20),
                     (28, 16), (32, 17), (34, 21), (31, 26), (26, 29),
                     (21, 29), (16, 26)), cream, x, y)
        paint(draw, ((17, 18), (19, 18), (20, 20), (18, 20)), dark, x, y)
        paint(draw, ((29, 18), (31, 18), (31, 20), (28, 20)), dark, x, y)
        stroke(draw, ((20, 12), (23, 12), (25, 13)), light, x, y)
    elif kind == "dalmatian":
        paint(draw, ((19, 13), (23, 12), (27, 12), (29, 15), (28, 19),
                     (25, 21), (22, 21), (19, 19)), light, x, y)
        paint(draw, ((17, 15), (19, 14), (20, 15), (19, 17), (17, 17)), spot, x, y)
        paint(draw, ((28, 14), (30, 14), (31, 16), (30, 18), (28, 17)), spot, x, y)
        dabs(draw, ((22, 14), (26, 16), (26, 17), (19, 23), (28, 24)), spot, x, y)
    elif kind == "greyhound":
        paint(draw, ((20, 13), (22, 10), (26, 10), (28, 13), (27, 17), (25, 21),
                     (23, 22), (21, 19)), light, x, y)
        muzzle = blend(coat["mid"], "#3f4b68", 1)
        paint(draw, ((22, 21), (24, 20), (26, 21), (28, 23), (27, 25), (24, 29),
                     (21, 26), (20, 23)), muzzle, x, y)
        stroke(draw, ((19, 19), (20, 23), (22, 25)), dark, x, y)
        stroke(draw, ((28, 19), (27, 23), (26, 25)), dark, x, y)
    elif kind == "jack-russell":
        paint(draw, ((16, 18), (20, 14), (22, 14), (23, 17), (21, 21),
                     (19, 25), (16, 24), (15, 21)), spot, x, y)
        paint(draw, ((28, 14), (31, 16), (32, 19), (31, 23), (28, 23), (27, 19)), spot, x, y)
        paint(draw, ((24, 15), (24, 19), (26, 23), (28, 25), (27, 28),
                     (21, 28), (19, 26), (22, 23)), cream, x, y)
    else:
        paint(draw, ((24, 16), (26, 18), (25, 22), (28, 24), (32, 23),
                     (34, 25), (31, 29), (28, 31), (20, 31), (16, 29),
                     (13, 26), (16, 25), (20, 24), (22, 22), (22, 18)), cream, x, y)
        stroke(draw, ((16, 20), (18, 18), (20, 18)), light, x, y)
        stroke(draw, ((28, 18), (30, 19)), light, x, y)


FRONT_FACE = {
    "husky": (18, 29, 21, 24, 25),
    "dalmatian": (19, 28, 20, 24, 25),
    "greyhound": (19, 28, 15, 24, 25),
    "jack-russell": (19, 29, 21, 24, 25),
    "corgi": (17, 30, 23, 24, 26),
}
SIDE_FACE = {
    "husky": (13, 20, 5, 22),
    "dalmatian": (12, 18, 4, 21),
    "greyhound": (13, 13, 3, 15),
    "jack-russell": (14, 19, 6, 22),
    "corgi": (13, 23, 5, 25),
}


def face(draw, breed, facing, coat, dx, dy, blinking, startled):
    if facing == "north":
        return
    if facing == "south":
        left, right, ey, nx, ny = FRONT_FACE[breed]
        eyes = (left, right)
    else:
        left, ey, nx, ny = SIDE_FACE[breed]
        eyes = (left,)
    for ex in eyes:
        if not blinking and ((breed == "dalmatian" and facing == "west")
                             or (breed == "greyhound" and facing == "south")):
            paint(draw, ((ex, ey - 1), (ex + 1, ey - 1), (ex + 2, ey),
                         (ex + 2, ey + 1), (ex + 1, ey + 2), (ex, ey + 2),
                         (ex - 1, ey + 1), (ex - 1, ey)), EYE, dx, dy)
            dabs(draw, ((ex, ey),), "#fff3db", dx, dy)
            dabs(draw, ((ex + 1, ey + 1),), "#91665d", dx, dy)
            continue
        stroke(draw, ((ex, ey), (ex + 1, ey)), EYE, dx, dy)
        if not blinking:
            stroke(draw, ((ex, ey + 1), (ex + 1, ey + 1)), EYE, dx, dy)
            dabs(draw, ((ex, ey),), "#fff1d8", dx, dy)
            dabs(draw, ((ex, ey + 1),), blend(coat["iris"], EYE, 1), dx, dy)
            dabs(draw, ((ex + 1, ey + 2),), EYE, dx, dy)
        if startled:
            dabs(draw, ((ex, ey - 1),), coat["light"], dx, dy)
    paint(draw, ((nx - 1, ny), (nx + 1, ny), (nx + 1, ny + 1),
                 (nx, ny + 2), (nx - 1, ny + 1)), EYE, dx, dy)
    dabs(draw, ((nx, ny),), "#866471", dx, dy)
    if breed in ("corgi", "husky", "jack-russell"):
        y = ny + (3 if facing == "south" else 2)
        if facing == "south":
            stroke(draw, ((nx - 2, y - 1), (nx - 1, y), (nx + 1, y), (nx + 2, y - 1)),
                   blend(coat["dark"], INK, 1), dx, dy)
            if breed == "corgi" and not blinking:
                stroke(draw, ((nx, y + 1), (nx + 1, y + 1)), "#d38083", dx, dy)
        else:
            stroke(draw, ((nx + 1, y), (nx + 4, y)), blend(coat["dark"], INK, 1), dx, dy)


def droplet(draw, x, y, dark=False):
    paint(draw, ((x, y), (x + 1, y + 2), (x, y + 3), (x - 1, y + 2)),
          "#5682a1" if dark else "#82bed5")
    dabs(draw, ((x, y + 1),), "#bde3eb")


def grooming_details(draw, view, kind, facing, coat, look, motion, frame, dx, dy):
    if look == "wet":
        drops = ((23, 25), (32, 28), (13, 25)) if facing == "west" else ((18, 24), (28, 25), (25, 31))
        if kind == "greyhound" and facing == "west":
            drops = ((22, 20), (30, 24), (17, 23))
        for index, (x, y) in enumerate(drops):
            droplet(draw, x + dx, y + dy + ((frame + index) % 2), index == 1)
        stroke(draw, ((20, 28), (22, 28)), "#6288ab", dx, dy)
    elif look == "trimming":
        right = max(x for x, y in view.body)
        if right + 3 > 45:
            right -= 2
        fleck = frame % 2
        stroke(draw, ((right + 2, 35 - fleck), (right + 3, 34 - fleck)), coat["dark"], dx, 0)
        dabs(draw, ((right + 3, 36), (right + 1, 38 - fleck)), coat["light"], dx, 0)


def draw_dog(breed, target, raw_coat, direction, look, motion, frame):
    facing = "west" if direction == "east" else direction
    view = getattr(breed, facing)
    is_side = facing == "west"
    image = Image.new("RGBA", target.size)
    draw = ImageDraw.Draw(image)
    coat = dict(raw_coat)
    if look == "wet":
        for key in ("dark", "mid", "light", "accent", "marking"):
            coat[key] = blend(coat[key], "#405575", 2)
    elif look == "trimmed":
        coat["light"] = blend(coat["light"], CREAM, 1)

    motion_y = (0, -1, 0, -1)[frame] if motion == "walk" else 0
    dx = (0, -1, 1, 0)[frame] if motion == "reaction" else 0
    dy = (0, -2, -1, 0)[frame] if motion == "reaction" else motion_y
    head_y = dy + int(motion == "idle" and frame == 2)
    wag = (0, -1, 0, 1)[frame]
    flick = int(motion == "reaction" and frame == 1) - int(motion == "reaction" and frame == 2)
    if facing != "north":
        tail(image, view, coat, breed.kind, dx, dy, wag)
    stride = ((-2, 0), (0, 2), (2, 1), (0, 0))
    for index, (x, y) in enumerate(view.paws):
        phase = (frame + (2 if index in (0, 3) else 0)) % 4
        step, lift = stride[phase] if motion == "walk" else (0, 0)
        if not is_side:
            step //= 2
            lift += int(phase in (1, 2)) if motion == "walk" else 0
        leg(draw, x, y, view.leg_height, view.leg_width, coat, index < 2, step, lift, dx, breed.kind)

    tufts(draw, view.body, coat, look, dx, dy, is_side, facing)
    body = fitted(view.body, 1) if look in ("wet", "trimmed") else view.body
    decorated(image, body, coat["mid"], dx, dy,
              lambda details: body_color(details, breed.kind, facing, coat, dx, dy, look))
    groomed_ruff(draw, breed.kind, facing, coat, look, dx, dy)
    ears(draw, view, coat, breed.kind, dx, head_y, flick, facing, look == "wet")
    head = fitted(view.head, 1) if look == "wet" else view.head
    if look == "overgrown":
        edge = max(head, key=lambda point: point[0])
        fringe = ((edge[0] - 2, edge[1] - 3), (edge[0] + 1, edge[1] - 2),
                  (edge[0] + 3, edge[1] + 1), (edge[0] + 1, edge[1] + 1),
                  (edge[0] + 2, edge[1] + 3), (edge[0] - 1, edge[1] + 2))
        paint(draw, fringe, coat["mid"], dx, head_y, INK)
    decorated(image, head, coat["mid"], dx, head_y,
              lambda details: head_color(details, breed.kind, facing, coat, dx, head_y))
    face(draw, breed.kind, facing, coat, dx, head_y, motion == "idle" and frame == 3,
         motion == "reaction" and frame in (1, 2))
    if facing == "north":
        tail(image, view, coat, breed.kind, dx, dy, wag)

    grooming_details(draw, view, breed.kind, facing, coat, look, motion, frame, dx, dy)
    if motion == "reaction" and frame in (1, 2):
        star_x = 6 if not is_side else 30
        star_y = 15 if frame == 1 else 13
        stroke(draw, ((star_x - 1, star_y), (star_x + 1, star_y)), "#eab669")
        stroke(draw, ((star_x, star_y - 1), (star_x, star_y + 1)), "#eab669")
        dabs(draw, ((star_x, star_y), (star_x + 3, star_y + 3)), "#fff2c4")

    if direction == "east":
        image = ImageOps.mirror(image)
    target.alpha_composite(image)


def dog(id, name, description, breed, palettes):
    return dict(id=id, name=name, description=description, palettes=palettes, draw=partial(draw_dog, breed))


DOGS = [
    dog("siberian-husky", "Sibiřský husky", "Špičaté uši, výrazná maska a huňatý zahnutý ocas.", HUSKY, [
        palette("Stříbrný", "#555673", "#8789a5", "#afb8c7", "#676880", marking="#f0eee4", iris="#85d2e1"),
        palette("Měděný", "#85515a", "#ba735d", "#e5a674", "#a36155", marking="#fae5cc", iris="#84c8d1"),
        palette("Uhlový", "#3f394e", "#655d76", "#9890a8", "#4c485b", marking="#ebe0d9", iris="#d49a67"),
    ]),
    dog("dalmatian", "Dalmatin", "Dlouhé nohy, svěšené uši a nepravidelné skvrny.", DALMATIAN, [
        palette("Černé skvrny", "#b5a7ac", "#e2d6d2", "#f9ebdf", "#504456", marking="#fceddb", iris="#a8a5ae"),
        palette("Játrové skvrny", "#c2a696", "#ecd8bf", "#fff0d6", "#8d5146", marking="#fff1d6", iris="#ca9c79"),
        palette("Břidlicové skvrny", "#a9aabb", "#dcdee5", "#f5f4eb", "#5b607d", marking="#f1eedd", iris="#9cb3ca"),
    ]),
    dog("greyhound", "Anglický chrt", "Úzká hlava, vysoký hrudník, vtažené břicho a tenký ocas.", GREYHOUND, [
        palette("Břidlicový", "#48526c", "#717e9b", "#9daec5", "#565e78", marking="#cbd3dc", iris="#c3b4a2"),
        palette("Plavý", "#9c6258", "#bf8865", "#e2ac7e", "#956256", marking="#f0c798", iris="#e2b987"),
        palette("Tmavě hnědý", "#523e4a", "#735567", "#a47883", "#6b4c5d", marking="#c4999a", iris="#cfab7e"),
    ]),
    dog("jack-russell", "Jack Russell teriér", "Překlopené uši, strakatá hlava a vysoko nesený ocas.", JACK_RUSSELL, [
        palette("Kaštanový", "#bb927f", "#e9d8bd", "#fff0d8", "#ad674b", marking="#fff2d7", iris="#c69678"),
        palette("Černobílý", "#a79aab", "#e2dadc", "#f9f0e4", "#514761", marking="#fcf0de", iris="#9fa1b5"),
        palette("Citronový", "#c7a88f", "#f0dfbc", "#fff2d2", "#cc9856", marking="#fff4d6", iris="#d8aa6d"),
    ]),
    dog("pembroke-corgi", "Velškorgi pembroke", "Velké zaoblené uši, krátké tlapky a dlouhý trup.", CORGI, [
        palette("Zrzavý", "#a56053", "#d48c60", "#efb97b", "#bd7554", marking="#fff1d2", iris="#d2a679"),
        palette("Sobolí", "#765362", "#b37d66", "#d9a17a", "#8a5d5e", marking="#f7e4c9", iris="#d2a98b"),
        palette("Tříbarevný", "#4c4255", "#715a71", "#ac7b6c", "#a86956", marking="#f3e5d2", iris="#c69b83"),
    ]),
]
