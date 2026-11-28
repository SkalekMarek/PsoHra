"""Paint the nail and fur workstations at their native 144×96 care-scene scale."""
import argparse
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SIZE = (144, 96)
PET_CELL = (48, 26)
INK = "#513648"
WOOD_DARK = "#875857"
WOOD = "#bd8974"
WOOD_LIGHT = "#e0ad8e"
BRASS_DARK = "#a26f51"
BRASS = "#c49462"
GOLD = "#e6b985"
CREAM_DARK = "#bd918a"
CREAM = "#e9c9ab"
IVORY = "#fae2bd"
STEEL_DARK = "#7d7581"
STEEL = "#adb2ac"
GLINT = "#fff1d1"
LEAF_DARK = "#537a73"
LEAF = "#82a28d"
MINT = "#b5ccb0"
BERRY_DEEP = "#854f63"
BERRY = "#ae6978"
BERRY_LIGHT = "#cf8790"
ROSE = "#e8a196"
CORAL_DEEP = "#9f655b"
CORAL = "#c98974"
CORAL_LIGHT = "#dc9983"


@cache
def points(coords):
    values = iter(map(int, coords.split()))
    return tuple(zip(values, values))


class Paint:
    def __init__(self):
        self.image = Image.new("RGBA", SIZE, "#e9c09a")
        self.draw = ImageDraw.Draw(self.image)

    def shape(self, coords, color, outline=INK):
        self.draw.polygon(points(coords), fill=color, outline=outline)

    def fill(self, coords, color):
        self.shape(coords, color, None)

    def line(self, coords, color, width=1):
        self.draw.line(points(coords), fill=color, width=width)

    def dots(self, coords, color):
        self.draw.point(points(coords), fill=color)

    def box(self, x, y, w, h, color):
        self.draw.rectangle((x, y, x + w - 1, y + h - 1), fill=color)


def backdrop(p, tint, board_shift):
    p.box(0, 0, 144, 26, "#eec7aa")
    p.box(0, 0, 144, 3, "#d0a18c")
    p.box(0, 3, 144, 2, "#f1cfab")
    p.box(0, 22, 144, 4, "#ddb197")
    for x in (4, 38, 103, 139):
        p.box(x, 5, 1, 18, "#d8ad95")
        p.box(x + 1, 6, 1, 16, "#f6d7b5")
    p.box(0, 25, 144, 7, "#bb907c")
    p.box(0, 25, 144, 2, "#edc39c")
    p.box(0, 28, 144, 1, "#d8aa88")
    p.box(0, 31, 144, 2, "#cba089")
    rows = [(33, 9, (18, 51, 90, 128)), (42, 11, (9, 36, 75, 110)),
            (53, 12, (22, 59, 98, 137)), (65, 13, (12, 44, 80, 123)),
            (78, 10, (25, 62, 101, 135)), (88, 8, (13, 42, 81, 119))]
    for index, (y, height, joints) in enumerate(rows):
        joints = (0, *(x + board_shift for x in joints if 0 < x + board_shift < 143), 144)
        for plank, (left, right) in enumerate(zip(joints, joints[1:])):
            shade = tint[(plank + index * 2) % len(tint)]
            p.box(left, y, right - left, height, shade)
            p.box(left, y, right - left, 1, "#d1a685")
            p.box(left, y + 1, right - left, 1, "#f0c7a1")
            if left:
                p.box(left, y + 2, 1, height - 2, "#cb9d82")
            if right - left > 18:
                wake = left + 4 + (plank * 7 + index * 3) % (right - left - 12)
                p.box(wake, y + 4, 4 + (plank + index) % 4, 1, "#d4a78a")
                p.box(wake + 2, y + 5, 5, 1, "#efc5a0")
                p.box(right - 10, y + height - 2, 5, 1, "#d5ac8d")


