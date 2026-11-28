"""Draw the salon groomer directly on the native pixel grid and export her atlas."""
import argparse
from functools import lru_cache
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 48, 56
ANCHOR = (24, 51)
DIRECTIONS = ("south", "west", "east", "north")
MOTIONS = ("idle", "walk", "carryIdle", "carryWalk", "wash", "dryer", "nailClip", "furTrim")
FRAMES = 4
CARRY = {"south": (14, -8), "west": (-16, -8), "east": (16, -8), "north": (-16, -12)}
CARRY_FACING = {"south": "east", "west": "west", "east": "east", "north": "west"}
CARRY_BEHIND = ("north",)
SHEET = "assets/salon/player/groomer.png"
CARRY_OVERLAY = "assets/salon/player/groomer-carry-front.png"

INK = "#513648"
PALETTE = {
    "ink": INK,
    "eye": "#422c3a",
    "mouth": "#a95657",
    "skinShade": "#c07c65",
    "skin": "#efad86",
    "skinLight": "#ffcf9f",
    "rose": "#de8979",
    "hairDeep": "#73474b",
    "hair": "#9b594f",
    "hairLight": "#bd765b",
    "hairGleam": "#d99972",
    "creamShade": "#cfb2a8",
    "cream": "#f1dfbc",
    "creamLight": "#fff3d9",
    "brick": "#a85960",
    "coral": "#d98072",
    "peach": "#f5ae8f",
    "tealDeep": "#406a68",
    "teal": "#5e9b91",
    "tealLight": "#96c7ae",
    "plumDeep": "#5d4c62",
    "plum": "#806782",
    "plumLight": "#ac898c",
    "aqua": "#83c9c6",
    "aquaShade": "#578e9b",
    "steel": "#abb8b2",
    "goldDeep": "#bf8155",
    "gold": "#e7b569",
    "goldLight": "#f8d788",
}


@lru_cache(maxsize=None)
def points(coords):
    values = iter(map(int, coords.split()))
    return tuple(zip(values, values))


class Pen:
    def __init__(self, image, dx=0, dy=0, angle=0):
        self.drawer = ImageDraw.Draw(image)
        self.dx, self.dy = dx, dy
        self.angle = angle

    def at(self, x, y):
        if self.angle == 1:
            x, y = -y, x
        elif self.angle == -1:
            x, y = y, -x
        return x + self.dx, y + self.dy

    def path(self, coords):
        return [self.at(*pair) for pair in points(coords)]

    def shape(self, coords, color):
        self.drawer.polygon(self.path(coords), fill=PALETTE[color], outline=INK)

    def patch(self, coords, color):
        self.drawer.polygon(self.path(coords), fill=PALETTE[color])

    def line(self, coords, color):
        self.drawer.line(self.path(coords), fill=PALETTE[color])

    def dot(self, coords, color):
        self.drawer.point(self.path(coords), fill=PALETTE[color])


def legs(image, view, motion, frame):
    """Keep the boots planted while the hips and sleeves are free to bob."""
    walking = motion in ("walk", "carryWalk")
    if view == "west":
        pairs = ((23, 52, 2, True), (25, 51, 0, False))
        for x, y, phase, far in pairs:
            phase = (frame + phase) % FRAMES
            step = (-4, -1, 4, 2)[phase] if walking else (3 if far else -2)
            lift = (0, -3, 0, -1)[phase] if walking else (-2 if far else 0)
            pen = Pen(image, x, y + lift)
            pen.shape(f"-4 -11 4 -11 {step+3} -5 {step+2} -2 {step-2} -2 {step-3} -4",
                      "plumDeep" if far else "plum")
            pen.line(f"-2 -9 {step-2} -5 {step-1} -4", "plum" if far else "plumLight")
            boot = Pen(image, x + step, y + lift)
            boot.shape("-3 -4 1 -4 3 -2 3 -1 2 0 -4 0 -5 -1 -5 -2 -3 -3",
                       "creamShade" if far else "cream")
            boot.line("-4 -2 -1 -2 1 -3", "cream" if far else "creamLight")
            boot.line("-3 -1 1 -1 2 -2", "plumDeep")
        return
    for x, phase in ((20, 0), (28, 2)):
        step = (frame + phase) % FRAMES
        lift = (0, -3, -1, 0)[step] if walking else 0
        foot_x = x + ((0, 0, 1, 0)[step] if walking and x < 24 else 0)
        pen = Pen(image, foot_x, 51 + lift)
        pen.shape("-4 -12 4 -12 4 -7 3 -3 -2 -3 -4 -5", "plum" if view == "south" else "plumDeep")
        pen.line("-2 -9 -2 -6 -1 -5", "plumLight" if view == "south" else "plum")
        pen.shape("-2 -5 2 -5 4 -3 4 -1 3 0 -3 0 -4 -1 -4 -3",
                  "cream" if view == "south" else "creamShade")
        pen.line("-2 -3 1 -3 2 -2", "creamLight" if view == "south" else "cream")
        pen.line("-3 -1 3 -1", "plumDeep")


