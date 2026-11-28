"""Draw the native-pixel salon plate and individually placeable furniture."""

import json
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "salon" / "room"
SIZE = (384, 256)
INK = "#654653"
WOOD_DARK = "#936057"
WOOD_SHADE = "#ad7461"
WOOD = "#c99171"
WOOD_LIGHT = "#edba8e"
WOOD_EDGE = "#f7d3a5"
TEAL_DEEP = "#557978"
TEAL = "#75988b"
TEAL_LIGHT = "#a7ba9d"
CREAM = "#f0dbb4"
NEAR_WHITE = "#fff0cd"


def sprite(width, height):
    image = Image.new("RGBA", (width, height))
    return image, ImageDraw.Draw(image)


def poly(draw, points, fill, edge=INK):
    draw.polygon(points, fill=fill, outline=edge)


def line(draw, points, fill):
    draw.line(points, fill)


def paste(image, insert, at):
    image.paste(insert, at, insert)


def floor(draw):
    rng = Random(1382)
    tones = ("#e6bb93", "#e9bf97", "#e9c29b", "#ecc49c", "#e7bc94")
    seams = ("#ce9e7b", "#d4a681")
    grain = ("#e2b48a", "#e0b188", "#f0cca2", "#edc69d")
    draw.rectangle((16, 28, 367, 243), fill="#e6bb93")
    for row, y in enumerate(range(32, 245, 12)):
        x = 14 - (row * 33) % 50
        while x < 367:
            width = rng.randint(40, 62)
            end = min(367, x + width - 1)
            top = max(16, x)
            if end > top:
                draw.rectangle((top, y, end, min(y + 11, 243)), fill=rng.choice(tones))
                line(draw, [(top, y + 11), (end, y + 11)], seams[0])
                line(draw, [(end, y), (end, y + 10)], seams[1])
                line(draw, [(top + 1, y + 1), (end - 1, y + 1)], "#f1c9a1")
                for _ in range(rng.randrange(2, 5)):
                    if end - top > 12:
                        start = rng.randint(top + 2, end - 9)
                        offset = rng.randint(3, 9)
                        cut = min(start + rng.randint(2, 15), end - 2)
                        line(draw, [(start, y + offset), (cut, y + offset)], rng.choice(grain))
                if width % 5 == 0 and end - top > 17:
                    knot = rng.randint(top + 5, end - 10)
                    line(draw, [(knot-3,y+7), (knot-1,y+6), (knot+2,y+6), (knot+4,y+7)], "#d9ad86")
                    line(draw, [(knot-1,y+8), (knot+2,y+8)], "#d9ad86")
            x += width


def window():
    image, draw = sprite(43, 29)
    poly(draw, [(2,4),(5,2),(36,2),(39,5),(39,21),(41,21),(41,26),
                (1,26),(1,21),(2,21)], WOOD_SHADE)
    draw.rectangle((5, 5, 35, 21), fill=WOOD_LIGHT)
    draw.rectangle((7, 6, 33, 20), fill="#88b2ad", outline=WOOD_DARK)
    draw.rectangle((8, 7, 32, 10), fill="#bde0d3")
    draw.rectangle((8, 11, 32, 17), fill="#a5cbc2")
    poly(draw, [(8,15),(13,13),(17,15),(21,14),(26,16),(29,13),(32,14),(32,19),(8,19)], "#87b6a4", None)
    line(draw, [(10, 13), (14, 9), (16, 9)], "#d5ede1")
    line(draw, [(24, 12), (27, 9), (29, 9)], "#d5ede1")
    draw.rectangle((19, 5, 21, 21), fill=WOOD_SHADE)
    line(draw, [(19, 6), (19, 20)], WOOD_EDGE)
    draw.rectangle((6, 15, 34, 16), fill=WOOD_SHADE)
    line(draw, [(7, 15), (34, 15)], WOOD_EDGE)
    draw.rectangle((2, 22, 40, 25), fill=WOOD, outline=WOOD_DARK)
    line(draw, [(3, 22), (39, 22)], WOOD_EDGE)
    return image


def paw_mark(draw, center, ink):
    x, y = center
    poly(draw, [(x-4,y+3),(x-4,y+1),(x-2,y),(x-1,y-1),(x+1,y-1),
                (x+2,y),(x+4,y+1),(x+4,y+3),(x+2,y+4),(x,y+3),
                (x-2,y+4)], ink, None)
    for left, top in ((-6,-3),(-3,-6),(1,-6),(4,-3)):
        draw.rectangle((x+left,y+top,x+left+1,y+top+2), fill=ink)
        draw.point((x+left+2,y+top+1), fill=ink)