def towel_rail(p, x, cotton, thread):
    p.shape(f"{x} 11 {x+27} 11 {x+29} 13 {x+29} 16 {x} 16", WOOD)
    p.line(f"{x+1} 12 {x+26} 12 {x+28} 14", WOOD_LIGHT)
    p.box(x + 3, 15, 2, 4, WOOD_DARK)
    p.box(x + 22, 15, 2, 4, WOOD_DARK)
    p.shape(f"{x+5} 17 {x+15} 17 {x+17} 20 {x+16} 22 {x+17} 27 {x+14} 28 "
            f"{x+12} 27 {x+8} 28 {x+5} 26 {x+6} 22", cotton, WOOD_DARK)
    p.line(f"{x+7} 19 {x+7} 23 {x+8} 26 {x+11} 26", thread)
    p.line(f"{x+14} 19 {x+14} 23 {x+15} 26", WOOD)
    p.dots(f"{x+3} 13 {x+23} 13", GOLD)


def paw_mark(p, x, y, color):
    p.fill(f"{x} {y+4} {x+2} {y+3} {x+4} {y+4} {x+5} {y+6} {x+4} {y+7} {x+2} {y+6} "
           f"{x+1} {y+7} {x-1} {y+6}", color)
    p.dots(f"{x-1} {y+3} {x} {y+1} {x+1} {y} {x+3} {y} {x+4} {y+1} {x+5} {y+3}", color)


def nail_placard(p):
    p.fill("13 6 17 3 21 6 19 6 17 4 15 6", WOOD_DARK)
    p.shape("9 7 22 7 26 10 26 20 23 23 10 23 7 20 7 10", WOOD)
    p.shape("10 9 22 9 24 11 24 19 22 21 11 21 9 19 9 11", IVORY, BRASS_DARK)
    p.line("11 10 22 10 23 11", GLINT)
    paw_mark(p, 14, 12, BERRY_DEEP)


def nail_drawers(p):
    p.fill("0 72 19 65 31 68 30 78 19 83 0 79", "#d19c83")
    p.shape("0 47 23 47 28 50 28 74 25 77 1 77 0 75", WOOD_DARK)
    p.shape("0 43 23 43 28 47 28 51 1 51 0 49", WOOD)
    p.line("1 44 22 44 26 47", WOOD_LIGHT)
    p.fill("3 53 23 53 25 54 25 60 3 60", "#d8a282")
    p.fill("3 63 24 63 25 64 25 71 3 71", "#d8a282")
    p.line("4 54 23 54", WOOD_LIGHT)
    p.line("4 64 23 64", WOOD_LIGHT)
    p.box(11, 56, 5, 2, BRASS_DARK)
    p.box(11, 66, 5, 2, BRASS_DARK)
    p.dots("11 56 11 66", GOLD)
    p.shape("5 33 11 33 13 35 13 44 11 46 5 46 3 44 3 36", IVORY, WOOD_DARK)
    p.box(5, 31, 6, 3, BERRY_DEEP)
    p.line("6 31 9 31", ROSE)
    p.box(4, 38, 8, 4, ROSE)
    p.line("5 37 5 41", GLINT)
    p.shape("15 39 20 37 25 39 26 42 23 45 15 45 14 43", CREAM, WOOD_DARK)
    p.line("16 40 20 38 23 39 24 41 21 43", IVORY)
    p.line("19 40 21 40 21 41", CREAM_DARK)


def table_legs(p, light, dark, highlight):
    p.fill("29 77 110 76 118 81 114 89 102 92 35 92 26 87", "#cea086")
    for x in (32, 101):
        p.shape(f"{x} 68 {x+10} 68 {x+10} 78 {x+8} 87 {x+6} 90 {x} 90 {x-2} 87 {x-1} 80",
                light)
        p.line(f"{x+1} 77 {x+1} 86 {x+2} 88", highlight)
        p.line(f"{x+8} 79 {x+7} 87 {x+6} 88", dark)
    p.shape("38 80 105 80 107 82 105 85 38 85 35 83", dark)
    p.line("38 81 104 81", light)