def hair_tie(pen, view, frame, walking):
    if view == "north":
        return
    if view == "west":
        pen.shape("26 11 31 10 35 12 37 16 37 20 39 23 37 25 33 24 31 26 28 24 27 21 26 18", "hairDeep")
        pen.patch("29 13 33 12 35 14 36 17 34 16 32 17 29 16", "hair")
        pen.line("34 18 35 20 37 22", "hairLight")
        pen.shape("29 13 29 11 32 9 34 10 34 12 31 14", "coral")
        pen.dot("31 11 32 10", "peach")
    else:
        step = (0, -1, 0, 1)[frame] if walking else 0
        pen.shape(f"28 14 33 15 36 18 36 21 38 {24 + step} 35 {25 + step} "
                  f"34 {27 + step} 31 26 29 24 28 20", "hairDeep")
        pen.line("34 18 35 20 34 23 35 24", "hairLight")
        pen.shape("30 16 31 14 33 13 36 12 36 14 34 17 32 18", "coral")
        pen.line("32 15 34 14 35 13", "peach")


def torso_front(pen):
    pen.shape("19 27 29 27 32 28 34 30 34 34 32 37 33 41 33 44 30 46 18 46 15 44 "
              "15 41 16 37 14 34 14 30 16 28", "cream")
    pen.patch("16 32 19 32 20 36 17 38 17 42 16 43 16 40 17 36 15 34", "creamShade")
    pen.patch("29 30 32 29 33 31 33 34 31 36 31 40 32 42 31 44 29 44", "creamShade")
    pen.patch("20 28 28 28 27 31 25 32 22 31", "skinShade")
    pen.line("21 30 23 32 25 32 27 31", "creamLight")
    pen.shape("17 30 19 29 22 35 27 35 30 29 32 30 30 36 30 39 32 44 31 46 17 46 "
              "16 44 18 39 18 36", "teal")
    pen.patch("28 36 29 35 29 39 31 44 30 45 18 45 18 43 21 44 27 43 29 41", "tealDeep")
    pen.line("19 38 19 40 18 43 22 43", "tealLight")
    pen.line("19 36 22 36 27 36 29 35", "peach")
    pen.line("18 45 29 45 31 44", "coral")
    pen.patch("22 39 27 39 28 40 28 43 22 43 21 42 21 40", "tealDeep")
    pen.line("22 39 26 39 27 40", "tealLight")
    pen.dot("24 40 27 42", "creamLight")


def torso_side(pen):
    pen.shape("20 27 27 26 31 28 33 30 32 35 30 37 30 40 32 44 30 46 19 46 "
              "16 44 16 40 17 37 16 34 17 31", "cream")
    pen.patch("30 30 32 31 31 34 29 35 29 38 30 40 31 43 30 45 27 45 26 39 27 34", "creamShade")
    pen.line("19 30 21 29 23 29", "creamLight")
    pen.shape("20 29 22 29 22 34 24 36 28 37 30 37 30 41 32 44 30 46 19 46 16 44 "
              "17 39 17 36 19 35", "teal")
    pen.patch("25 36 29 37 29 41 31 44 29 45 20 45 19 44 24 44 27 42 26 39", "tealDeep")
    pen.line("19 37 19 40 18 43 21 44", "tealLight")
    pen.line("18 36 19 35 20 32 20 30", "peach")
    pen.line("18 44 20 45 29 45 31 44", "coral")
    pen.patch("19 40 22 40 23 42 22 43 19 43", "tealDeep")
    pen.line("19 40 21 40", "tealLight")
    pen.shape("30 37 33 36 35 37 36 39 34 39 32 38 32 41 30 41 30 39 29 38", "coral")
    pen.dot("33 37 34 38", "peach")