def plaque():
    image, draw = sprite(38, 26)
    line(draw, [(13,7), (18,2), (23,2), (28,7)], WOOD_DARK)
    poly(draw, [(3,8),(6,5),(31,5),(34,8),(34,20),(31,23),(6,23),(3,20)], WOOD_SHADE)
    poly(draw, [(5,9),(7,7),(30,7),(32,9),(32,18),(30,21),(7,21),(5,18)], WOOD_EDGE, WOOD_DARK)
    line(draw, [(8,8),(28,8)], NEAR_WHITE)
    paw_mark(draw, (18, 15), "#9b625a")
    draw.point((8,14), fill=INK)
    draw.point((29,14), fill=INK)
    return image


def towel_pegs():
    image, draw = sprite(36, 23)
    poly(draw, [(2,4),(33,4),(34,6),(34,10),(1,10),(1,6)], WOOD)
    line(draw, [(2,5),(33,5)], WOOD_EDGE)
    for x in (7, 17, 27):
        draw.rectangle((x,7,x+1,11), fill=WOOD_DARK)
        draw.point((x,7), fill=WOOD_EDGE)
    poly(draw, [(14,9),(20,9),(21,12),(21,19),(20,21),(16,21),(15,19),
                (13,18),(13,12)], TEAL_LIGHT)
    poly(draw, [(17,10),(19,10),(20,12),(20,19),(17,20),(17,16),(16,15)], TEAL, None)
    line(draw, [(15,10),(15,14),(16,15)], "#c1c9a1")
    line(draw, [(17,19),(20,19)], "#bdd2b7")
    poly(draw, [(4,9),(10,9),(12,11),(11,15),(10,17),(4,17),(2,15),(3,12)], "#d89a86")
    poly(draw, [(4,11),(6,10),(7,11),(6,14),(5,16),(3,15)], "#f3baa0", None)
    line(draw, [(8,11),(8,13),(10,14),(10,15)], "#b77e76")
    line(draw, [(4,15),(5,16),(9,16)], "#f8c2a4")
    return image


def picture():
    image, draw = sprite(19, 23)
    draw.rectangle((2, 2, 16, 19), fill=WOOD_SHADE, outline=INK)
    draw.rectangle((4, 4, 14, 17), fill=CREAM, outline=WOOD_DARK)
    line(draw, [(9,15),(9,9),(11,6)], TEAL_DEEP)
    poly(draw, [(9,12),(6,12),(5,8),(7,9)], TEAL, None)
    poly(draw, [(9,13),(10,9),(13,8),(12,11)], TEAL, None)
    draw.point((11,6), fill="#c78f72")
    draw.point((8,7), fill="#c78f72")
    return image