def clippers_tray(p):
    p.fill("110 75 139 77 141 82 131 86 108 84 105 81", "#d0a18b")
    p.shape("111 64 135 64 140 67 141 75 136 80 111 80 105 76 105 70", CREAM_DARK)
    p.shape("111 61 134 61 139 64 141 68 139 73 135 76 111 76 105 72 105 67", IVORY)
    p.fill("111 63 133 63 137 65 138 68 136 72 132 74 112 74 108 71 108 67", CREAM)
    p.fill("112 65 133 65 135 67 135 70 131 72 113 72 110 70 110 67", CREAM_DARK)
    p.line("109 65 112 62 131 62", GLINT)
    p.line("108 74 112 77 134 77 138 74", IVORY)
    p.line("112 69 114 68 119 68 122 66", INK, 3)
    p.line("114 73 117 72 120 69 123 69", INK, 3)
    p.line("112 69 115 68 119 68 121 66", BERRY_LIGHT)
    p.line("114 73 117 71 121 69 123 69", BERRY)
    p.shape("121 67 121 64 125 61 129 60 130 61 126 63 125 66 123 68", STEEL_DARK)
    p.shape("122 69 127 66 130 64 132 65 130 68 126 70 124 70", STEEL)
    p.line("122 65 125 62 128 61", GLINT)
    p.line("127 68 129 66 130 66", IVORY)
    p.dots("122 68 124 69", ROSE)
    p.shape("124 73 132 68 135 68 136 69 126 74 124 74", WOOD_DARK)
    p.line("126 73 133 69 135 69", WOOD_LIGHT)


def nails(p):
    backdrop(p, ("#e9bd99", "#eac09c", "#e6b995"), 0)
    nail_placard(p)
    towel_rail(p, 108, "#b98b9a", "#e4acaa")
    nail_drawers(p)
    table_legs(p, CREAM, CREAM_DARK, IVORY)
    p.shape("29 59 105 58 115 63 116 73 111 79 106 81 40 81 34 79 29 75 27 70", BERRY_DEEP)
    p.line("32 73 38 77 103 77 110 74", "#ae6e7d")
    p.shape("33 48 43 44 102 44 111 47 117 52 117 63 114 68 108 72 101 74 42 74 35 72 "
            "30 69 27 64 27 56", BERRY)
    p.fill("34 50 43 46 101 46 109 49 114 54 114 63 110 67 104 70 98 71 44 71 37 69 32 66 30 62 30 56",
           BERRY_LIGHT)
    p.fill("35 54 44 49 98 49 107 51 111 55 111 62 107 66 99 68 45 68 38 66 34 63 33 57", "#d69499")
    p.line("30 56 34 51 43 47 98 47 107 49 111 52", ROSE)
    p.line("31 65 36 69 43 71 101 71 108 69 113 65", ROSE)
    for x in range(40, 105, 6):
        p.line(f"{x} 52 {x+1} 55 {x-1} 59 {x-1} 62", "#c78692")
        p.dots(f"{x+1} 52 {x+2} 55 {x} 60", "#df9da0")
    p.fill("57 67 63 65 83 65 92 67 86 69 62 69", "#c48491")
    p.dots("36 58 38 67 43 70 49 71 94 71 100 70 106 67 111 61", "#efa99e")
    paw_mark(p, 38, 59, "#b87386")
    p.dots("39 76 42 77 101 77 105 76", GOLD)
    clippers_tray(p)


def mirror(p):
    p.shape("68 32 76 32 79 51 75 54 66 54 65 51", BRASS_DARK)
    p.line("69 42 68 50 70 52", GOLD)
    p.shape("53 8 60 4 85 4 94 7 100 14 101 24 98 33 93 39 85 42 57 42 51 39 46 33 "
            "43 25 44 16 47 12", BRASS_DARK)
    p.fill("54 9 61 5 84 5 93 8 98 14 99 23 96 32 91 38 84 40 58 40 52 37 48 31 "
           "45 24 46 17 49 13", BRASS)
    p.line("46 19 49 13 55 9 61 6 83 6 88 7", GOLD)
    p.shape("54 12 61 9 83 9 90 11 95 17 96 23 94 30 90 35 83 38 59 38 53 35 50 31 "
            "48 24 49 17", "#a3c2b4", WOOD_DARK)
    p.fill("51 20 56 14 62 11 81 11 72 21 55 35 52 30 50 24", "#c0d7c3")
    p.fill("84 11 90 13 94 18 94 22 87 26 79 37 65 37 68 34 77 25", "#b5cbb7")
    p.fill("54 30 62 22 73 11 78 11 73 17 63 27 58 34 55 34", "#dfdfbf")
    p.line("54 17 58 13 64 11 69 11", "#f0e5c5")
    p.line("93 21 93 25 90 30 87 33", "#c9d6bb")
    p.dots("55 9 62 6 84 6 95 10 99 21 96 31 57 39", GOLD)