def torso_back(pen):
    pen.shape("19 26 29 26 32 28 34 30 34 34 32 37 33 41 32 44 29 46 19 46 "
              "16 44 15 41 16 37 14 34 14 31 16 28", "cream")
    pen.patch("15 31 16 29 20 28 22 30 21 32 18 34 17 38 16 41 16 38 17 35 15 34", "creamShade")
    pen.patch("30 29 33 30 33 34 31 37 32 41 31 43 29 43 29 37 28 34", "creamShade")
    pen.line("20 31 23 32 27 31", "creamLight")
    pen.shape("17 31 19 29 24 34 29 29 31 31 26 36 27 39 31 40 32 43 30 46 18 46 "
              "16 44 17 40 21 39 22 36", "teal")
    pen.patch("24 36 26 37 26 39 30 41 31 43 30 45 19 45 19 44 24 44 28 43 28 41 24 40", "tealDeep")
    pen.line("19 31 23 35 25 37 25 39", "tealLight")
    pen.line("29 31 26 34", "tealLight")
    pen.line("18 45 29 45 30 44", "coral")
    pen.shape("22 38 20 37 18 38 19 40 21 41 19 43 21 44 24 41 25 42 27 44 29 42 "
              "27 40 29 39 29 37 27 37 25 38", "coral")
    pen.patch("20 38 22 39 23 40 22 41 20 40 19 39", "peach")
    pen.line("25 39 27 38 28 38", "peach")
    pen.dot("24 39", "brick")


def front_head(pen, blink, focus):
    pen.shape("15 20 13 20 12 21 12 23 13 25 16 26 18 24 17 21", "skin")
    pen.shape("30 20 34 19 36 21 35 24 33 26 30 25 29 22", "skinShade")
    pen.line("13 22 14 22 15 24", "skinShade")
    pen.dot("34 22 34 23", "skin")
    pen.shape("15 18 17 14 21 12 27 12 31 15 33 19 33 24 31 28 29 30 "
              "26 31 22 31 18 30 16 28 14 25 14 21", "skin")
    pen.patch("15 20 16 17 19 15 22 14 28 14 29 16 30 18 29 20 26 20 23 19 20 20 "
              "19 22 18 25 19 27 17 27 15 25", "skinLight")
    pen.patch("29 17 31 17 32 20 32 24 30 27 28 29 26 30 22 30 19 29 18 28 "
              "21 28 25 29 28 27 29 25", "skinShade")
    pen.patch("17 25 19 24 21 25 20 26 18 26", "rose")
    pen.patch("28 24 30 24 30 25 29 26 27 25", "rose")
    pen.dot("19 25 29 25", "skinLight")
    pen.line("23 24 24 24 25 25", "skinShade")
    pen.dot("24 24", "skinLight")
    pen.line("22 19 21 19 19 20", "hairDeep")
    pen.line("26 19 28 19 29 20", "hairDeep")
    if blink:
        pen.line("19 22 20 23 21 22", "eye")
        pen.line("27 22 28 23 29 22", "eye")
    else:
        pen.patch("19 21 21 21 21 23 20 24 19 23", "eye")
        pen.patch("27 21 29 21 29 23 28 24 27 23", "eye")
        pen.dot("19 21 27 21", "creamLight")
    if focus:
        pen.line("23 27 24 28 26 27", "mouth")
    else:
        pen.line("22 26 23 27 25 27 27 26", "mouth")
        pen.dot("24 28 25 28", "skinLight")
    pen.shape("14 21 12 18 13 15 14 13 16 12 17 10 20 10 22 8 27 8 30 9 33 11 "
              "34 14 35 17 34 21 32 22 31 19 30 16 28 14 26 14 23 17 20 19 17 20 15 23", "hair")
    pen.patch("14 16 15 13 18 12 20 11 22 9 26 9 29 10 27 11 23 11 21 12 19 14 "
              "18 16 16 16 14 19", "hairLight")
    pen.patch("17 18 19 17 22 16 25 13 28 13 30 14 32 17 33 19 33 21 32 20 "
              "31 18 30 16 28 14 26 14 23 17 20 19 17 20 16 21", "hairDeep")
    pen.line("16 15 18 14 19 13 23 12 25 10 27 10", "hairGleam")
    pen.line("20 16 22 15 24 13", "hairLight")
    pen.dot("14 17 29 11 31 13", "hairLight")
    pen.line("29 11 31 11 33 13 34 15", "coral")
    pen.line("31 11 32 12", "peach")