def textile_rug(width, height, tone, binding, stripe, *, entry=False):
    image, draw = sprite(width, height)
    x, y = width - 1, height - 1
    poly(draw, [(3,0),(x-3,0),(x,3),(x,y-3),(x-3,y),
                (3,y),(0,y-3),(0,3)], tone, binding)
    draw.rectangle((3, 3, x-3, y-3), outline=stripe)
    draw.rectangle((5, 5, x-5, y-5), outline=stripe)
    for start in range(8, x-6, 4):
        line(draw, [(start, 1), (start+1, 1)], stripe)
        line(draw, [(start, y-1), (start+1, y-1)], stripe)
    for row in range(8, y-6, 4):
        for start in range(8 + row % 3, x-6, 10):
            line(draw, [(start, row), (start+2, row)], stripe)
    if entry:
        paw_mark(draw, (width // 2, height // 2 + 1), binding)
    else:
        for u, v, du, dv in ((7,7,1,1),(x-7,7,-1,1),(7,y-7,1,-1),(x-7,y-7,-1,-1)):
            line(draw, [(u,v+5*dv), (u+2*du,v+3*dv), (u+2*du,v+du),
                        (u+3*du,v), (u+5*du,v), (u+5*du,v+2*dv),
                        (u+4*du,v+3*dv), (u+du,v+3*dv), (u,v+2*dv),
                        (u,v+dv)], binding)
            draw.point((u+3*du,v+2*dv), fill="#edc2ac")
    return image


def plant():
    image, draw = sprite(26, 34)
    poly(draw, [(5,24),(20,24),(21,26),(18,32),(7,32),(5,29)], "#c47d6b")
    poly(draw, [(8,28),(16,28),(15,31),(8,31)], "#de9b79", None)
    poly(draw, [(4,22),(7,21),(19,21),(22,23),(21,26),(5,26),(4,25)], "#e8a289")
    line(draw, [(6,23),(17,23),(19,24)], "#f8c69f")
    line(draw, [(11,23),(12,13),(13,9)], TEAL_DEEP)
    line(draw, [(14,24),(15,14),(19,8)], TEAL_DEEP)
    poly(draw, [(12,16),(8,15),(4,11),(3,7),(5,6),(9,8),(11,10)], "#799e86")
    line(draw, [(5,8),(8,11),(10,12)], TEAL_LIGHT)
    poly(draw, [(13,13),(10,8),(10,4),(12,1),(15,3),(17,7),(15,12)], "#8aac8b")
    line(draw, [(12,4),(12,8),(13,10)], "#bfd0a2")
    poly(draw, [(16,14),(17,10),(20,6),(24,6),(24,10),(22,13),(19,15)], "#6a9581")
    line(draw, [(19,11),(22,8),(23,8)], "#abbe95")
    poly(draw, [(11,21),(7,21),(3,19),(1,15),(3,14),(7,15),(10,17)], "#a0ad8b")
    line(draw, [(3,16),(6,17),(8,18)], "#c2c5a2")
    poly(draw, [(15,22),(16,18),(19,16),(24,15),(25,17),(23,21),(20,22)], "#7f9a7e")
    line(draw, [(17,20),(20,18),(23,17)], "#b6c69b")
    return image


def bench():
    image, draw = sprite(55, 35)
    poly(draw, [(3,18),(8,19),(7,32),(3,32)], WOOD_SHADE)
    poly(draw, [(47,18),(52,18),(52,32),(48,32)], WOOD_SHADE)
    poly(draw, [(5,5),(9,2),(46,2),(50,5),(52,17),(3,17)], WOOD)
    line(draw, [(7,5),(10,3),(45,3),(48,5)], WOOD_EDGE)
    poly(draw, [(8,7),(11,5),(43,5),(47,7),(47,17),(7,17)], TEAL)
    line(draw, [(9,8),(11,6),(43,6),(45,7)], TEAL_LIGHT)
    line(draw, [(8,15),(45,15)], TEAL_DEEP)
    for x in (18, 26, 34):
        draw.point((x, 10), fill=TEAL_DEEP)
        draw.point((x+1, 11), fill=TEAL_LIGHT)
    poly(draw, [(7,15),(47,15),(52,21),(50,27),(4,27),(2,22)], WOOD)
    poly(draw, [(7,16),(46,16),(49,20),(47,23),(8,23),(5,20)], TEAL_LIGHT, TEAL_DEEP)
    line(draw, [(7,20),(9,18),(46,18),(48,20)], "#c1c7a0")
    line(draw, [(8,24),(48,24)], WOOD_EDGE)
    poly(draw, [(6,18),(9,20),(9,25),(7,26),(5,24),(5,19)], WOOD_LIGHT)
    poly(draw, [(45,19),(48,17),(51,19),(51,24),(48,25),(46,23)], WOOD_LIGHT)
    line(draw, [(5,27),(5,30)], WOOD_EDGE)
    line(draw, [(49,27),(49,30)], WOOD_EDGE)
    return image


def register():
    image, draw = sprite(23, 18)
    poly(draw, [(2,8),(17,7),(21,10),(21,14),(18,16),(2,16),(1,13)], "#92736b")
    poly(draw, [(2,8),(16,8),(20,11),(18,13),(2,13),(1,11)], "#c5ab94")
    line(draw, [(3,14),(18,14)], "#ad8f78")
    draw.rectangle((3,4,14,10), fill="#b99c86", outline=INK)
    poly(draw, [(3,3),(5,2),(13,2),(15,3),(15,7),(3,7)], TEAL_DEEP)
    draw.rectangle((5,4,13,5), fill="#9cc0a2")
    draw.point((12, 4), fill="#c4d6aa")
    line(draw, [(5,10),(14,10),(16,11)], "#826b65")
    draw.point([(6,11),(9,11),(12,11)], fill=CREAM)
    return image


def counter(register_sprite):
    image, draw = sprite(68, 48)
    poly(draw, [(5,19),(60,19),(62,23),(62,42),(59,45),(7,45),(4,42),(4,22)], TEAL_DEEP)
    poly(draw, [(8,22),(60,22),(60,41),(57,43),(10,43),(7,41)], TEAL)
    for left, right in ((11, 23), (26, 39), (42, 55)):
        draw.rectangle((left,26,right,39), fill="#68897f", outline=TEAL_DEEP)
        line(draw, [(left+1,38),(left+1,27),(right-1,27)], TEAL_LIGHT)
        line(draw, [(left+2,38),(right-1,38),(right-1,28)], "#728c78")
    line(draw, [(10,41),(57,41)], "#8aab93")
    poly(draw, [(8,9),(56,9),(62,12),(66,17),(65,22),(61,25),(7,25),(2,22),(1,17),(4,12)], WOOD_DARK)
    poly(draw, [(8,10),(57,10),(62,13),(65,16),(64,19),(60,21),(7,21),(3,19),(2,16),(5,12)], WOOD_LIGHT, INK)
    line(draw, [(5,15),(9,12),(57,12),(61,14)], WOOD_EDGE)
    line(draw, [(4,22),(8,23),(59,23),(64,21)], WOOD)
    line(draw, [(13,18),(23,18),(25,17),(33,17)], WOOD)
    poly(draw, [(11,14),(22,14),(25,17),(13,18)], CREAM, WOOD_SHADE)
    line(draw, [(14,15),(20,15),(22,16)], "#bb9a7e")
    paste(image, register_sprite, (39, 3))
    return image


def linen_shelf():
    image, draw = sprite(34, 42)
    poly(draw, [(3,3),(30,3),(32,6),(32,37),(29,39),(27,39),(27,37),(8,37),
                (8,39),(5,39),(2,36),(2,6)], WOOD)
    draw.rectangle((6,6,28,34), fill="#956661", outline=INK)
    for x, tint in ((9, TEAL_LIGHT), (16, CREAM), (22, "#d7a392")):
        draw.rectangle((x,8,x+4,13), fill=tint, outline=WOOD_DARK)
        draw.rectangle((x+1,7,x+3,8), fill=WOOD_EDGE)
        draw.point((x+1,9), fill=NEAR_WHITE)
    for y, tint, edge in ((15, "#efd1af", WOOD), (20, "#9eb7a0", TEAL_DEEP)):
        poly(draw, [(7,y),(25,y),(28,y+2),(27,y+4),(8,y+4),(6,y+2)], tint, edge)
        line(draw, [(9,y+2),(24,y+2),(25,y+3)], edge)
    line(draw, [(5,24),(29,24)], WOOD_EDGE)
    draw.rectangle((7,26,27,34), fill=WOOD_LIGHT, outline=WOOD_DARK)
    line(draw, [(8,27),(26,27)], WOOD_EDGE)
    line(draw, [(8,31),(26,31)], WOOD_DARK)
    line(draw, [(15,29),(19,29)], INK)
    line(draw, [(15,33),(19,33)], INK)
    line(draw, [(4,5),(4,35),(7,36),(29,36)], WOOD_EDGE)
    line(draw, [(5,4),(29,4)], WOOD_EDGE)
    return image


def hamper():
    image, draw = sprite(24, 27)
    poly(draw, [(2,9),(21,9),(21,17),(20,21),(17,24),(6,24),(3,21)], WOOD)
    poly(draw, [(4,12),(7,13),(8,22),(16,23),(6,23),(4,21)], WOOD_LIGHT, None)
    for y in (15, 18, 21):
        line(draw, [(4,y-1),(6,y),(17,y),(19,y-1)], WOOD_DARK)
        for x in range(6 + (y % 2) * 2, 19, 4):
            line(draw, [(x,y-1),(x+1,y),(x+2,y)], WOOD_EDGE)
    poly(draw, [(1,8),(3,6),(7,5),(16,5),(20,6),(22,8),(22,11),(19,13),
                (15,14),(7,14),(3,13),(1,11)], WOOD_LIGHT)
    poly(draw, [(3,8),(7,6),(16,6),(19,7),(20,9),(18,11),(14,12),
                (7,12),(4,11)], "#876357", WOOD_DARK)
    line(draw, [(3,11),(7,13),(15,13),(20,11)], WOOD_EDGE)
    poly(draw, [(8,6),(11,4),(14,5),(16,3),(20,4),(21,7),(18,8),(17,10),
                (18,13),(17,15),(15,15),(14,12),(12,13),(10,11),(9,8),(7,8)],
         CREAM, WOOD_DARK)
    line(draw, [(10,6),(12,5),(14,6),(16,5),(19,5)], NEAR_WHITE)
    line(draw, [(13,7),(14,9),(14,11)], "#c29d82")
    line(draw, [(16,10),(16,13),(17,14)], "#c29d82")
    return image


def walls(draw):
    draw.rectangle((0, 0, 383, 31), fill="#e9bda3")
    draw.rectangle((0, 1, 383, 5), fill="#c8917b")
    line(draw, [(0, 6), (383, 6)], "#f4d1ab")
    draw.rectangle((15, 8, 368, 23), fill="#f4d6b7")
    draw.rectangle((15, 24, 368, 27), fill="#ebc4aa")
    for x in (20, 93, 174, 250, 363):
        line(draw, [(x, 7), (x, 22)], "#e9c4aa")
        line(draw, [(x + 1, 8), (x + 1, 22)], "#f9ddbb")
    draw.rectangle((14, 28, 369, 33), fill="#cb917a")
    line(draw, [(14, 29), (369, 29)], WOOD_EDGE)
    line(draw, [(14, 31), (369, 31)], "#dea383")
    line(draw, [(14, 33), (369, 33)], WOOD_DARK)
    draw.rectangle((18, 34, 365, 36), fill="#c99d82")
    draw.rectangle((19, 37, 364, 38), fill="#d8aa84")
    for left, right, x_sun, x_edge in ((0, 16, 4, 16), (367, 383, 371, 367)):
        draw.rectangle((left, 0, right, 255), fill="#d2a088")
        draw.rectangle((left + 3, 6, right - 3, 250), fill="#e5b89b")
        draw.rectangle((left + 4, 10, right - 4, 240), fill="#e9c2a5")
        line(draw, [(x_sun, 7), (x_sun, 244)], "#f3d1aa")
        line(draw, [(x_edge, 9), (x_edge, 247)], WOOD_DARK)
        for y in (45, 104, 159, 213):
            line(draw, [(left + 5, y), (right - 4, y)], "#d9ac91")
            line(draw, [(left + 5, y + 1), (right - 4, y + 1)], "#efc7a6")
    line(draw, [(17, 34), (17, 239)], "#b98876")
    line(draw, [(18, 36), (18, 239)], "#ce9f7d")
    line(draw, [(366, 34), (366, 239)], "#b98876")
    line(draw, [(365, 36), (365, 239)], "#ce9f7d")
    for x in (14, 369):
        draw.rectangle((x-2, 1, x+2, 30), fill="#cb917d", outline=WOOD_DARK)
        line(draw, [(x-1, 4), (x-1, 28)], "#edba93")
        draw.rectangle((x-3, 28, x+3, 33), fill=WOOD, outline=WOOD_DARK)
        line(draw, [(x-2, 29), (x+2, 29)], WOOD_EDGE)


def foreground(draw):
    draw.rectangle((175, 241, 208, 255), fill="#b89781")
    poly(draw, [(173,240),(178,238),(205,238),(209,240),(209,244),
                (205,247),(177,247),(173,245)], "#a5705b", WOOD_DARK)
    line(draw, [(176,241),(178,240),(205,240),(207,241)], WOOD_EDGE)
    line(draw, [(176,243),(207,243)], "#d8a680")
    line(draw, [(180,245),(204,245)], "#bb8567")
    draw.point([(176,245),(206,245)], fill=INK)
    line(draw, [(175, 248), (208, 248)], "#a18272")
    line(draw, [(175, 252), (208, 252)], "#c4a18a")
    for left, right in ((0, 174), (209, 383)):
        draw.rectangle((left, 239, right, 255), fill="#d4a28a")
        draw.rectangle((left, 243, right, 249), fill="#ebc4a3")
        line(draw, [(left, 237), (right, 237)], "#dab189")
        line(draw, [(left, 238), (right, 238)], "#c69a82")
        line(draw, [(left, 239), (right, 239)], WOOD_DARK)
        line(draw, [(left, 241), (right, 241)], WOOD_EDGE)
        line(draw, [(left, 250), (right, 250)], "#bd8a76")
        line(draw, [(left, 253), (right, 253)], "#e1b291")
        for x in range(left + 12, right - 5, 25):
            line(draw, [(x, 245), (x + 8, 245)], "#e2b694")
    for left in (169, 209):
        poly(draw, [(left+1,235),(left+5,235),(left+6,239),(left+6,252),
                    (left+7,253),(left+7,255),(left,255),(left,239)], WOOD, WOOD_DARK)
        line(draw, [(left+1,240),(left+1,251)], WOOD_EDGE)


def room_plate(window_sprite, plaque_sprite, hooks_sprite, framed_plant, rug, entrance_mat, furniture):
    image = Image.new("RGBA", SIZE, "#dfaf94")
    draw = ImageDraw.Draw(image)
    floor(draw)
    walls(draw)
    for x in (39, 302):
        paste(image, window_sprite, (x, 2))
    for x in (120, 228):
        paste(image, hooks_sprite, (x, 9))
    for x in (94, 271):
        paste(image, framed_plant, (x, 4))
    paste(image, plaque_sprite, (173, 4))
    paste(image, rug, (29, 191))
    foreground(draw)
    paste(image, entrance_mat, (177, 209))
    for item, _ in furniture:
        fx, fy, fw, fh = item["footprint"]
        x, y = item["x"] + fx, item["y"] + fy
        poly(draw, [(x+2,y+fh-2),(x+fw-2,y+fh-2),(x+fw+1,y+fh),
                    (x+fw-2,y+fh+2),(x+1,y+fh+2),(x-2,y+fh+1)],
             "#cf9e7d", None)
    return image


def asset(asset_id, name, image):
    filename = f"{asset_id}.png"
    image.save(DEST / filename, optimize=True)
    return {"id": asset_id, "name": name, "path": f"assets/salon/room/{filename}"}


def place(asset_id, name, image, at, anchor, footprint):
    return {
        **asset(asset_id, name, image),
        "x": at[0], "y": at[1],
        "anchor": anchor,
        "footprint": footprint,
    }, image


def build():
    DEST.mkdir(parents=True, exist_ok=True)
    register_sprite = register()
    furniture = [
        place("plant", "Pokojová rostlina", plant(), (29, 142), (13, 32), (-7, -6, 14, 6)),
        place("linen-shelf", "Police s ručníky", linen_shelf(), (346, 146), (17, 39), (-14, -10, 28, 10)),
        place("waiting-bench", "Čekací lavička", bench(), (53, 177), (27, 32), (-24, -12, 48, 12)),
        place("hamper", "Koš na prádlo", hamper(), (355, 177), (12, 24), (-8, -7, 16, 7)),
        place("counter", "Recepční pult", counter(register_sprite), (323, 215), (34, 45), (-29, -21, 58, 21)),
    ]
    window_sprite = window()
    plaque_sprite = plaque()
    hooks_sprite = towel_pegs()
    framed_plant = picture()
    rug = textile_rug(135, 38, "#dfad9d", "#aa746e", "#ce9585")
    entrance_mat = textile_rug(31, 29, "#9eb8a0", "#6e8d7a", "#adc0a2", entry=True)
    props = [
        asset("register", "Pokladna", register_sprite),
        asset("window", "Dřevěné okno", window_sprite),
        asset("paw-plaque", "Cedule s tlapkou", plaque_sprite),
        asset("towel-pegs", "Věšák na ručníky", hooks_sprite),
        asset("botanical-print", "Botanický obrázek", framed_plant),
        asset("waiting-rug", "Koberec v čekárně", rug),
        asset("entrance-mat", "Vstupní rohož", entrance_mat),
    ]
    plate = room_plate(window_sprite, plaque_sprite, hooks_sprite, framed_plant, rug, entrance_mat, furniture)
    background = asset("salon-floor", "Místnost salonu", plate)
    manifest = {
        "width": SIZE[0],
        "height": SIZE[1],
        "background": background["path"],
        "furniture": [item for item, _ in furniture],
        "props": props,
        "bounds": [18, 44, 366, 239],
        "entry": [192, 229],
        "pickup": [186, 204],
        "checkout": [278, 218],
        "queue": [[54, 212], [101, 212], [147, 212]],
    }
    (DEST.parent / "room-data.js").write_text(
        "window.PSOHRA_ROOM = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    return plate, furniture


if __name__ == "__main__":
    build()