def tools_rail(p):
    p.shape("2 12 35 12 37 14 37 17 2 17", BRASS_DARK, WOOD_DARK)
    p.line("3 13 35 13", WOOD_LIGHT)
    p.line("13 16 13 20 15 20", WOOD_DARK)
    p.shape("10 19 15 18 19 20 19 25 17 28 15 28 15 31 13 31 12 26 9 24 9 21", LEAF_DARK)
    p.fill("11 20 15 19 17 20 18 23 16 25 12 25 10 23", LEAF)
    p.dots("11 22 13 21 13 24 15 22 17 21 17 24", MINT)
    p.line("27 16 27 19 25 20", WOOD_DARK)
    p.shape("25 19 29 19 31 21 31 27 30 29 30 31 27 32 25 30 24 23", BERRY)
    p.line("26 21 29 21 30 23", ROSE)
    p.line("27 24 27 28", BERRY_DEEP)
    p.dots("28 29 28 31", BERRY_LIGHT)


def towel_cart(p):
    p.fill("2 70 22 70 29 73 25 81 6 82 1 79", "#c79b83")
    p.shape("3 51 25 50 27 53 27 70 25 75 4 75 2 71", WOOD_DARK)
    p.fill("5 54 24 54 24 70 6 70", WOOD)
    p.box(6, 58, 18, 1, WOOD_LIGHT)
    p.shape("5 49 25 49 27 51 27 54 5 55 2 53 2 50", CORAL)
    p.line("3 50 24 50", WOOD_LIGHT)
    p.shape("7 46 21 45 25 46 25 49 23 51 8 51 5 49", LEAF)
    p.line("7 47 22 46 24 47 23 49 19 49", MINT)
    p.shape("7 43 21 41 24 43 24 46 22 48 8 48 6 46", CREAM)
    p.fill("8 44 20 42 23 44 22 46 8 47", IVORY)
    p.line("17 46 22 45 22 44 19 44", CREAM_DARK)
    p.fill("7 61 23 61 23 66 8 67 6 65", "#b69b91")
    p.line("8 62 22 62 23 63 22 64", CREAM)
    p.dots("5 72 24 73", GOLD)


def shears_tray(p):
    p.fill("110 65 136 65 143 70 143 76 134 80 111 78 103 74", "#c39981")
    p.shape("108 58 136 57 142 62 142 70 137 75 112 76 106 73 102 69 102 64", BRASS_DARK)
    p.shape("109 55 135 54 140 57 142 61 142 65 139 69 135 71 112 72 106 70 102 66 102 61", BRASS)
    p.fill("110 57 133 56 138 58 140 61 138 66 134 68 113 69 108 67 105 64 105 61", GOLD)
    p.fill("111 60 133 58 137 59 138 62 136 65 132 67 113 67 107 65 108 62", "#895958")
    p.line("105 61 109 57 127 56", "#f6cca1")
    p.line("107 69 112 71 135 70 139 67", "#f1bf8e")
    p.shape("111 65 128 60 134 60 135 62 133 63 115 68 111 67", LEAF_DARK)
    p.line("113 66 126 62 132 61 134 61", LEAF)
    p.dots("116 67 119 66 122 65 125 64 128 63 131 62", MINT)
    p.shape("112 62 114 60 117 60 119 62 119 64 116 66 113 65 112 64", BERRY)
    p.shape("117 65 120 63 123 64 124 66 123 68 120 69 118 68", BERRY)
    p.fill("114 62 116 61 117 62 117 63 116 64 114 64", BRASS_DARK)
    p.fill("119 65 121 64 123 66 122 67 120 67", BRASS_DARK)
    p.shape("117 61 125 59 133 54 135 54 134 56 128 62 122 65 119 64", STEEL_DARK)
    p.line("118 62 124 61 132 55 134 55", GLINT)
    p.line("121 64 125 62 131 60 135 61", STEEL)
    p.dots("125 61", GOLD)