def west_head(pen, blink, focus):
    pen.shape("16 17 21 13 27 13 30 16 31 20 30 25 27 29 23 31 19 31 16 29 "
              "15 27 13 26 12 24 13 23 15 22 15 20", "skin")
    pen.patch("16 20 18 16 21 15 26 14 28 16 29 19 26 19 24 20 23 23 21 25 18 25 "
              "16 24 14 24 15 23", "skinLight")
    pen.patch("27 16 29 17 30 20 29 25 27 28 23 30 19 30 17 28 19 28 21 29 "
              "25 27 26 24 26 20", "skinShade")
    pen.patch("18 25 21 24 23 25 21 26 19 26", "rose")
    pen.line("16 20 17 19 20 19 21 20", "hairDeep")
    if blink:
        pen.line("17 22 18 23 20 22", "eye")
    else:
        pen.patch("17 21 19 20 20 21 20 23 18 24 17 23", "eye")
        pen.dot("18 21", "creamLight")
    pen.dot("14 24", "skinLight")
    pen.line("15 26 17 27 19 26" if focus else "15 26 17 27 20 26", "mouth")
    pen.dot("18 28", "skinLight")
    pen.shape("24 21 27 20 29 22 28 25 26 27 24 26 23 24", "skin")
    pen.line("25 24 26 22 27 22", "skinShade")
    pen.dot("26 25", "creamLight")
    pen.shape("15 20 13 18 13 16 14 14 15 12 18 11 19 9 24 8 28 8 31 9 33 11 "
              "34 14 33 18 32 21 33 25 31 27 29 27 29 24 29 22 27 21 24 22 23 24 "
              "22 23 22 20 23 18 24 17 24 15 21 16 19 18 16 19", "hair")
    pen.patch("14 17 15 14 18 12 20 11 24 9 28 9 30 10 28 11 24 11 20 13 17 15 15 17", "hairLight")
    pen.patch("18 17 21 15 24 14 26 14 27 16 25 17 24 19 24 21 22 23 22 20 "
              "23 18 24 17 24 15 21 16 19 18 16 19", "hairDeep")
    pen.patch("31 12 32 13 33 15 32 18 31 21 32 25 30 26 30 23 29 21 27 20 27 18 29 16", "hairDeep")
    pen.line("16 16 17 14 20 12 22 12 24 10 26 10", "hairGleam")
    pen.line("27 13 28 12 30 12", "hairLight")
    pen.line("29 18 30 16 30 14", "hairLight")
    pen.dot("19 14 24 13", "hairLight")


def north_head(pen, sway):
    pen.shape("14 21 12 21 12 23 13 25 15 26 17 24", "skinShade")
    pen.shape("32 21 35 21 36 22 35 24 33 26 31 25", "skinShade")
    pen.shape("15 15 16 12 18 11 20 9 23 8 27 8 30 9 32 11 34 15 35 19 34 23 "
              "34 25 32 27 29 29 25 30 21 30 18 29 16 27 14 24 13 20", "hair")
    pen.patch("15 17 16 14 19 12 21 10 24 9 27 9 30 10 31 12 28 12 26 11 23 11 "
              "21 13 19 14 17 17 16 20 15 20", "hairLight")
    pen.patch("29 13 33 15 34 19 33 23 33 25 31 27 28 28 25 29 21 29 18 28 16 26 "
              "16 23 18 25 20 26 24 27 28 25 30 22 30 19", "hairDeep")
    pen.line("17 16 19 14 22 13 24 11 27 10 30 11", "hairGleam")
    pen.line("17 22 18 18 21 16 23 15 27 14", "hairLight")
    pen.line("19 23 20 20 22 18 25 17", "hairLight")
    pen.shape("25 19 22 17 21 15 22 14 26 15 28 17 29 16 32 15 34 16 33 18 31 20 "
              "29 21 28 23 26 22", "coral")
    pen.patch("22 15 25 16 27 18 25 18 23 17", "peach")
    pen.line("29 18 31 17 33 16", "peach")
    pen.dot("28 19", "creamLight")
    pen.shape(f"26 19 29 19 31 21 32 24 33 26 32 {29 + sway} 33 {31 + sway} "
              f"29 {33 + sway} 28 {31 + sway} 26 {32 + sway} 24 30 24 26 25 24", "hairDeep")
    pen.patch("27 21 29 20 30 22 31 25 30 27 31 29 29 31 29 29 27 29 26 30 25 28 "
              "26 25", "hair")
    pen.line("28 22 29 24 28 26 27 28", "hairLight")
    pen.dot("28 22 30 27", "hairGleam")


