"""Draw workstations and care tools on PsoHra's native pixel grid."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = Path("assets/salon/stations")
STATION_SIZE = (72, 64)
TOOL_SIZE = (32, 32)
ANCHOR = (36, 60)
STATES = {"idle": [0], "active": [1, 2, 3]}

INK = "#513648"
ESPRESSO = "#69464c"
IVORY = "#fff0d7"
GLAZE = "#eacfb6"
ENAMEL = "#ba9b92"
TEAL_SHADE = "#42616b"
TEAL = "#5e8182"
TEAL_LIGHT = "#99b6a6"
MINT = "#c3d4b9"
DEEP_WATER = "#4d8097"
WATER = "#78acb3"
WATER_LIGHT = "#acd4cf"
FOAM = "#f4f4df"
BRASS_DARK = "#98604e"
BRASS = "#c58b55"
GOLD = "#e9b96d"
GLINT = "#fff0a7"
BERRY_DARK = "#814d63"
BERRY = "#a86075"
BERRY_LIGHT = "#c9838a"
ROSE = "#e5a08d"
CORAL = "#c17b6b"
STEEL_DARK = "#77707f"
STEEL = "#aba0a5"
STEEL_LIGHT = "#e7d9ca"


class Pixel:
    def __init__(self, size):
        self.image = Image.new("RGBA", size)
        self.draw = ImageDraw.Draw(self.image)

    def shape(self, points, color, outline=INK):
        self.draw.polygon(points, fill=color, outline=outline)

    def fill(self, points, color):
        self.shape(points, color, None)

    def box(self, bounds, color, outline=None):
        self.draw.rectangle(bounds, fill=color, outline=outline)

    def line(self, points, color, width=1):
        self.draw.line(points, fill=color, width=width)

    def dots(self, points, color):
        self.draw.point(points, fill=color)


def drop(p, x, y):
    p.fill(((x, y), (x + 1, y + 2), (x + 1, y + 3), (x, y + 4),
            (x - 1, y + 3), (x - 1, y + 2)), DEEP_WATER)
    p.line(((x, y + 1), (x, y + 2)), WATER_LIGHT)


def shine(p, x, y, color=GLINT):
    p.line(((x - 2, y), (x + 2, y)), color)
    p.line(((x, y - 2), (x, y + 2)), color)
    p.dots(((x, y),), IVORY)


def wash(p, frame):
    # Brass supply, stepped metal feet, and a deep cream enamel basin.
    p.shape(((11, 46), (19, 46), (18, 55), (17, 60), (12, 60), (11, 58)), TEAL_SHADE)
    p.shape(((53, 46), (62, 46), (61, 56), (60, 60), (55, 60), (54, 58)), TEAL_SHADE)
    p.line(((13, 53), (13, 57), (15, 58)), TEAL_LIGHT)
    p.line(((56, 53), (56, 57), (58, 58)), TEAL_LIGHT)
    p.shape(((51, 30), (51, 13), (53, 9), (56, 7), (61, 7), (64, 9),
             (65, 12), (63, 15), (60, 13), (60, 11), (56, 11), (55, 14),
             (55, 30)), BRASS)
    p.line(((52, 25), (52, 13), (54, 10), (57, 8), (61, 8), (63, 10)), GOLD)
    p.shape(((57, 15), (61, 12), (65, 13), (67, 16), (66, 18), (62, 20),
             (59, 19)), BRASS_DARK)
    p.line(((59, 15), (62, 13), (65, 14)), GOLD)
    p.line(((62, 18), (63, 18), (65, 16)), ESPRESSO)
    p.shape(((8, 32), (63, 32), (63, 45), (61, 51), (58, 54), (51, 56),
             (19, 56), (13, 54), (9, 50), (7, 44), (7, 38)), GLAZE)
    p.fill(((13, 40), (56, 40), (62, 37), (62, 45), (60, 50), (57, 53),
            (50, 55), (19, 55), (16, 54), (20, 51), (53, 51), (57, 48),
            (58, 44), (17, 45)), ENAMEL)
    p.shape(((10, 22), (16, 19), (53, 19), (61, 22), (66, 28), (66, 34),
             (64, 39), (56, 44), (16, 44), (9, 41), (5, 36), (5, 29)), IVORY)
    p.shape(((12, 25), (18, 23), (52, 23), (58, 25), (62, 29), (62, 34),
             (58, 38), (53, 40), (18, 40), (12, 38), (9, 34), (9, 29)), TEAL_SHADE)
    p.fill(((11, 31), (15, 28), (52, 26), (57, 28), (61, 31), (61, 34),
            (57, 37), (53, 39), (17, 39), (12, 37), (10, 34)), WATER)
    p.line(((15, 31), (23, 29), (39, 29), (48, 27), (53, 27)), DEEP_WATER)
    p.line(((11, 32), (13, 31), (20, 31), (24, 30), (33, 30)), WATER_LIGHT)
    p.line(((38, 36), (47, 36), (52, 34), (58, 34)), WATER_LIGHT)
    p.line(((9, 27), (14, 23), (20, 21), (33, 21)), "#fff9e5")
    p.line(((10, 41), (16, 43), (56, 43), (62, 40)), GLAZE)
    p.line(((14, 46), (17, 47), (28, 47)), IVORY)
    p.shape(((30, 48), (41, 48), (43, 50), (41, 52), (30, 52), (28, 50)), BRASS_DARK)
    p.line(((30, 49), (40, 49)), GOLD)
    p.dots(((30, 50), (41, 50)), GLAZE)
    if frame:
        phase = frame - 1
        for index in range(4):
            x = 63 - index * 2
            y = 19 + 3 * index + (phase + index) % 3
            p.line(((x, y), (x - 1, y + 1)), WATER_LIGHT)
            p.dots(((x, y + 2),), DEEP_WATER)
        for index, (x, y, width) in enumerate(((12, 33, 9), (25, 34, 8), (42, 32, 10), (51, 34, 8))):
            y += (index + phase) % 2
            p.shape(((x, y + 2), (x + 1, y), (x + 3, y), (x + 4, y - 2),
                     (x + 6, y - 2), (x + 7, y), (x + width, y + 1),
                     (x + width, y + 3), (x + 2, y + 3)), FOAM, WATER_LIGHT)
            p.dots(((x + 5, y - 1), (x + 2, y + 1)), "#fff9e5")
        drop(p, 56 + phase, 23 + phase)
        shine(p, 20 + 2 * phase, 25, WATER_LIGHT)


def dry(p, frame):
    # Tungsten-colored knobs and vents give the turbine a readable face.
    p.shape(((51, 31), (61, 29), (63, 51), (62, 56), (57, 59),
             (49, 58), (47, 55), (47, 36)), TEAL_SHADE)
    p.fill(((50, 38), (56, 37), (57, 54), (54, 57), (50, 56)), TEAL)
    p.line(((60, 38), (61, 42), (61, 51)), TEAL_LIGHT)
    p.shape(((49, 18), (49, 12), (51, 8), (59, 8), (63, 12), (65, 18),
             (65, 28), (63, 35), (59, 38), (44, 38), (41, 34), (41, 22)), TEAL_SHADE)
    p.fill(((45, 14), (51, 10), (58, 10), (62, 14), (62, 28), (59, 32),
            (46, 32), (43, 29), (43, 20)), TEAL)
    p.line(((47, 14), (51, 11), (57, 11), (60, 13)), TEAL_LIGHT)
    p.box((50, 16, 60, 29), ESPRESSO, INK)
    p.line(((51, 17), (59, 17)), BRASS)
    for y in (20, 23, 26):
        p.line(((52, y), (58, y)), TEAL_LIGHT)
        p.dots(((59, y),), TEAL)
    p.box((50, 34, 58, 35), BRASS)
    p.box((52, 33, 54, 35), GOLD)
    p.dots(((57, 34),), "#f7d792" if frame else TEAL_SHADE)
    p.shape(((46, 18), (43, 16), (38, 16), (28, 21), (28, 27), (32, 28),
             (40, 24), (46, 25), (48, 22)), BRASS_DARK)
    p.fill(((29, 22), (38, 17), (43, 17), (45, 19), (41, 20),
            (35, 22), (32, 25), (29, 25)), GOLD)
    p.line(((29, 22), (29, 26), (31, 27)), ESPRESSO)
    p.line(((30, 23), (30, 25)), BRASS_DARK)
    p.shape(((10, 45), (48, 45), (48, 54), (45, 58), (15, 58),
             (11, 56), (9, 53)), TEAL_SHADE)
    p.box((14, 56, 19, 60), ESPRESSO, INK)
    p.box((39, 56, 44, 60), ESPRESSO, INK)
    p.shape(((9, 41), (15, 35), (46, 35), (51, 38), (53, 44), (50, 49),
             (45, 52), (14, 52), (9, 49), (7, 46)), TEAL)
    p.fill(((11, 41), (16, 37), (44, 37), (49, 40), (50, 44), (47, 48),
            (44, 49), (15, 49), (11, 47), (9, 45)), TEAL_SHADE)
    for y in (39, 42, 45, 48):
        p.line(((14 if y < 48 else 17, y), (46, y)), TEAL)
    for x in range(18, 48, 5):
        p.line(((x + 2, 38), (x - 3, 48)), TEAL)
    p.line(((9, 41), (15, 36), (45, 36)), MINT)
    p.line(((11, 49), (16, 51), (43, 51)), TEAL_LIGHT)
    p.shape(((24, 50), (34, 50), (36, 52), (35, 54), (23, 54), (22, 52)), BRASS_DARK)
    p.line(((23, 51), (34, 51)), GOLD)
    if frame:
        wave = (frame - 1) * 2
        p.line(((26 - wave, 23), (22 - wave, 23), (17 - wave, 25),
                (13 - wave, 25), (10 - wave, 24)), TEAL_LIGHT)
        p.line(((25 - wave, 26), (19 - wave, 28), (14 - wave, 28),
                (10 - wave, 30), (7 - wave, 30)), WATER_LIGHT)
        p.line(((22 - wave, 31), (18 - wave, 32), (14 - wave, 34),
                (9 - wave, 34)), TEAL_LIGHT)
        p.dots(((15 - wave, 21), (12 - wave, 32), (21 - wave, 30)), FOAM)


def nails(p, frame):
    # Tall pale legs leave room below the squat, ribbed nonslip deck.
    for x in (13, 49):
        p.shape(((x, 39), (x + 8, 39), (x + 8, 48), (x + 6, 58),
                 (x + 4, 60), (x, 60), (x - 1, 58)), GLAZE)
        p.line(((x + 1, 47), (x + 1, 57)), IVORY)
        p.line(((x + 6, 49), (x + 5, 57), (x + 4, 58)), ENAMEL)
    p.shape(((14, 50), (51, 50), (53, 52), (50, 55), (15, 55), (12, 53)), ENAMEL)
    p.line(((17, 51), (50, 51)), GLAZE)
    p.shape(((8, 33), (55, 33), (60, 37), (59, 45), (54, 49), (15, 49),
             (10, 47), (7, 43), (7, 37)), BERRY_DARK)
    p.shape(((9, 28), (17, 25), (49, 25), (56, 28), (60, 33), (60, 39),
             (55, 44), (14, 44), (9, 42), (6, 38), (6, 33)), BERRY)
    p.fill(((9, 33), (16, 28), (49, 28), (54, 30), (57, 33), (57, 37),
            (54, 40), (16, 41), (11, 39), (8, 36)), BERRY_LIGHT)
    p.line(((8, 31), (16, 27), (36, 27)), "#f1ae9d")
    p.line(((11, 42), (16, 43), (53, 43), (57, 41)), ROSE)
    for x in range(14, 52, 5):
        p.line(((x + 3, 29), (x + 3, 32), (x, 35), (x, 39)), BERRY)
    p.line(((13, 35), (52, 35)), "#d18d8e")
    p.fill(((12, 37), (14, 35), (16, 35), (17, 37), (16, 39),
            (14, 38), (12, 39)), BERRY_DARK)
    p.dots(((12, 35), (14, 33), (16, 33), (18, 35)), BERRY_DARK)
    p.dots(((15, 46), (19, 46), (49, 46), (53, 46)), GOLD)
    # Tools stay next to the work surface in a removable cream side tray.
    p.shape(((50, 41), (53, 37), (65, 37), (68, 40), (68, 47), (65, 50),
             (53, 50), (50, 47)), ENAMEL)
    p.fill(((51, 41), (54, 38), (65, 38), (67, 41), (67, 44),
            (65, 47), (53, 47), (51, 45)), IVORY)
    p.box((54, 42, 64, 46), GLAZE)
    p.line(((55, 47), (65, 47), (67, 45)), IVORY)
    y = 39 if not frame else 36 - frame % 2
    p.line(((54, y + 6), (57, y + 4), (59, y + 2), (61, y + 1)), INK, 3)
    p.line(((58, y + 7), (60, y + 5), (62, y + 3)), INK, 3)
    p.line(((54, y + 6), (57, y + 4), (59, y + 3)), BERRY_LIGHT)
    p.line(((58, y + 7), (60, y + 5), (62, y + 3)), BERRY)
    p.shape(((59, y + 3), (59, y + 1), (61, y - 2), (64, y - 3),
             (65, y - 2), (63, y), (62, y + 3)), STEEL_DARK)
    p.shape(((61, y + 4), (64, y + 1), (66, y - 1), (67, y), (66, y + 2),
             (64, y + 4)), STEEL)
    p.line(((60, y + 1), (61, y - 1), (63, y - 2)), STEEL_LIGHT)
    p.dots(((61, y + 3), (65, y + 1)), GLINT)
    if frame:
        shine(p, 64 + frame, y - 4 - frame)
        p.line(((62, y - 4), (62 - frame, y - 5 - frame)), GOLD)
        p.dots(((60, y - 3), (67, y - 3 - frame)), IVORY)


def trim(p, frame):
    # A halo of copper and a lightly tinted mirror above the shear table.
    p.shape(((28, 28), (34, 28), (35, 43), (32, 46), (27, 43)), BRASS_DARK)
    p.line(((29, 30), (29, 40)), GOLD)
    p.shape(((13, 11), (17, 6), (24, 4), (38, 4), (44, 6), (48, 11),
             (49, 20), (46, 27), (40, 32), (21, 32), (15, 29), (12, 24),
             (11, 18)), BRASS_DARK)
    p.fill(((14, 11), (18, 7), (24, 5), (38, 5), (44, 8), (47, 13),
            (48, 20), (45, 26), (39, 30), (22, 30), (17, 28), (13, 22),
            (12, 18)), BRASS)
    p.shape(((17, 12), (23, 9), (38, 9), (43, 12), (44, 18), (43, 23),
             (39, 27), (23, 28), (18, 26), (15, 21), (15, 16)), WATER_LIGHT, ESPRESSO)
    p.fill(((17, 22), (26, 12), (34, 10), (37, 10), (24, 27), (21, 27)), "#c9e2d4")
    p.line(((23, 12), (27, 11), (32, 11)), FOAM)
    p.line(((35, 25), (40, 21), (41, 19)), MINT)
    p.dots(((19, 12), (23, 7), (40, 8), (46, 17), (21, 29), (39, 29)), GOLD)
    for x in (15, 50):
        p.shape(((x, 43), (x + 7, 43), (x + 6, 58), (x + 4, 60),
                 (x, 60), (x - 1, 57)), ESPRESSO)
        p.line(((x + 1, 49), (x + 1, 57)), BRASS)
        p.box((x + 1, 57, x + 4, 58), BRASS_DARK)
    p.shape(((16, 51), (54, 51), (53, 56), (49, 58), (17, 58), (14, 56)), ESPRESSO)
    p.line(((17, 54), (51, 54)), CORAL)
    p.shape(((8, 36), (58, 36), (62, 40), (61, 48), (56, 51), (13, 51),
             (8, 49), (5, 46), (5, 42)), BRASS_DARK)
    p.shape(((9, 34), (15, 31), (54, 31), (60, 33), (64, 38), (64, 41),
             (59, 45), (54, 47), (13, 47), (8, 45), (5, 42), (5, 38)), ROSE)
    p.fill(((8, 39), (14, 34), (52, 34), (57, 36), (62, 39), (60, 42),
            (54, 45), (14, 45), (9, 43)), "#de9580")
    p.line(((8, 36), (15, 32), (47, 32)), "#ffd0a8")
    p.line(((13, 46), (53, 46), (58, 44)), "#f8b79b")
    p.shape(((25, 48), (44, 48), (42, 51), (28, 51)), CORAL, ESPRESSO)
    p.line(((32, 49), (37, 49)), GOLD)
    p.dots(((14, 49), (56, 48)), GOLD)
    # Shears and comb in an angled bronze tray distinct from the mirror.
    p.shape(((49, 33), (54, 29), (65, 29), (67, 32), (67, 36), (63, 40),
             (53, 40), (49, 37)), BRASS_DARK)
    p.fill(((51, 33), (54, 30), (64, 30), (66, 33), (63, 37), (53, 38),
            (50, 36)), GOLD)
    p.fill(((52, 34), (55, 32), (63, 32), (64, 34), (61, 36), (53, 36)), ESPRESSO)
    p.line(((55, 34), (61, 33)), TEAL_LIGHT)
    p.dots(((55, 35), (57, 35), (60, 34)), MINT)
    if not frame:
        p.line(((55, 37), (59, 36), (62, 34)), STEEL_LIGHT)
        p.dots(((54, 37), (57, 37)), BERRY_DARK)
        return
    y = 20 - frame % 2
    p.shape(((51, y + 6), (52, y + 4), (55, y + 4), (56, y + 6),
             (56, y + 8), (53, y + 9), (51, y + 8)), BERRY, ESPRESSO)
    p.shape(((55, y + 8), (57, y + 7), (59, y + 8), (59, y + 10),
             (56, y + 11), (55, y + 10)), BERRY, ESPRESSO)
    p.line(((55, y + 6), (58, y + 5), (64, y + frame - 1)), STEEL_DARK, 2)
    p.line(((57, y + 8), (58, y + 5), (66, y + 4 - frame)), STEEL_LIGHT)
    p.dots(((58, y + 5),), GOLD)
    shine(p, 61 - frame, 13 + frame)
    p.line(((40 - frame, 40), (42 - frame, 39), (43 - frame, 40)), GLAZE)
    p.dots(((43 - frame, 42), (46 + frame, 37)), IVORY)


def shears(p):
    p.shape(((9, 21), (13, 16), (24, 4), (29, 2), (28, 7), (17, 20),
             (12, 24)), STEEL)
    p.fill(((15, 17), (26, 4), (27, 4), (27, 6), (18, 18)), STEEL_LIGHT)
    p.shape(((15, 24), (16, 18), (27, 11), (30, 10), (29, 15), (20, 23),
             (18, 27)), STEEL_DARK)
    p.line(((18, 20), (26, 13), (28, 13)), STEEL_LIGHT)
    p.shape(((3, 24), (4, 21), (8, 19), (11, 20), (13, 23), (11, 27),
             (7, 29), (4, 28)), BERRY)
    p.shape(((12, 26), (13, 23), (17, 21), (20, 23), (21, 26), (19, 29),
             (15, 30), (12, 29)), BERRY)
    p.fill(((5, 24), (7, 22), (9, 22), (10, 24), (8, 26), (6, 26)), (0, 0, 0, 0))
    p.fill(((14, 26), (16, 24), (18, 24), (19, 26), (17, 27), (15, 28)), (0, 0, 0, 0))
    p.dots(((5, 23), (9, 21), (14, 25), (18, 23)), ROSE)
    p.box((15, 17, 17, 19), BRASS_DARK, INK)
    p.dots(((16, 18),), GOLD)


def clipper(p):
    p.shape(((7, 23), (11, 16), (18, 8), (25, 9), (29, 14), (27, 18),
             (20, 24), (13, 29), (9, 29), (6, 26)), TEAL)
    p.fill(((9, 22), (13, 15), (19, 10), (24, 10), (26, 13), (23, 16),
            (15, 22), (10, 25)), TEAL_LIGHT)
    p.line(((9, 27), (12, 28), (20, 23), (27, 16)), TEAL_SHADE)
    p.shape(((18, 9), (21, 5), (23, 4), (30, 9), (29, 12), (27, 14),
             (23, 13)), STEEL)
    for x, y in ((22, 3), (25, 5), (28, 7)):
        p.shape(((x - 2, y + 4), (x, y), (x + 1, y - 1), (x + 2, y),
                 (x + 2, y + 1), (x, y + 4)), STEEL_LIGHT)
        p.line(((x + 1, y), (x, y + 1)), IVORY)
    p.line(((20, 8), (23, 9), (26, 11), (28, 11)), STEEL_LIGHT)
    p.shape(((12, 23), (16, 18), (19, 17), (21, 19), (19, 22), (15, 25)), TEAL_SHADE)
    p.line(((15, 22), (17, 20), (18, 20)), GOLD)
    p.line(((8, 27), (5, 27), (3, 29), (2, 29)), ESPRESSO, 2)


def nail_clippers(p):
    p.shape(((6, 22), (12, 17), (18, 11), (22, 13), (20, 17), (14, 23),
             (10, 29), (6, 29), (4, 26)), BERRY)
    p.shape(((15, 21), (21, 16), (25, 15), (27, 19), (24, 21), (20, 22),
             (17, 28), (14, 30), (11, 28)), BERRY_DARK)
    p.line(((6, 25), (13, 18)), ROSE)
    p.line(((14, 28), (18, 24), (22, 21)), BERRY_LIGHT)
    p.shape(((16, 17), (15, 12), (16, 8), (20, 4), (24, 2), (27, 4),
             (27, 6), (25, 8), (22, 8), (20, 11), (20, 15)), STEEL)
    p.shape(((19, 16), (23, 12), (25, 13), (28, 10), (30, 10), (30, 15),
             (28, 18), (23, 20), (20, 19)), STEEL)
    p.line(((17, 10), (21, 6), (24, 4), (25, 5)), STEEL_LIGHT)
    p.line(((21, 9), (22, 7), (25, 7)), IVORY)
    p.line(((23, 14), (25, 14), (28, 11), (29, 11)), IVORY)
    p.line(((25, 17), (28, 16), (29, 14)), STEEL_DARK)
    p.shape(((17, 15), (19, 13), (22, 14), (23, 16), (22, 18),
             (19, 19), (17, 17)), BRASS, INK)
    p.dots(((19, 15), (20, 15)), GOLD)


def hand_dryer(p):
    p.shape(((17, 15), (22, 15), (23, 18), (21, 26), (19, 29), (15, 29),
             (13, 26), (15, 22)), TEAL_SHADE)
    p.line(((18, 18), (18, 23), (16, 26)), TEAL_LIGHT)
    p.shape(((4, 8), (12, 8), (16, 4), (24, 3), (28, 6), (30, 10),
             (30, 16), (27, 20), (23, 21), (16, 19), (11, 15), (4, 15),
             (2, 13), (2, 10)), TEAL)
    p.fill(((6, 9), (12, 9), (17, 5), (24, 4), (27, 6), (28, 10),
            (25, 11), (17, 9), (13, 12), (6, 12)), TEAL_LIGHT)
    p.line(((4, 10), (4, 13), (6, 14)), GOLD)
    p.shape(((24, 7), (27, 8), (29, 11), (29, 15), (27, 18), (24, 18),
             (22, 16), (22, 10)), TEAL_SHADE)
    p.line(((24, 10), (26, 10), (27, 11)), MINT)
    p.line(((24, 13), (27, 13)), TEAL_LIGHT)
    p.line(((24, 16), (26, 16)), TEAL_LIGHT)
    p.dots(((20, 21), (20, 22)), BRASS)
    p.line(((16, 29), (13, 30), (7, 30)), ESPRESSO)


def brush(p):
    p.shape(((4, 24), (11, 17), (15, 18), (16, 22), (8, 29), (5, 30),
             (2, 28)), BRASS_DARK)
    p.line(((5, 25), (12, 18), (14, 19)), GOLD)
    p.shape(((12, 10), (20, 3), (24, 2), (30, 8), (30, 13), (22, 21),
             (17, 22), (11, 16), (10, 13)), BRASS)
    p.shape(((13, 11), (21, 4), (24, 4), (28, 8), (28, 13), (21, 19),
             (18, 20), (13, 15)), BERRY_DARK)
    p.line(((13, 10), (19, 4), (24, 3)), GOLD)
    for x, y in ((15, 13), (18, 10), (21, 7), (18, 16), (21, 13), (24, 10), (21, 17), (24, 14), (26, 11)):
        p.line(((x, y), (x + 1, y - 1), (x + 1, y - 2)), STEEL_LIGHT)
        p.dots(((x + 1, y - 2),), IVORY)


def comb(p):
    p.shape(((3, 21), (25, 2), (28, 2), (30, 5), (30, 7), (12, 24),
             (5, 28), (2, 26)), BRASS_DARK)
    p.fill(((3, 23), (25, 3), (27, 3), (28, 5), (27, 7), (6, 25),
            (4, 26)), GOLD)
    p.line(((4, 23), (25, 4), (27, 4)), GLINT)
    for x, y in ((10, 22), (13, 19), (16, 17), (19, 14), (22, 11), (25, 8)):
        p.line(((x, y), (x + 4, y + 5)), ESPRESSO, 2)
        p.line(((x, y), (x + 4, y + 4)), BRASS)
    p.line(((6, 24), (7, 23), (8, 24)), ESPRESSO)


def sprayer(p):
    p.line(((8, 21), (5, 25), (5, 27), (8, 29), (14, 29), (18, 27),
            (19, 25)), INK, 3)
    p.line(((8, 22), (6, 25), (6, 27), (9, 28), (14, 28), (17, 27),
            (18, 25)), TEAL_SHADE)
    p.shape(((6, 21), (9, 17), (14, 13), (18, 8), (19, 3), (24, 1),
             (28, 4), (29, 8), (27, 13), (23, 15), (19, 15), (14, 19),
             (10, 24), (7, 24)), BRASS)
    p.fill(((8, 20), (13, 15), (19, 9), (21, 4), (24, 3), (25, 5),
            (22, 8), (20, 12), (15, 16), (10, 22)), GOLD)
    p.shape(((22, 8), (27, 5), (29, 7), (29, 10), (26, 14), (22, 15),
             (20, 12)), TEAL_SHADE, ESPRESSO)
    p.line(((22, 9), (27, 6)), GLINT)
    p.dots(((23, 11), (25, 10), (27, 9), (25, 12), (27, 11)), WATER_LIGHT)
    drop(p, 26, 17)
    p.dots(((29, 15), (22, 19), (28, 22)), WATER)


def shampoo(p):
    p.shape(((7, 13), (10, 9), (21, 9), (25, 13), (27, 20), (26, 27),
             (23, 30), (8, 30), (5, 27), (4, 20)), TEAL)
    p.fill(((7, 14), (10, 11), (19, 11), (22, 13), (23, 18), (21, 25),
            (19, 28), (8, 28), (6, 24), (6, 18)), TEAL_LIGHT)
    p.line(((8, 15), (9, 13), (12, 12)), MINT)
    p.shape(((11, 8), (11, 5), (20, 5), (22, 7), (22, 10), (10, 10)), TEAL_SHADE)
    p.shape(((10, 6), (10, 3), (13, 1), (23, 1), (27, 3), (27, 5),
             (24, 5), (22, 4), (20, 4), (20, 6)), BRASS)
    p.line(((12, 3), (15, 2), (23, 2), (25, 3)), GOLD)
    p.shape(((8, 16), (21, 16), (23, 18), (23, 24), (21, 26), (9, 26),
             (7, 24), (7, 18)), IVORY, GLAZE)
    p.fill(((12, 22), (14, 20), (16, 20), (18, 22), (17, 24),
            (15, 23), (13, 24)), BERRY)
    p.dots(((12, 19), (15, 18), (18, 19)), BERRY)


def towel(p):
    p.shape(((3, 16), (7, 13), (23, 8), (27, 9), (29, 12), (29, 20),
             (26, 23), (8, 29), (4, 28), (2, 25), (2, 19)), BERRY_DARK)
    p.fill(((4, 17), (7, 14), (23, 9), (27, 10), (28, 13), (28, 20),
            (25, 22), (8, 28), (4, 27), (3, 24), (3, 19)), ROSE)
    p.fill(((5, 16), (8, 14), (23, 10), (26, 11), (28, 14), (26, 16),
            (8, 22), (5, 20)), "#f4b7a0")
    p.line(((7, 16), (16, 13), (23, 11)), IVORY)
    p.line(((5, 21), (8, 22), (26, 16), (28, 14)), BERRY, 2)
    p.line(((5, 25), (9, 26), (27, 20)), BERRY, 2)
    p.line(((8, 23), (26, 17)), IVORY)
    p.line(((8, 27), (25, 22)), GLAZE)
    p.dots(((12, 17), (14, 16), (18, 15), (20, 14), (23, 13)), CORAL)
    p.dots(((9, 27), (12, 26), (15, 25), (18, 24), (21, 23)), BERRY_LIGHT)


STATIONS = (
    ("wash", "Mytí", wash, [-29, -16, 56, 16], [-2, -21], ["sprayer", "shampoo", "towel"]),
    ("dry", "Fénování", dry, [-28, -15, 56, 15], [-6, -14], ["hand-dryer", "towel"]),
    ("nails", "Stříhání drápků", nails, [-29, -17, 59, 17], [-4, -21], ["nail-clippers"]),
    ("trim", "Úprava srsti", trim, [-29, -15, 59, 15], [-4, -17], ["scissors", "clipper", "slicker", "comb"]),
)
TOOLS = (
    ("scissors", "Rovné nůžky", shears),
    ("clipper", "Stříhací strojek", clipper),
    ("nail-clippers", "Kleštičky na drápky", nail_clippers),
    ("hand-dryer", "Ruční fén", hand_dryer),
    ("slicker", "Kartáč na srst", brush),
    ("comb", "Hřeben", comb),
    ("sprayer", "Ruční sprcha", sprayer),
    ("shampoo", "Šampon", shampoo),
    ("towel", "Ručník", towel),
)


def check(image, label):
    alpha = image.getchannel("A")
    bounds = alpha.getbbox()
    if not bounds or min(bounds[:2]) < 1 or bounds[2] > image.width - 1 or bounds[3] > image.height - 1:
        raise ValueError(f"{label} has no visible pixels or crosses the cell margin")
    if any(alpha.histogram()[1:255]):
        raise ValueError(f"{label} has non-binary alpha")


def render():
    destination = ROOT / DESTINATION
    destination.mkdir(parents=True, exist_ok=True)
    station_data = []
    tool_data = []
    for station_id, name, draw, footprint, pet, tools in STATIONS:
        width, height = STATION_SIZE
        sheet = Image.new("RGBA", (width * 4, height))
        for frame in range(4):
            tile = Pixel(STATION_SIZE)
            draw(tile, frame)
            check(tile.image, f"{station_id} frame {frame}")
            sheet.paste(tile.image, (width * frame, 0))
        path = DESTINATION / f"{station_id}.png"
        sheet.save(ROOT / path, optimize=True)
        station_data.append({
            "id": station_id, "name": name, "sheet": path.as_posix(),
            "width": width, "height": height, "frames": 4, "states": STATES,
            "activeFrameMs": 140, "anchor": ANCHOR, "footprint": footprint,
            "pet": pet, "tools": tools,
        })
    for tool_id, name, draw in TOOLS:
        tool = Pixel(TOOL_SIZE)
        draw(tool)
        check(tool.image, tool_id)
        path = DESTINATION / f"{tool_id}.png"
        tool.image.save(ROOT / path, optimize=True)
        tool_data.append({
            "id": tool_id, "name": name, "path": path.as_posix(),
            "width": TOOL_SIZE[0], "height": TOOL_SIZE[1],
        })
    manifest = {"stations": station_data, "tools": tool_data}
    data = json.dumps(manifest, ensure_ascii=False, indent=2)
    (destination.parent / "station-data.js").write_text(f"window.PSOHRA_STATIONS = {data};\n", encoding="utf-8")
    return manifest


def review_board(manifest, path):
    background = "#e6d7c3"
    foreground = "#513648"
    surface = Image.new("RGB", (818, 804), "#f6ecda")
    draw = ImageDraw.Draw(surface)
    try:
        font = ImageFont.truetype("Arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default(size=13)
    draw.text((16, 14), "PsoHra | Stanoviště a nástroje", fill=foreground, font=font)
    for index, label in enumerate(("Klid", "Aktivní 1", "Aktivní 2", "Aktivní 3")):
        draw.text((180 + index * 152, 41), label, fill=foreground, font=font)
    for row, station in enumerate(manifest["stations"]):
        y = 61 + row * 134
        draw.text((16, y + 52), station["name"], fill=foreground, font=font)
        sheet = Image.open(ROOT / station["sheet"])
        for frame in range(station["frames"]):
            x = 155 + frame * 152
            draw.rectangle((x, y, x + 143, y + 127), fill=background)
            tile = sheet.crop((frame * 72, 0, (frame + 1) * 72, 64)).resize((144, 128), Image.Resampling.NEAREST)
            surface.paste(tile, (x, y), tile)
    for index, tool in enumerate(manifest["tools"]):
        x = 16 + index % 5 * 160
        y = 605 + index // 5 * 96
        draw.rounded_rectangle((x, y, x + 146, y + 88), radius=5, fill=background)
        tile = Image.open(ROOT / tool["path"]).resize((64, 64), Image.Resampling.NEAREST)
        surface.paste(tile, (x + 41, y + 1), tile)
        draw.text((x + 73, y + 74), tool["name"], fill=foreground, font=font, anchor="mm")
    path.parent.mkdir(parents=True, exist_ok=True)
    surface.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, help="Write a magnified review board here")
    args = parser.parse_args()
    data = render()
    if args.review:
        review_board(data, args.review)
    print(f"{len(data['stations'])} stanoviště, {len(data['tools'])} nástrojů")