def trim(p):
    backdrop(p, ("#e7b995", "#e9bc97", "#e6b993"), -2)
    tools_rail(p)
    towel_rail(p, 109, "#84a495", MINT)
    p.line("127 19 129 22 128 26 130 31 135 33 139 31 140 28 138 26", WOOD_DARK)
    p.line("129 25 130 28 133 30 136 30", WOOD)
    mirror(p)
    towel_cart(p)
    table_legs(p, CORAL_DEEP, WOOD_DARK, CORAL)
    p.shape("29 57 105 57 115 62 117 70 114 76 107 80 40 80 31 77 27 73 26 64", WOOD_DARK)
    p.fill("33 69 41 73 99 73 111 70 113 74 106 78 41 78 34 75", CORAL_DEEP)
    p.shape("34 47 44 43 100 43 110 46 116 51 118 57 116 64 111 69 103 72 40 72 33 69 "
            "28 65 26 60 27 53", CORAL)
    p.fill("34 50 44 45 98 45 108 48 114 52 116 57 114 63 109 67 101 70 41 70 35 67 30 64 28 59 29 55",
           CORAL_LIGHT)
    p.fill("36 53 44 48 99 48 108 51 112 55 112 61 106 65 99 67 42 67 37 65 33 62 32 57",
           "#e5a28a")
    p.line("29 55 35 50 43 46 97 46 106 48", "#f7c49d")
    p.line("31 65 36 68 41 70 103 70 111 66 115 61", "#f1b499")
    p.line("38 55 45 52 53 52 58 53 70 53", "#dda08a")
    p.line("84 51 97 51 104 53 108 58 107 60", "#f1b499")
    p.fill("56 66 63 64 85 64 92 66 88 68 62 68", "#cd8b7a")
    p.shape("57 74 90 74 91 75 88 78 60 78 56 76", CORAL_DEEP)
    p.line("61 75 86 75", CORAL_LIGHT)
    p.line("67 76 79 76", GOLD)
    p.dots("38 74 44 75 100 75 106 74", GOLD)
    shears_tray(p)


SCENES = {"nails": nails, "trim": trim}


def write_review(scenes, destination):
    destination.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    scale = 3
    sw, sh = (side * scale for side in SIZE)
    left, top = 72, 24
    dogs = ("toy-poodle", "bernese")
    board = Image.new("RGB", (left + 3 * (sw + 3), top + 2 * (sh + 3)), "#2a2535")
    labels = ImageDraw.Draw(board)
    for column, name in enumerate(("background", *dogs)):
        labels.text((left + column * (sw + 3), 7), name, fill="#efdfcc", font=font)
    for row, (name, scene) in enumerate(scenes.items()):
        labels.text((8, top + row * (sh + 3) + sh // 2), name, fill="#efdfcc", font=font)
        board.paste(scene.resize((sw, sh), Image.Resampling.NEAREST), (left, top + row * (sh + 3)))
        for column, dog in enumerate(dogs, start=1):
            with Image.open(ROOT / "assets" / "dogs" / f"{dog}.png") as sheet:
                y = 5 * 48 if name == "trim" else 48
                sprite = sheet.crop((0, y, 48, y + 48))
            rendered = scene.copy()
            rendered.alpha_composite(sprite, PET_CELL)
            board.paste(rendered.resize((sw, sh), Image.Resampling.NEAREST),
                        (left + column * (sw + 3), top + row * (sh + 3)))
    board.save(destination / "closeups-cut.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, help="Directory for a 3× nearest-neighbor board")
    args = parser.parse_args()
    destination = ROOT / "assets" / "salon" / "closeups"
    destination.mkdir(parents=True, exist_ok=True)
    scenes = {}
    for name, draw in SCENES.items():
        paint = Paint()
        draw(paint)
        paint.image.save(destination / f"{name}.png", optimize=True)
        scenes[name] = paint.image
    if args.review:
        write_review(scenes, args.review)


if __name__ == "__main__":
    main()