def arm(image, shoulder, wrist, far=False, raised=False):
    """A rolled sleeve, forearm and a two-pixel thumb bridge."""
    x, y = shoulder
    wx, wy = wrist
    horizontal = -1 if wx < x else 1
    pen = Pen(image, x, y)
    tx, ty = wx - x, wy - y
    elbow_x = round(tx * .57)
    elbow_y = round(ty * .58) + (1 if raised else 0)
    pen.shape(f"-2 -2 2 -2 3 0 {elbow_x+2} {elbow_y-1} {tx+2} {ty-2} {tx+3} {ty} "
              f"{tx+2} {ty+2} {tx-1} {ty+2} {elbow_x-2} {elbow_y+2} -3 1",
              "skinShade" if far else "skin")
    pen.line(f"{elbow_x-1} {elbow_y} {tx-1*horizontal} {ty-1} {tx+horizontal} {ty}",
             "skin" if far else "skinLight")
    pen.dot(f"{tx+1} {ty+1}", "skinShade")
    pen.shape(f"-2 -3 2 -3 3 -2 3 1 {elbow_x+2} {elbow_y-1} {elbow_x+1} {elbow_y+1} "
              f"{elbow_x-1} {elbow_y+2} {elbow_x-3} {elbow_y} -3 0",
              "creamShade" if far else "cream")
    pen.line(f"{elbow_x-2} {elbow_y} {elbow_x} {elbow_y+1} {elbow_x+1} {elbow_y}",
             "cream" if far else "creamLight")


def draw_tool(image, kind, frame, position, angle):
    pen = Pen(image, *position, angle)
    if kind == "wash":
        pen.shape("-5 -3 0 -3 2 -2 2 1 1 2 -5 2 -6 1 -6 -2", "gold")
        pen.line("-5 0 -4 1 0 1 1 0", "goldDeep")
        pen.line("-5 -2 -2 -2 -1 -1", "goldLight")
        pen.dot("-4 0 0 -2", "goldDeep")
        if frame in (1, 2, 3):
            bubbles = ("", "-7 -3 -8 -2 -7 -1 -6 -2", "-8 -4 -10 -4 -10 -2 -8 -2 -7 -3", "-8 -5 -9 -4 -8 -3 -7 -4")
            pen.patch(bubbles[frame], "aquaShade")
            pen.dot(("", "-7 -3 -7 -2", "-9 -4 -9 -3 -7 0 -5 2", "-8 -5 -8 -4 -9 0")[frame], "creamLight")
            pen.dot(("", "-4 -4 -8 1", "-10 0 -6 -5 -7 2 -5 3 -3 2", "-10 -2 -5 -5 -7 0")[frame], "aqua")
            if frame == 2:
                pen.line("-6 0 -5 1 -3 1", "creamLight")
                pen.dot("-8 1 -10 -1 -7 3", "aquaShade")
    elif kind == "dryer":
        pen.shape("-4 -4 2 -4 4 -2 4 1 2 2 2 5 0 6 -2 5 -2 2 -5 1 -5 -2", "coral")
        pen.shape("-8 -3 -5 -3 -3 -2 -3 0 -5 1 -8 1 -9 0 -9 -2", "tealDeep")
        pen.patch("-8 -2 -5 -2 -4 -1 -5 0 -8 0", "steel")
        pen.patch("-3 -3 2 -3 3 -2 3 0 0 1 -1 0 -3 0", "coral")
        pen.line("-2 -2 0 -2 1 -1", "peach")
        pen.dot("2 0 0 4", "brick")
        pen.line("-8 -2 -8 0", "tealLight")
        if frame != 0:
            pen.line(("", "-11 -2 -13 -2 -14 -3", "-12 -2 -14 -2 -15 -3", "-11 -1 -13 -1 -15 -2")[frame], "aquaShade")
            pen.dot(("", "-11 0 -14 1", "-11 0 -13 1 -16 0", "-12 1 -14 2")[frame], "aqua")
            pen.dot(("", "-13 -2", "-14 -2", "-15 -2")[frame], "creamLight")
    elif kind == "nailClip":
        pen.shape("-5 -2 -1 -3 2 -2 2 1 0 3 -4 3 -6 1", "tealDeep")
        pen.shape("-7 -2 -5 -3 -2 -2 -3 0 -5 1 -7 0 -8 -1", "steel")
        if frame in (0, 1):
            pen.line("-7 -1 -5 -1 -4 -2", "creamLight")
            pen.line("-2 1 0 0 2 1", "coral")
        else:
            pen.line("-7 -1 -5 0 -4 -1", "creamLight")
            pen.line("-1 -1 0 -1 1 0", "coral")
        pen.dot("-3 1", "peach")
        if frame == 2:
            pen.dot("-10 -1 -9 -3 -9 1", "creamLight")
            pen.dot("-11 0", "aquaShade")
    else:
        pen.shape("-7 -3 -4 -2 -1 -1 1 -3 3 -3 4 -1 2 0 4 1 3 3 1 3 -1 1 -4 2 -7 3 -6 1 -3 0 -6 -1", "steel")
        if frame in (1, 3):
            pen.shape("-8 -1 -3 -1 -1 -1 1 -3 3 -3 4 -1 2 0 4 1 3 3 1 3 -1 1 -3 1 -8 0", "steel")
            pen.line("-7 -1 -3 -1", "creamLight")
        else:
            pen.line("-6 -2 -3 -1", "creamLight")
            pen.line("-6 2 -3 1", "creamLight")
        pen.dot("2 -2 2 2", "coral")
        pen.dot("-1 0", "creamLight")
        if frame == 1:
            pen.dot("-10 -1 -9 -3 -9 1", "gold")
        if frame == 2:
            pen.dot("-10 1 -11 2", "creamShade")


def body_shift(motion, frame):
    return ((0, -1, 0, -1) if motion in ("walk", "carryWalk") else (0, 0, -1, 0))[frame]


def draw_head(image, view, motion, frame, shift, lean=0):
    walking = motion in ("walk", "carryWalk")
    working = motion in MOTIONS[4:]
    head_dip = (working and frame in (1, 2)) or (motion in ("idle", "carryIdle") and frame == 1)
    hair = Pen(image, lean if view == "west" else 0, shift + int(head_dip))
    hair_tie(hair, view, frame, walking)
    blink = motion in ("idle", "carryIdle") and frame == 3
    focus = working and frame in (1, 2)
    if view == "west":
        west_head(hair, blink, focus)
    elif view == "south":
        front_head(hair, blink, focus)
    else:
        north_head(hair, (0, -1, 0, 1)[frame])


def carrying_arm(image, view, y, shift):
    if view == "west":
        arm(image, (26, y + 1), (7, 39 + shift), raised=True)
    elif view == "south":
        arm(image, (17, y + 1), (34, 40 + shift), raised=True)
    else:
        arm(image, (17, y), (10, 31 + shift), raised=True)


def draw_frame(direction, motion, frame):
    image = Image.new("RGBA", (WIDTH, HEIGHT))
    view = "west" if direction == "east" else direction
    moving = motion in ("walk", "carryWalk")
    carrying = motion in ("carryIdle", "carryWalk")
    working = motion in MOTIONS[4:]
    shift = body_shift(motion, frame)
    lean = (0, -1, -1, 0)[frame] if working else 0
    if motion == "wash":
        lean = (-1, 0, -1, 0)[frame]
    swing = (-1, 0, 1, 0)[frame] if moving else 0
    legs(image, view, motion, frame)
    torso = Pen(image, lean if view == "west" else 0, shift)
    shoulders_y = 31 + shift

    if view == "west":
        rear = (16 + swing, 41 + shift)
        if carrying:
            rear = (10, 36 + shift)
        if working:
            rear = (13, 38 + shift)
        arm(image, (21 + lean, shoulders_y), rear, far=True, raised=carrying or working)
        torso_side(torso)
    else:
        (torso_front if view == "south" else torso_back)(torso)

    draw_head(image, view, motion, frame, shift, lean)

    if working:
        extension = {
            "wash": (1, -3, 2, -2),
            "dryer": (1, 0, -1, 1),
            "nailClip": (1, 0, -1, 1),
            "furTrim": (0, -1, -2, 0),
        }[motion][frame]
        height = {"wash": (2, -1, 0, -3), "dryer": (0, -2, -1, 0),
                  "nailClip": (1, 0, -1, 1), "furTrim": (0, -1, -2, 0)}[motion][frame]
        if view == "west":
            wrist = ((16 if motion == "dryer" else 12) + extension, 35 + height + shift)
            arm(image, (26 + lean, shoulders_y + 1), wrist, raised=True)
            draw_tool(image, motion, frame, (wrist[0] + 2, wrist[1] - 1), 0)
        elif view == "south":
            arm(image, (32, shoulders_y + 1), (31, 39 + shift), far=True, raised=True)
            wrist = (18 + extension, 35 + height + shift)
            arm(image, (16, shoulders_y), wrist, raised=True)
            draw_tool(image, motion, frame, (wrist[0] - 1, wrist[1] + 1), -1)
        else:
            arm(image, (16, shoulders_y), (13, 37 + shift), far=True)
            wrist = (36 - extension, 32 + height + shift)
            arm(image, (32, shoulders_y), wrist, raised=True)
            draw_tool(image, motion, frame, (wrist[0] - 1, wrist[1] - 1), 1)
    elif carrying:
        if view == "south":
            arm(image, (31, shoulders_y), (39, 36 + shift), far=True, raised=True)
        elif view == "north":
            arm(image, (31, shoulders_y), (23, 31 + shift), far=True, raised=True)
        carrying_arm(image, view, shoulders_y, shift)
    elif view == "west":
        arm(image, (26, shoulders_y + 2), (26 - swing * 2, 42 + shift), raised=False)
    else:
        arm(image, (16, shoulders_y + 1), (14, 41 + shift + swing), far=view == "north")
        arm(image, (32, shoulders_y + 1), (34, 41 + shift - swing), far=False)

    if direction == "east":
        image = ImageOps.mirror(image)
    bounds = image.getchannel("A").getbbox()
    if not bounds or min(bounds[:2]) < 1 or bounds[2] > WIDTH - 1 or bounds[3] > HEIGHT - 1:
        raise ValueError((direction, motion, frame, bounds))
    return image


def carry_foreground(direction, motion, frame):
    """Hair and the supporting arm pass in front of the held dog's sprite."""
    image = Image.new("RGBA", (WIDTH, HEIGHT))
    view = "west" if direction == "east" else direction
    shift = body_shift(motion, frame)
    draw_head(image, view, motion, frame, shift)
    carrying_arm(image, view, 31 + shift, shift)
    return ImageOps.mirror(image) if direction == "east" else image


def atlas():
    result = Image.new("RGBA", (WIDTH * (len(MOTIONS) * FRAMES), HEIGHT * len(DIRECTIONS)))
    overlay = Image.new("RGBA", result.size)
    for row, direction in enumerate(DIRECTIONS):
        for clip, motion in enumerate(MOTIONS):
            poses = [draw_frame(direction, motion, frame) for frame in range(FRAMES)]
            if len({pose.tobytes() for pose in poses}) != FRAMES:
                raise ValueError(f"Repeated pose in {direction} {motion}")
            for frame, pose in enumerate(poses):
                offset = ((clip * FRAMES + frame) * WIDTH, row * HEIGHT)
                result.paste(pose, offset)
                if motion in ("carryIdle", "carryWalk") and direction not in CARRY_BEHIND:
                    overlay.paste(carry_foreground(direction, motion, frame), offset)
    return result, overlay


def review(sheet, carry, directory):
    directory.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default()
    unit = 3
    sw, sh = WIDTH * unit, HEIGHT * unit
    left, top = 105, 24
    for row, direction in enumerate(DIRECTIONS):
        board = Image.new("RGB", (left + FRAMES * sw + 12, top + len(MOTIONS) * sh + 12), "#2a2535")
        pen = ImageDraw.Draw(board)
        pen.text((12, 8), direction, fill="#f4e7d5", font=font)
        for clip, motion in enumerate(MOTIONS):
            pen.text((12, top + clip * sh + 74), motion, fill="#f4e7d5", font=font)
            for frame in range(FRAMES):
                x, y = left + frame * sw, top + clip * sh
                pen.rectangle((x + 1, y + 1, x + sw - 2, y + sh - 2), fill="#eadccb" if clip % 2 == 0 else "#d8ccbb")
                ax, ay = (clip * FRAMES + frame) * WIDTH, row * HEIGHT
                pose = sheet.crop((ax, ay, ax + WIDTH, ay + HEIGHT)).resize((sw, sh), Image.Resampling.NEAREST)
                board.paste(pose, (x, y), pose)
        board.save(directory / f"groomer-{direction}.png")
    review_carry(sheet, carry, directory, font)


def review_carry(sheet, carry, directory, font):
    dog_ids = ("toy-poodle", "pembroke-corgi", "bernese", "greyhound")
    scale = 2
    tile_width, tile_height = 88, 62
    left, top = 78, 24
    board = Image.new("RGB", (left + len(dog_ids) * tile_width * scale, top + len(DIRECTIONS) * tile_height * scale), "#2a2535")
    pen = ImageDraw.Draw(board)
    col = MOTIONS.index("carryIdle") * FRAMES * WIDTH
    for idx, dog in enumerate(dog_ids):
        pen.text((left + 6 + idx * tile_width * scale, 8), dog, fill="#f4e7d5", font=font)
        pet_sheet = Image.open(ROOT / "assets" / "dogs" / f"{dog}.png")
        for row, direction in enumerate(DIRECTIONS):
            tile = Image.new("RGB", (tile_width, tile_height), "#eadccb" if row % 2 == 0 else "#d8ccbb")
            pet_row = DIRECTIONS.index(CARRY_FACING[direction]) * WIDTH
            pet = pet_sheet.crop((0, pet_row, WIDTH, pet_row + WIDTH))
            region = (col, row * HEIGHT, col + WIDTH, (row + 1) * HEIGHT)
            person = sheet.crop(region)
            hands_and_head = carry.crop(region)
            origin = (20, 4)
            dx, dy = CARRY[direction]
            dog_pos = (origin[0] + dx, origin[1] + ANCHOR[1] + dy - 40)
            if direction in CARRY_BEHIND:
                tile.paste(pet, dog_pos, pet)
            tile.paste(person, origin, person)
            if direction not in CARRY_BEHIND:
                tile.paste(pet, dog_pos, pet)
                tile.paste(hands_and_head, origin, hands_and_head)
            pen.text((12, top + row * tile_height * scale + 51), direction, fill="#f4e7d5", font=font)
            tile = tile.resize((tile_width * scale, tile_height * scale), Image.Resampling.NEAREST)
            board.paste(tile, (left + idx * tile_width * scale, top + row * tile_height * scale))
    board.save(directory / "carry-placement.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, help="Write nearest-neighbor motion boards here")
    args = parser.parse_args()
    sheet, carry = atlas()
    output = ROOT / SHEET
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, optimize=True)
    carry.save(ROOT / CARRY_OVERLAY, optimize=True)
    metadata = {
        "sheet": SHEET, "width": WIDTH, "height": HEIGHT, "anchor": ANCHOR,
        "directions": DIRECTIONS, "motions": MOTIONS, "frames": FRAMES, "carry": CARRY,
        "carryDogFacing": CARRY_FACING, "carryDogBehind": CARRY_BEHIND, "carryOverlay": CARRY_OVERLAY,
    }
    (output.parent.parent / "player-data.js").write_text(
        "window.PSOHRA_PLAYER = " + json.dumps(metadata, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    if args.review:
        review(sheet, carry, args.review)


if __name__ == "__main__":
    main()
