"""Pixel drawings for the five companion breeds, authored on a 48 px grid."""

from dataclasses import dataclass, replace
from functools import partial

from PIL import Image, ImageDraw, ImageColor


INK = "#513648"
EYE = "#332331"
GLEAM = "#fff2d8"
DRIP = "#5684aa"
DRIP_LIGHT = "#c5f2ec"


@dataclass(frozen=True)
class View:
    body: tuple
    backlight: tuple
    chest: tuple
    head: tuple
    crown: tuple
    ears: tuple
    tail: tuple
    paws: tuple
    muzzle: tuple = ()
    eyes: tuple = ()
    nose: tuple = ()
    marks: tuple = ()


def palette(name, dark, mid, light, accent, *, mask=None, ear=None, spot=None, pattern=None):
    return {
        "name": name,
        "dark": dark,
        "mid": mid,
        "light": light,
        "accent": accent,
        "mask": mask or dark,
        "ear": ear or dark,
        "spot": spot or dark,
        "pattern": pattern,
    }


def mix(color, other, proportion):
    first, second = (ImageColor.getrgb(value) if isinstance(value, str) else value for value in (color, other))
    return tuple(round(a * (1 - proportion) + b * proportion) for a, b in zip(first, second))


def points(*coords):
    return tuple(zip(coords[::2], coords[1::2]))


P = points

# For each direction: torso, lit planes, head, silhouette features and face.
# The paws are center x, upper y and half-width.
CHIHUAHUA = {
    "west": View(
        P(17,25, 22,22, 30,22, 34,25, 34,32, 29,35, 19,35, 15,31),
        P(19,25, 24,23, 29,23, 32,25, 31,27, 27,26, 23,28, 18,28),
        P(17,29, 22,27, 22,31, 20,34, 18,34, 16,32),
        P(8,21, 11,16, 17,14, 23,16, 26,21, 25,26, 21,31, 14,31, 11,28, 6,27, 5,24),
        P(10,21, 12,17, 17,15, 22,17, 22,19, 19,19, 17,21, 14,20, 12,23, 8,23),
        (P(18,17, 21,9, 26,6, 28,7, 27,14, 23,20),
         P(11,19, 8,15, 7,7, 8,6, 14,10, 17,16, 15,21)),
        P(32,27, 34,22, 39,20, 41,21, 41,23, 38,24, 37,29, 33,31),
        ((18,32,1), (30,32,1), (21,35,1), (31,35,1)),
        P(6,24, 9,22, 13,22, 15,24, 15,27, 12,29, 8,28, 5,26),
        ((15,21,2),), (6,24),
        (("line", "dark", P(9,27, 12,27, 13,26)),
         ("line", "dark", P(17,29, 20,28)),
         ("dot", "light", P(19,23))),
    ),
    "south": View(
        P(17,20, 22,18, 27,18, 32,21, 34,28, 32,34, 28,37, 20,37, 16,33, 15,25),
        P(17,22, 21,19, 26,19, 28,20, 27,24, 20,24),
        P(19,29, 28,28, 29,34, 27,37, 21,37, 19,35),
        P(14,19, 18,16, 23,15, 29,16, 34,20, 34,26, 31,31, 28,34, 21,35, 16,32, 13,28, 13,23),
        P(15,22, 18,18, 22,17, 27,17, 30,19, 28,20, 24,21, 23,24, 21,22, 17,24),
        (P(15,21, 11,18, 8,12, 8,6, 10,7, 15,10, 20,17, 19,21),
         P(29,18, 34,10, 39,6, 40,7, 39,14, 35,21, 32,23)),
        P(29,21, 32,17, 35,15, 39,15, 40,17, 37,19, 34,19, 33,23),
        ((17,32,1), (31,32,1), (20,36,2), (28,36,2)),
        P(17,28, 20,26, 23,27, 26,26, 30,28, 31,31, 28,33, 21,34, 18,32),
        ((18,24,2), (28,24,2)), (23,28),
        (("line", "dark", P(21,31, 23,32, 26,31)),),
    ),
    "north": View(
        P(16,27, 20,24, 28,24, 33,27, 33,33, 31,37, 27,39, 20,38, 16,35, 15,30),
        P(17,28, 21,25, 27,25, 30,27, 28,30, 23,30, 19,32, 17,31),
        P(17,33, 19,36, 23,37, 23,38, 20,37, 17,35),
        P(14,20, 17,16, 22,14, 28,14, 33,17, 35,22, 32,28, 28,30, 20,30, 15,27),
        P(15,21, 18,17, 22,16, 28,16, 31,18, 28,19, 26,18, 22,19, 19,23, 15,23),
        (P(15,23, 11,18, 8,11, 8,6, 10,6, 15,10, 20,17, 18,22),
         P(29,17, 33,11, 39,6, 40,6, 39,14, 35,21, 32,22)),
        P(24,35, 23,32, 25,27, 29,25, 34,25, 34,27, 30,29, 28,33, 28,36, 26,38),
        ((17,31,1), (31,31,1), (20,37,1), (28,37,1)),
        marks=(("line", "dark", P(19,24, 20,26, 22,27)),),
    ),
}


PUG = {
    "west": View(
        P(14,25, 18,21, 29,20, 34,23, 37,28, 36,33, 32,37, 20,37, 15,34),
        P(18,25, 21,22, 29,21, 33,24, 32,26, 27,25, 24,28, 17,28),
        P(16,29, 23,28, 25,31, 23,35, 19,35, 16,33),
        P(7,20, 10,16, 16,14, 22,15, 26,18, 28,23, 27,29, 23,34, 16,35, 10,32, 6,29, 5,24),
        P(8,22, 12,17, 16,16, 22,17, 25,20, 20,20, 17,19, 14,22, 11,21, 8,24),
        (P(10,17, 7,16, 6,18, 6,22, 8,25, 11,22, 12,19),
         P(20,16, 24,14, 28,15, 29,19, 27,24, 23,23, 22,20)),
        P(32,26, 33,20, 37,18, 41,18, 44,21, 44,24, 42,27, 38,28, 35,26),
        ((17,33,2), (31,33,2), (21,35,2), (34,35,2)),
        P(5,23, 8,22, 11,24, 14,24, 17,27, 16,32, 13,34, 8,31, 5,29),
        ((11,23,2),(19,22,2)), (6,25),
        (("line","dark",P(11,19, 13,18, 17,18, 19,19)),
         ("line","dark",P(12,20, 14,19, 17,20)),
         ("line","mid",P(8,29, 12,29, 13,28)),
         ("line","dark",P(20,29, 23,28))),
    ),
    "south": View(
        P(13,22, 17,19, 28,18, 34,21, 37,27, 36,33, 32,38, 17,38, 12,34, 11,27),
        P(14,23, 19,20, 28,19, 32,22, 29,24, 24,23, 20,25, 14,26),
        P(16,29, 31,29, 31,35, 28,38, 20,38, 16,35),
        P(11,20, 15,16, 20,14, 28,14, 34,17, 37,21, 38,27, 35,32, 31,35, 17,35, 12,32, 10,27),
        P(12,23, 16,18, 20,16, 27,16, 32,18, 34,21, 29,21, 25,19, 20,20, 16,23),
        (P(12,17, 9,18, 8,22, 9,26, 12,27, 15,23, 16,18),
         P(33,17, 37,17, 40,20, 39,25, 36,27, 33,23, 32,19)),
        P(31,22, 31,18, 33,15, 37,14, 40,16, 41,19, 39,23, 36,24),
        ((15,34,2),(33,34,2),(19,36,3),(29,36,3)),
        P(14,27, 18,25, 23,26, 27,25, 32,26, 34,30, 31,33, 27,35, 21,35, 16,33, 14,30),
        ((16,24,2),(30,24,2)), (23,28),
        (("line","dark",P(18,19, 21,18, 26,18, 29,19)),
         ("line","dark",P(19,21, 22,20, 26,20, 28,21)),
         ("line","mid",P(19,31, 21,32, 23,31, 27,32, 29,31)),
         ("dot","mid",P(18,29, 30,29))),
    ),
    "north": View(
        P(13,27, 17,23, 31,22, 36,26, 37,31, 35,36, 31,39, 16,39, 12,35, 11,31),
        P(13,29, 17,25, 25,24, 31,25, 33,28, 31,30, 26,28, 21,30, 17,30, 14,33),
        P(13,33, 15,36, 19,38, 17,38, 14,37, 12,35),
        P(11,21, 14,16, 20,14, 27,14, 34,16, 38,21, 37,25, 32,30, 16,30, 12,27),
        P(12,22, 15,18, 21,16, 27,16, 33,18, 34,20, 29,19, 24,20, 19,20, 14,23),
        (P(13,17, 9,18, 8,23, 10,27, 13,27, 16,23, 16,18),
         P(32,17, 37,17, 40,21, 38,26, 35,27, 33,25, 31,20)),
        P(21,36, 20,32, 22,28, 26,27, 30,29, 31,32, 30,36, 27,38, 23,38),
        ((13,31,2),(34,31,2),(17,37,3),(30,37,3)),
        marks=(("line","dark",P(17,25, 22,26, 27,25, 31,25)),),
    ),
}


DACHSHUND = {
    "west": View(
        P(13,29, 16,25, 25,24, 35,24, 40,26, 41,29, 40,34, 36,37, 18,37, 13,34),
        P(16,27, 21,25, 34,25, 38,26, 38,29, 32,28, 27,29, 22,28, 19,30, 14,30),
        P(14,32, 19,32, 24,34, 28,33, 34,35, 34,36, 19,36, 15,34),
        P(7,23, 10,20, 15,18, 21,19, 25,22, 26,27, 23,31, 17,34, 11,31, 6,31, 3,29, 3,26),
        P(7,25, 10,21, 15,19, 20,20, 23,22, 20,23, 17,22, 13,24, 10,24, 7,26),
        (P(19,20, 23,20, 26,23, 27,29, 26,34, 23,36, 20,35, 19,31, 17,25),),
        P(38,29, 40,25, 43,21, 45,16, 46,16, 46,20, 44,25, 42,30, 39,32),
        ((18,34,1),(36,34,1),(21,37,2),(37,37,2)),
        P(4,26, 9,25, 12,25, 15,27, 15,29, 12,31, 8,31, 4,30, 3,29),
        ((13,24,1),), (4,27),
        (("line","dark",P(6,29, 9,29, 12,28)), ("dot","accent",P(12,22, 13,22))),
    ),
    "south": View(
        P(17,14, 22,11, 28,11, 31,15, 33,23, 32,34, 28,38, 20,38, 16,35, 16,22),
        P(17,18, 19,14, 23,12, 27,12, 29,15, 27,18, 22,18, 20,22, 17,22),
        P(19,28, 28,27, 31,32, 28,37, 21,37, 18,33),
        P(15,26, 17,22, 21,20, 27,20, 31,22, 33,26, 32,32, 29,35, 25,37, 22,37, 16,33),
        P(16,26, 19,23, 22,21, 26,21, 29,23, 26,24, 24,25, 20,24, 17,28),
        (P(17,23, 13,23, 10,26, 9,33, 10,36, 13,38, 16,36, 17,31, 19,27),
         P(30,23, 34,23, 37,26, 38,33, 37,37, 35,38, 32,36, 31,31, 29,27)),
        P(23,13, 23,10, 26,7, 31,5, 33,6, 30,8, 27,10, 26,14),
        ((17,30,1),(31,30,1),(19,37,2),(28,37,2)),
        P(18,30, 21,29, 24,29, 27,29, 30,31, 29,34, 25,36, 21,35, 19,33),
        ((19,28,1),(28,28,1)), (23,32),
        (("dot","accent",P(18,26, 19,26, 27,26, 28,26)), ("line","dark",P(22,34, 24,35, 26,34))),
    ),
    "north": View(
        P(16,18, 19,15, 29,15, 32,20, 33,31, 31,36, 27,39, 20,39, 17,37, 15,31),
        P(17,21, 20,17, 26,17, 29,20, 30,23, 28,25, 26,22, 22,22, 19,26, 18,32, 16,30),
        P(16,32, 18,35, 19,36, 23,38, 20,38, 17,36),
        P(16,15, 18,10, 22,8, 27,8, 31,10, 33,15, 32,20, 29,24, 20,24, 16,21),
        P(17,15, 19,11, 22,9, 27,9, 30,11, 29,13, 24,12, 21,15, 17,17),
        (P(17,11, 13,12, 10,16, 10,22, 12,26, 15,26, 17,22, 18,14),
         P(30,11, 34,12, 37,15, 38,21, 36,25, 33,26, 31,23, 30,17)),
        P(22,36, 23,31, 26,27, 29,22, 31,22, 31,26, 27,32, 27,36, 25,38, 23,38),
        ((16,25,1),(32,25,1),(19,36,2),(29,36,2)),
        marks=(("line","dark",P(19,19, 21,21, 26,21, 29,19)),),
    ),
}


YORKIE = {
    "west": View(
        P(15,25, 19,22, 26,21, 32,22, 36,25, 37,31, 35,34, 36,37, 32,37, 29,39, 26,37, 22,38, 21,36, 17,38, 14,35),
        P(17,26, 21,23, 26,22, 31,23, 34,25, 35,29, 31,27, 30,34, 28,36, 29,28, 25,26, 23,32, 21,34, 22,28, 19,30, 18,33, 16,31),
        P(15,30, 19,28, 22,30, 21,34, 18,36, 15,34),
        P(7,21, 10,16, 15,14, 20,14, 25,17, 28,22, 27,29, 25,32, 25,35, 22,34, 19,36, 17,34, 13,36, 12,33, 8,33, 8,29, 5,27, 5,24),
        P(8,21, 12,17, 16,15, 21,16, 25,19, 24,23, 22,21, 21,25, 18,21, 17,23, 16,20, 13,23, 12,21, 9,25, 7,25),
        (P(18,16, 20,10, 22,8, 24,10, 25,17, 22,21),
         P(11,17, 8,12, 8,7, 10,7, 15,11, 17,16, 15,19)),
        P(34,28, 35,23, 37,19, 41,16, 43,16, 43,19, 41,21, 41,24, 38,29),
        ((18,34,1),(32,33,1),(21,36,2),(33,36,2)),
        P(6,24, 10,23, 14,24, 17,27, 18,32, 14,34, 10,33, 10,29, 6,27),
        ((15,23,1),), (6,25),
        (("line","dark",P(10,27, 13,28, 14,31)), ("line","mask",P(21,24, 22,28, 20,33)),
         ("line","light",P(16,28, 17,30, 16,32)), ("dot","accent",P(11,23))),
    ),
    "south": View(
        P(14,22, 17,18, 26,17, 31,19, 35,23, 36,30, 35,36, 31,39, 29,37, 26,39, 24,37, 20,39, 17,37, 13,38, 12,33),
        P(15,23, 18,20, 25,18, 30,21, 31,24, 25,23, 20,24, 17,27, 16,33, 14,35),
        P(15,30, 23,28, 31,30, 31,34, 29,37, 27,36, 25,38, 22,36, 19,38, 16,36, 14,33),
        P(12,21, 16,16, 21,14, 27,14, 33,17, 36,21, 37,26, 35,30, 35,35, 32,34, 29,37, 26,36, 24,38, 21,36, 18,37, 16,34, 12,35, 13,31, 11,28),
        P(13,23, 16,19, 21,16, 26,16, 31,18, 34,22, 33,25, 31,22, 29,23, 27,21, 24,25, 22,22, 21,24, 19,21, 17,24, 15,26, 13,25),
        (P(14,22, 11,17, 10,9, 12,8, 16,10, 20,17, 19,21),
         P(29,17, 33,10, 37,8, 39,9, 38,17, 34,22, 31,21)),
        P(27,20, 27,16, 30,12, 34,10, 37,10, 37,12, 34,14, 33,18, 31,21),
        ((15,33,1),(33,33,1),(19,36,2),(29,36,2)),
        P(17,28, 20,26, 24,27, 28,26, 31,28, 32,32, 29,35, 26,34, 24,37, 21,34, 18,35, 16,32),
        ((18,25,1),(29,25,1)), (23,29),
        (("line","dark",P(17,29, 15,32, 16,34)), ("line","dark",P(31,29, 33,32, 32,34)),
         ("line","mask",P(24,30, 24,32, 22,34)), ("line","mask",P(24,32, 26,34)),
         ("dot","accent",P(19,23, 27,23))),
    ),
    "north": View(
        P(12,27, 16,23, 22,21, 29,22, 34,25, 36,29, 36,35, 34,38, 30,39, 28,37, 25,39, 23,37, 20,39, 17,37, 13,38, 12,34),
        P(13,29, 17,25, 22,23, 29,24, 33,26, 34,31, 31,27, 28,28, 27,33, 25,36, 26,29, 23,26, 20,28, 19,34, 16,36, 17,31, 16,30, 13,34),
        P(14,34, 16,33, 17,36, 20,37, 19,38, 16,36, 14,37),
        P(13,19, 17,15, 21,13, 27,13, 32,15, 36,19, 37,24, 35,27, 35,31, 31,29, 28,32, 24,30, 20,32, 18,30, 14,31, 14,27, 12,24),
        P(14,19, 18,16, 21,14, 28,14, 32,17, 34,22, 31,20, 29,21, 25,17, 21,18, 19,25, 17,26, 18,21, 16,21, 14,24),
        (P(14,22, 11,17, 10,10, 12,8, 16,10, 20,16, 18,21),
         P(29,17, 33,10, 37,8, 38,10, 38,16, 34,22, 31,22)),
        P(22,36, 20,33, 22,28, 25,26, 30,24, 33,24, 35,26, 33,29, 30,29, 28,33, 26,36),
        ((13,31,1),(35,31,1),(17,36,2),(31,36,2)),
        marks=(("line","dark",P(23,19, 24,24, 22,28)), ("line","dark",P(28,21, 29,26, 28,28))),
    ),
}


FRENCH_BULLDOG = {
    "west": View(
        P(15,25, 19,22, 29,21, 35,23, 39,27, 39,32, 36,36, 30,38, 19,37, 15,34),
        P(16,26, 20,23, 28,22, 34,24, 36,27, 34,28, 31,26, 27,26, 23,28, 18,29),
        P(16,28, 21,27, 25,30, 25,33, 23,36, 20,36, 16,34),
        P(7,20, 10,17, 16,16, 23,16, 27,20, 29,24, 28,29, 24,34, 18,36, 10,34, 7,31, 5,28, 5,23),
        P(7,22, 10,18, 18,17, 23,18, 26,21, 24,23, 21,22, 17,23, 13,22, 11,24, 8,24),
        (P(20,20, 20,11, 22,6, 25,5, 28,7, 29,11, 26,18, 24,22),
         P(10,19, 8,15, 8,8, 10,5, 13,5, 16,9, 17,14, 15,19, 13,21)),
        P(37,27, 40,24, 43,24, 45,26, 44,28, 41,28, 39,31, 37,31),
        ((18,33,2),(32,32,2),(22,36,3),(35,35,2)),
        P(6,24, 11,23, 14,24, 19,25, 21,29, 19,32, 16,34, 10,33, 7,31, 5,29, 5,26),
        ((14,22,1), (22,23,1)), (6,26),
        (("line","dark",P(9,21, 12,20, 14,20)), ("line","mid",P(8,30, 13,30, 15,29, 17,31)),
         ("line","dark",P(25,27, 24,30, 22,32)), ("dot","mid",P(11,27, 13,27))),
    ),
    "south": View(
        P(12,22, 19,18, 29,18, 35,22, 38,27, 37,34, 32,38, 15,38, 10,34, 10,27),
        P(12,25, 15,22, 20,20, 28,19, 33,22, 34,24, 30,24, 25,22, 18,23, 15,28),
        P(14,30, 19,28, 29,28, 34,31, 32,35, 29,38, 19,38, 15,36),
        P(10,20, 14,17, 19,16, 28,16, 34,17, 38,21, 39,27, 37,31, 33,35, 27,36, 20,36, 14,35, 10,31, 9,27),
        P(11,22, 15,19, 20,17, 27,17, 33,19, 36,21, 34,23, 30,22, 27,22, 24,25, 22,22, 18,22, 14,24, 11,25),
        (P(12,22, 9,17, 8,11, 9,6, 11,4, 14,4, 17,6, 19,11, 18,17, 16,21),
         P(29,17, 29,10, 31,6, 34,4, 37,4, 39,7, 40,12, 38,19, 34,22)),
        P(30,21, 33,18, 36,17, 40,19, 40,21, 36,23, 33,23),
        ((13,34,2),(36,34,2),(17,36,3),(31,36,3)),
        P(15,28, 18,26, 23,26, 25,25, 30,26, 34,28, 34,31, 31,34, 28,35, 20,35, 16,33, 14,31),
        ((17,23,1),(30,23,1)), (23,27),
        (("line","dark",P(18,20, 21,20, 23,21, 26,20, 29,20)),
         ("line","mid",P(17,30, 20,31, 23,30, 26,31, 30,31)),
         ("dot","mid",P(18,28, 29,28)), ("line","light",P(22,22, 23,24, 25,24))),
    ),
    "north": View(
        P(11,29, 16,25, 22,23, 28,23, 34,25, 38,29, 38,34, 35,38, 31,39, 17,39, 13,37, 10,34),
        P(12,30, 18,26, 22,25, 27,25, 33,27, 35,30, 31,31, 28,29, 24,30, 20,29, 16,32, 13,34),
        P(11,33, 13,33, 16,36, 19,36, 21,38, 17,38, 14,37, 12,35),
        P(10,20, 15,16, 21,15, 28,15, 35,17, 39,21, 39,25, 36,29, 30,31, 17,31, 12,28, 10,25),
        P(11,21, 15,18, 22,16, 28,16, 33,18, 36,21, 33,22, 29,20, 24,21, 20,20, 16,22, 12,24),
        (P(12,22, 9,17, 8,10, 9,6, 11,4, 14,4, 17,6, 19,11, 18,17, 16,21),
         P(30,17, 30,10, 32,6, 35,4, 38,4, 40,8, 40,13, 38,19, 35,22)),
        P(21,36, 22,32, 25,31, 28,32, 30,34, 29,36, 26,37, 25,39, 22,38),
        ((11,29,2),(37,29,2),(16,36,3),(31,36,3)),
        marks=(("line","dark",P(15,24, 19,26, 26,27, 33,25)),),
    ),
}


class Brush:
    def __init__(self, sprite, tones, y=0):
        self.art = ImageDraw.Draw(sprite)
        self.tones = tones
        self.y = y

    def color(self, key):
        return self.tones.get(key, key)

    def moved(self, coordinates, dx=0, dy=0):
        return [(x + dx, y + dy + self.y) for x, y in coordinates]

    def shape(self, coordinates, tone, *, edge=None, dx=0, dy=0):
        if coordinates:
            self.art.polygon(self.moved(coordinates, dx, dy), fill=self.color(tone), outline=edge)

    def line(self, coordinates, tone, *, dx=0, dy=0):
        self.art.line(self.moved(coordinates, dx, dy), fill=self.color(tone))

    def dot(self, coordinates, tone, *, dx=0, dy=0):
        self.art.point(self.moved(coordinates, dx, dy), fill=self.color(tone))


def shades(coat, breed, look):
    tones = {key: coat[key] for key in ("dark", "mid", "light", "accent", "mask", "ear", "spot")}
    tones["soft"] = mix(coat["mid"], coat["light"], 0.42)
    tones["belly"] = mix(coat["mid"], coat["dark"], 0.40)
    tones["earInside"] = mix(coat["ear"], "#dd9c99", 0.39 if breed != "dachshund" else 0.12)
    tones["earRim"] = mix(coat["ear"], coat["light"], 0.33)
    tones["earFold"] = mix(tones["earInside"], coat["dark"], 0.38)
    tones["earGold"] = mix(tones["earInside"], "#ffd2a6", 0.45)
    tones["muzzleRim"] = mix(tones["mask"], coat["accent"], 0.38)
    tones["face"] = mix(coat["mask"], coat["accent"], 0.50) if breed == "yorkie" else coat["mid"]
    tones["hazel"] = mix(coat["dark"], "#bb744a", 0.55)
    tones["faceSun"] = mix(tones["face"], coat["accent"], 0.64) if breed == "yorkie" else tones["soft"]
    tones["faceGlow"] = mix(tones["faceSun"], coat["accent"], 0.39)
    tones["strand"] = mix(tones["face"], coat["dark"], 0.45 if breed != "yorkie" else 0.30)
    tones["snout"] = coat["mask"] if breed in {"pug", "french-bulldog"} else coat["accent"]
    if look == "wet":
        tones = {name: mix(color, "#52617a", 0.30 if name == "accent" else 0.40) for name, color in tones.items()}
    return tones


def inset(shape, fraction):
    center_x = sum(x for x, _ in shape) / len(shape)
    center_y = sum(y for _, y in shape) / len(shape)
    return [(round(center_x + (x - center_x) * fraction), round(center_y + (y - center_y) * fraction)) for x, y in shape]


def curl(brush, breed, view, direction, wag):
    brush.shape(view.tail, "mid", edge=INK, dy=wag)
    if breed == "pug":
        if direction == "west":
            line = P(34,24, 36,20, 40,19, 43,21, 43,24, 40,26, 37,25, 37,22, 39,21, 41,22, 41,23, 39,24)
        elif direction == "north":
            line = P(22,35, 22,32, 24,29, 27,29, 29,31, 29,34, 27,36, 24,36, 24,33, 26,31, 27,32, 27,34)
        else:
            line = P(32,19, 34,16, 37,15, 39,17, 39,20, 37,21, 35,20, 35,18, 37,18)
        brush.line(line, "dark", dy=wag)
    elif len(view.tail) > 5:
        brush.shape(inset(view.tail, 0.50), "soft", dy=wag)


def paw(brush, foot, shift_x, shift_y, near):
    x, y, width = foot
    x += shift_x
    y += shift_y
    brush.shape(P(x-width,y, x+width,y, x+width,y+2, x+width+1,y+4,
                  x+width,y+5, x-width,y+5, x-width-1,y+4, x-width,y+2),
                "mid" if near else "dark", edge=INK)
    if near:
        brush.line(P(x-width,y+3, x-width,y+4, x-1,y+4), "accent")
        brush.dot(P(x+width,y+4), "dark")
        if width > 1:
            brush.dot(P(x,y+4), "dark")


def coat_fit(shape, box, look, breed):
    if look not in {"trimmed", "wet", "trimming"}:
        return shape
    x1, y1, x2, y2 = box
    center = (x1 + x2) // 2
    base = y1 + (y2 - y1) // 2
    reduction = 2 if look == "trimmed" or (breed == "yorkie" and look == "wet") else 1
    fitted = []
    for x, y in shape:
        if look == "trimming" and x < center:
            fitted.append((x, y))
            continue
        inward = min(reduction, abs(center - x))
        if x > center:
            inward = -inward
        y -= min(reduction, max(0, y - base)) if look != "wet" else 0
        fitted.append((x + inward, y))
    return fitted


def coat_fringe(brush, profile, look, breed, direction, lift):
    x0, y0, x1, y1 = profile
    center = (x0 + x1) // 2
    flank = (y0 + y1) // 2
    if look in {"overgrown", "trimming"}:
        stretch = 3 if breed in {"yorkie", "dachshund"} else 2
        brush.shape(P(x0+3,flank-2, x0,flank, x0-1,flank+2, x0+1,flank+2,
                      x0-1,flank+4, x0+1,flank+5, x0,flank+7,
                      x0+3,flank+7, x0+4,flank+8, x0+6,flank+6, x0+8,flank+1),
                    "dark", edge=INK)
        if look == "overgrown":
            brush.shape(P(center-6,y1-4, center-6,y1+1, center-3,y1,
                          center-1,y1+stretch, center+2,y1+1, center+3,y1,
                          center+6,y1+stretch, center+9,y1-1, center+10,y1-4,
                          center+8,y1-7, center-5,y1-7), "belly", edge=INK)
            brush.shape(P(x1-5,flank-5, x1-2,flank-5, x1+1,flank-3, x1,flank-1,
                          x1+1,flank+1, x1+1,flank+3, x1-1,flank+2,
                          x1-2,flank+5, x1-4,flank+4, x1-6,flank+6), "dark", edge=INK)
    if look == "wet":
        tuft = x1 - (4 if direction == "west" else 5)
        brush.shape(P(tuft-4,y1-5, tuft+2,y1-6, tuft+5,y1-4, tuft+3,y1-2,
                      tuft+1,y1-1, tuft,y1+1, tuft-1,y1-1, tuft-3,y1-2), "dark", edge=INK, dy=lift)


def coat_detail(brush, view, profile, look, breed, direction):
    outline = coat_fit(view.body, profile, look, breed)
    center_x = sum(x for x, _ in outline) // len(outline)
    center_y = sum(y for _, y in outline) // len(outline)
    if look == "overgrown":
        brush.line(P(center_x-3,center_y+2, center_x-3,center_y+5,
                     center_x-5,center_y+7), "belly")
        brush.line(P(center_x+3,center_y+1, center_x+4,center_y+3,
                     center_x+3,center_y+6, center_x+1,center_y+8), "belly")
        if direction == "west":
            brush.line(P(center_x+5,center_y-2, center_x+8,center_y,
                         center_x+8,center_y+3), "soft")
    elif look == "trimming" and direction != "south":
        brush.line(P(center_x+1,center_y-1, center_x+3,center_y-1,
                     center_x+6,center_y+1), "light")
        brush.line(P(center_x+1,center_y+1, center_x+3,center_y+1,
                     center_x+6,center_y+3), "soft")
    elif look == "trimmed":
        brush.line(P(center_x-3,center_y-2, center_x,center_y-3,
                     center_x+3,center_y-3, center_x+4,center_y-2), "light")
        brush.dot(P(center_x+5,center_y-1), "faceGlow")


def scalp(brush, view, look, breed, direction, dy):
    x1, y1 = min(x for x, _ in view.head), min(y for _, y in view.head)
    x2 = max(x for x, _ in view.head)
    width = x2 - x1
    center = (x1 + x2) // 2
    if look == "overgrown" and breed in {"chihuahua", "dachshund", "yorkie"}:
        rise = 3 if breed == "yorkie" else 2
        brush.shape(P(center-7,y1+3, center-4,y1, center-1,y1-rise,
                      center+2,y1-rise, center+1,y1-1, center+4,y1-1,
                      center+6,y1-3, center+7,y1-2, center+6,y1+1,
                      center+8,y1+3, center+7,y1+5, center+5,y1+4,
                      center+3,y1+7, center+2,y1+5, center,y1+7,
                      center-1,y1+5, center-4,y1+7, center-4,y1+5,
                      center-7,y1+6), "faceSun", edge=INK, dy=dy)
        brush.line(P(center-5,y1+4, center-3,y1+2, center,y1+1, center+2,y1+1),
                   "faceGlow", dy=dy)
        brush.line(P(center+2,y1+4, center+4,y1+2, center+6,y1+2),
                   "strand", dy=dy)
    elif look == "trimming" and breed in {"chihuahua", "dachshund", "yorkie"}:
        brush.shape(P(center-6,y1+3, center-3,y1, center,y1-1, center+2,y1-2,
                      center+1,y1+1, center+2,y1+3, center,y1+6,
                      center-1,y1+4, center-4,y1+6, center-4,y1+4),
                    "faceSun", edge=INK, dy=dy)
    else:
        brush.line(P(x1+width//4,y1+4, x1+width//4+2,y1+3,
                     x1+width//4+5,y1+3), "faceGlow", dy=dy)
        if look == "wet":
            brush.line(P(center+2,y1+3, center+5,y1+3, center+6,y1+4), "#8cb9bf", dy=dy)
            brush.dot(P(center+7,y1+5), DRIP_LIGHT, dy=dy)
    if breed == "yorkie" and direction != "north":
        brush.line(P(x2-5,y1+7, x2-4,y1+9, x2-5,y1+12), "strand", dy=dy)


def shortened_yorkie(view, direction, look):
    if look not in {"trimming", "trimmed"}:
        return view
    if look == "trimmed":
        head = {
            "west": P(7,21, 10,16, 15,14, 20,14, 25,17, 28,22, 27,28,
                      24,31, 20,32, 15,33, 11,31, 8,28, 5,27, 5,24),
            "south": P(12,21, 16,16, 21,14, 27,14, 33,17, 36,21, 37,26, 35,30,
                       32,33, 27,34, 21,35, 17,34, 13,32, 11,28),
            "north": P(13,19, 17,15, 21,13, 27,13, 32,15, 36,19, 37,24, 33,28,
                       28,29, 21,30, 16,28, 12,24),
        }[direction]
    else:
        head = ()
    cut_x = 14 if direction == "west" else 23

    def cropped(coordinates):
        return tuple((x, y - min(3, max(0, y - 28))
                      if look == "trimmed" or x >= cut_x else y) for x, y in coordinates)

    return replace(view, head=head or cropped(view.head), muzzle=cropped(view.muzzle),
                   marks=tuple((kind, tone, cropped(stroke)) for kind, tone, stroke in view.marks))


def leg_fringe(brush, view, look, breed, direction):
    if look not in {"overgrown", "trimming"} or breed not in {"pug", "yorkie", "french-bulldog"}:
        return
    length = 3 if breed == "yorkie" else 2
    for index, (x, y, _) in enumerate(view.paws[2:]):
        if look == "trimming" and index == 1:
            continue
        outer = -1 if index == 0 else 1
        if direction == "west":
            y -= 1
        fur = P(x-1*outer,y-3, x+2*outer,y-3, x+4*outer,y-1, x+3*outer,y,
                x+5*outer,y+2, x+2*outer,y+2, x+2*outer,y+length+1,
                x,y+length, x-2*outer,y+length+2, x-2*outer,y+1, x-3*outer,y)
        brush.shape(fur, "mid", edge=INK)
        brush.line(P(x-outer,y-1, x,y, x-outer,y+2), "soft")


def sideburn(brush, view, look, breed, direction, dy):
    if look not in {"trimming", "overgrown"}:
        return
    x_start = min(x for x, _ in view.head)
    x_end = max(x for x, _ in view.head)
    y_start = (max(y for _, y in view.head) if breed != "yorkie" else 37) - 10
    if direction == "north":
        return
    for x, outer in ((x_start+2, -1), (x_end-2, 1)):
        if look == "trimming" and outer == (1 if direction != "west" else -1):
            continue
        if direction == "west" and outer < 0:
            x += 3
            y = y_start + 2
        else:
            y = y_start
        taper = 4 if breed == "yorkie" else 2
        brush.shape(P(x-3*outer,y, x+outer,y-2, x+3*outer,y,
                      x+3*outer,y+2, x+5*outer,y+3, x+2*outer,y+4,
                      x+3*outer,y+6, x+outer,y+6, x,y+6+taper,
                      x-2*outer,y+7, x-3*outer,y+6, x-3*outer,y+3),
                    "face", edge=INK, dy=dy)
        brush.line(P(x-outer,y+1, x+outer,y+2, x+outer,y+4,
                     x,y+5+taper), "faceSun", dy=dy)


def spots(brush, breed, direction, pattern, dy=0):
    if breed == "french-bulldog":
        lobe, gleam = {
            "west": (P(27,23, 30,23, 34,25, 35,27, 34,30, 32,31, 29,30, 28,27, 25,27, 25,25),
                     P(29,24, 32,25, 33,27)),
            "south": (P(28,20, 31,20, 34,22, 35,24, 33,25, 30,24, 27,23),
                      P(29,21, 32,22)),
            "north": (P(22,27, 26,26, 30,27, 33,29, 33,32, 31,34, 28,34, 26,32, 22,32, 20,30),
                      P(24,28, 27,27, 30,28)),
        }[direction]
        brush.shape(lobe, "spot", dy=dy)
        brush.line(gleam, "earRim", dy=dy)
    elif breed == "dachshund" and pattern == "dapple":
        flecks = {
            "west": (P(25,28, 34,31, 36,26, 37,32, 25,31), (28,29), (34,33)),
            "south": (P(19,17, 24,15, 26,18, 29,16), (22,18), (28,20)),
            "north": (P(21,25, 25,23, 28,25, 29,27, 19,31), (22,28), (30,30)),
        }[direction]
        brush.dot(flecks[0], "spot", dy=dy)
        for x, y in flecks[1:]:
            brush.shape(P(x-2,y-1, x+1,y-1, x+1,y, x+3,y, x+3,y+2,
                          x+1,y+3, x-1,y+2, x-1,y+1, x-2,y+1), "spot", dy=dy)
            brush.line(P(x-1,y, x,y-1, x+1,y), "light", dy=dy)
    elif breed == "yorkie":
        strokes = {
            "west": (P(24,28, 24,32, 23,35), P(32,28, 32,32, 31,34), P(34,29, 35,33)),
            "south": (P(15,27, 13,30, 13,32), P(32,28, 34,31, 34,34)),
            "north": (P(21,27, 20,32, 19,35), P(31,29, 32,33, 31,36), P(28,31, 28,34)),
        }[direction]
        for stroke in strokes:
            brush.line(stroke, "dark", dy=dy)


def ears(brush, view, breed, look, wobble, *, near=False):
    for index, shape in enumerate(view.ears):
        down = wobble if index % 2 == 0 else -wobble
        if look == "wet" and breed in {"dachshund", "pug", "yorkie"}:
            shape = [(x, y + int(y > 20)) for x, y in shape]
        if look == "trimmed" and breed == "dachshund":
            shape = [(x, y - min(3, max(0, y - 20))) for x, y in shape]
        if look == "trimming" and breed == "dachshund" and index == 1:
            shape = [(x, y - min(3, max(0, y - 20))) for x, y in shape]
        interior = inset(shape, 0.60 if breed != "pug" else 0.55)
        rim = inset(shape, 0.79)
        if near:
            brush.shape(shape, "ear", edge=INK, dy=down)
        else:
            brush.shape(shape, "face", edge=INK, dy=down)
        brush.shape(rim, "earRim", dy=down)
        brush.shape(interior, "earInside", dy=down)
        if breed in {"chihuahua", "french-bulldog"}:
            x, y = min(interior, key=lambda point: point[1])
            lower_x, lower_y = max(interior, key=lambda point: point[1])
            hinge_x = (x + lower_x) // 2
            hinge_y = (y + lower_y) // 2
            brush.line(P(x,y+1, hinge_x,hinge_y-1, hinge_x,hinge_y+1), "earGold", dy=down)
            if breed == "french-bulldog":
                brush.line(P(hinge_x+3,hinge_y, hinge_x+2,hinge_y+2,
                             lower_x+1,lower_y), "earFold", dy=down)
            if breed == "chihuahua" and (look == "overgrown" or (look == "trimming" and index == 0)):
                outside = -1 if x < 22 else 1
                brush.shape(P(lower_x,lower_y-3, lower_x+2*outside,lower_y-3,
                              lower_x+5*outside,lower_y-1, lower_x+3*outside,lower_y,
                              lower_x+5*outside,lower_y+2, lower_x+2*outside,lower_y+2,
                              lower_x+outside,lower_y+4, lower_x,lower_y+2),
                            "faceSun", edge=INK, dy=down)
        if breed == "dachshund" and (look == "overgrown" or (look == "trimming" and index == 0)):
            x, y = max(shape, key=lambda point: point[1])
            x_side = -1 if x < 23 else 1
            brush.shape(P(x-2*x_side,y-3, x+x_side,y-4, x+3*x_side,y-2,
                          x+4*x_side,y, x+2*x_side,y, x+3*x_side,y+2,
                          x+x_side,y+1, x,y+3, x-x_side,y+1, x-2*x_side,y+1),
                        "ear", edge=INK, dy=down)
        if breed == "yorkie" and look in {"overgrown", "trimming"}:
            x, y = min(shape, key=lambda point: point[1])
            brush.shape(P(x,y, x-1,y-2, x+2,y-1, x+3,y+3, x+1,y+3), "face", edge=INK, dy=down)


def faces(brush, view, breed, look, blink, shock, head_y, pattern):
    if breed in {"pug", "french-bulldog"}:
        brush.shape(view.muzzle, "muzzleRim", dy=head_y - 1)
    brush.shape(view.muzzle, "snout", dy=head_y)
    for kind, color, geometry in view.marks:
        mark = brush.line if kind == "line" else brush.dot
        mark(geometry, color, dy=head_y)
    for x, y, size in view.eyes:
        if blink:
            brush.line(P(x-1,y, x,y+1, x+size,y), EYE, dy=head_y)
            continue
        if size == 2:
            brush.shape(P(x-1,y-1, x+1,y-1, x+2,y, x+2,y+2, x+1,y+3,
                          x,y+3, x-1,y+2), EYE, dy=head_y)
            brush.dot(P(x+1,y+2), "hazel", dy=head_y)
            brush.dot(P(x,y), GLEAM, dy=head_y)
            if breed == "pug":
                brush.dot(P(x-1,y-1), "earGold", dy=head_y)
                if pattern == "dark-fawn":
                    brush.line(P(x-2,y+1, x-2,y+2, x-1,y+3), "muzzleRim", dy=head_y)
                    brush.dot(P(x+1,y+1), "earGold", dy=head_y)
        else:
            brush.shape(P(x,y-1, x+1,y-1, x+1,y+1, x,y+2, x-1,y+1, x-1,y), EYE, dy=head_y)
            brush.dot(P(x,y), GLEAM, dy=head_y)
            if breed == "french-bulldog":
                brush.dot(P(x-1,y-1, x+1,y+2), "earGold", dy=head_y)
            if shock:
                brush.dot(P(x+1,y+1), "#d69b73", dy=head_y)
        if breed in {"chihuahua", "yorkie"}:
            brush.dot(P(x-2,y+3, x-1,y+3), "faceGlow", dy=head_y)
    if view.nose:
        x, y = view.nose
        brush.shape(P(x-1,y, x,y-1, x+2,y-1, x+3,y, x+2,y+1, x+1,y+2, x,y+1), EYE, dy=head_y)
        brush.dot(P(x+1,y-1), "earRim", dy=head_y)
        if shock and len(view.eyes) == 2:
            brush.shape(P(x,y+4, x+1,y+3, x+2,y+4, x+2,y+5, x,y+5), EYE, dy=head_y)
    if breed == "yorkie" and look == "trimmed" and view.nose:
        x, _ = view.nose
        y = min(y for _, y in view.head) + 3
        brush.line(P(x+7,y, x+8,y+1, x+7,y+2), GLEAM, dy=head_y)


def effects(brush, view, look, motion, frame, direction):
    if look == "wet":
        x, y = min(view.body, key=lambda point: (point[1], point[0]))
        brush.line(P(x-2,y+3, x,y+2, x+2,y+2), "#8cb9bf")
        brush.dot(P(x+4,y+3), DRIP_LIGHT)
        low = max(y for _, y in view.body)
        wide = max(x for x, _ in view.body)
        if frame % 2 == 0:
            brush.shape(P(wide+1,low-4, wide+2,low-2, wide+2,low-1,
                          wide+1,low, wide,low-1, wide,low-2), DRIP)
            brush.dot(P(wide+1,low-2), DRIP_LIGHT)
        else:
            brush.dot(P(wide+1,low-2, wide+1,low, wide,low+1), "#70a7bf")
    elif look == "trimming":
        x, y = max(view.body, key=lambda point: (point[1], point[0]))
        brush.line(P(x-1,y-5, x+1,y-6, x+2,y-7), "light")
        if frame in {1, 2}:
            brush.dot(P(x+3,y-3, x+4,y-4, x+5,y-2), "earRim")
    if motion == "reaction" and frame in {1, 2}:
        side = -1 if direction == "west" else 1
        x = min(x for x, _ in view.head) + 1 if side == -1 else max(x for x, _ in view.head) + 3
        y = min(y for _, y in view.head) - 3 - frame
        x = min(44, max(3, x))
        brush.line(P(x,y-1, x,y+1), "#d49763")
        brush.line(P(x-1,y, x+1,y), "#f6c882")
        brush.dot(P(x+2*side,y+3, x-side,y+4), "#d49763")


def draw_companion(breed, views, image, coat, direction, look, motion, frame):
    mirror = direction == "east"
    if mirror:
        direction = "west"
        sprite = Image.new("RGBA", image.size)
    else:
        sprite = image
    view = views[direction]
    if breed == "yorkie":
        view = shortened_yorkie(view, direction, look)
    walking = motion == "walk"
    shock = motion == "reaction" and frame in {1, 2}
    lean = (0, -1, 0, 1)[frame] if motion != "reaction" else (0, -2, 1, 0)[frame]
    wag = ((0, 1, 0, -1) if not shock else (0, 2, -1, 0))[frame]
    ear_wobble = ((0, -1, 0, 1) if motion != "idle" else (0, 0, -1, 0))[frame]
    brush = Brush(sprite, shades(coat, breed, look), lean)
    x_coordinates, y_coordinates = zip(*view.body)
    profile = (min(x_coordinates), min(y_coordinates), max(x_coordinates), max(y_coordinates))
    head_y = int(shock and frame == 2)
    if direction != "north":
        curl(brush, breed, view, direction, wag)
    stride = (1, 2, -1, -2)[frame] if walking else 0
    for index, foot in enumerate(view.paws):
        differential = stride if index in {0, 3} else -stride
        shift_x = differential if direction == "west" else 0
        shift_y = -max(0, differential) if direction != "west" else -int(differential == 2)
        paw(brush, foot, shift_x, shift_y - lean, index >= 2)
    if direction == "north":
        ears(brush, view, breed, look, ear_wobble)
        brush.shape(view.head, "face", edge=INK, dy=head_y)
        brush.shape(view.crown, "faceSun", dy=head_y)
        scalp(brush, view, look, breed, direction, head_y)
        for kind, tone, stroke in view.marks:
            if kind == "line":
                brush.line(stroke, tone, dy=head_y)
    hem = -int(shock and frame == 1)
    coat_fringe(brush, profile, look, breed, direction, hem)
    brush.shape(coat_fit(view.body, profile, look, breed), "mid", edge=INK)
    brush.shape(coat_fit(view.chest, profile, look, breed), "belly")
    brush.shape(coat_fit(view.backlight, profile, look, breed), "soft")
    spots(brush, breed, direction, coat["pattern"])
    coat_detail(brush, view, profile, look, breed, direction)
    leg_fringe(brush, view, look, breed, direction)
    if direction != "north":
        if not (direction == "west" and breed in {"dachshund", "pug"}):
            ears(brush, view, breed, look, ear_wobble)
        brush.shape(view.head, "face", edge=INK, dy=head_y)
        brush.shape(view.crown, "faceSun", dy=head_y)
        scalp(brush, view, look, breed, direction, head_y)
        if breed in {"pug", "yorkie", "french-bulldog"}:
            sideburn(brush, view, look, breed, direction, head_y)
        elif look in {"overgrown", "trimming"}:
            x, y = max(view.head, key=lambda point: point[0])
            if look == "overgrown":
                brush.shape(P(x-4,y-1, x-1,y-2, x+1,y, x,y+2, x+1,y+3, x-1,y+3,
                              x-2,y+6, x-4,y+4, x-6,y+5, x-6,y+3), "face", edge=INK, dy=head_y)
                brush.line(P(x-6,y+2, x-3,y, x-1,y), "faceSun", dy=head_y)
            else:
                brush.line(P(x-6,y+2, x-3,y+1, x-2,y), "faceSun", dy=head_y)
        if direction == "west" and breed in {"dachshund", "pug"}:
            ears(brush, view, breed, look, ear_wobble, near=True)
        faces(brush, view, breed, look, motion == "idle" and frame == 3,
              shock, head_y, coat["pattern"])
    else:
        curl(brush, breed, view, direction, wag)
    effects(brush, view, look, motion, frame, direction)
    if mirror:
        image.paste(sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT))


def dog(identifier, name, description, views, palettes):
    return {
        "id": identifier,
        "name": name,
        "description": description,
        "palettes": palettes,
        "draw": partial(draw_companion, identifier, views),
    }


DOGS = [
    dog("chihuahua", "Čivava", "Velké špičaté uši, kulatá hlava a drobné tlapky.", CHIHUAHUA, [
        palette("Jantarová", "#b27a63", "#dba780", "#f2c699", "#ffe1b6", ear="#b9816d"),
        palette("Černá s pálením", "#51414a", "#685055", "#a27a6a", "#dba077", ear="#684b59"),
        palette("Krémová", "#c3987e", "#e4c3a1", "#f5daba", "#ffeacb", ear="#c88f88"),
    ]),
    dog("pug", "Mops", "Kulatý čumák s vráskami, přehnutá ouška a stočený ocásek.", PUG, [
        palette("Plavý", "#bb896c", "#d7aa80", "#ecc8a0", "#f9dfb7", mask="#775550", ear="#7e5a56"),
        palette("Stříbrný", "#91868d", "#b2a6a7", "#d0c2b9", "#ecddd0", mask="#655264", ear="#735d6b"),
        palette("Tmavě hnědý", "#674953", "#866263", "#b4887b", "#d8af98",
                mask="#593e49", ear="#70535b", pattern="dark-fawn"),
    ]),
    dog("dachshund", "Jezevčík", "Dlouhá záda, nízké nohy a měkké splývavé uši.", DACHSHUND, [
        palette("Měděný", "#9e6255", "#bd7857", "#df9c69", "#edaf80", ear="#a46551", spot="#c27f60"),
        palette("Černý s pálením", "#51404c", "#69515b", "#937172", "#d7a071", ear="#654b55", spot="#6b535e"),
        palette("Šedý mramor", "#89727a", "#ad9198", "#c9aaa7", "#e8bca0",
                ear="#786477", spot="#72576b", pattern="dapple"),
    ]),
    dog("yorkie", "Jorkšírský teriér", "Hedvábná ofina, špičaté uši a třásně až k tlapkám.", YORKIE, [
        palette("Ocelový se zlatou", "#716272", "#947d87", "#b5a0a0", "#edbd85", mask="#be8a65", ear="#bd8e79"),
        palette("Zlatoplavý", "#a47364", "#bc8a70", "#d6ad89", "#ebc698", mask="#b47d59", ear="#b58475"),
        palette("Černý se zlatou", "#63505d", "#7b626b", "#9c8385", "#e3ae77", mask="#a97962", ear="#ab7d72"),
    ]),
    dog("french-bulldog", "Francouzský buldoček", "Netopýří uši, široká hruď a hranaté tváře.", FRENCH_BULLDOG, [
        palette("Karamelový", "#ac7866", "#d09c7a", "#e6b998", "#f7d4a9", mask="#775359", ear="#b67c7a", spot="#be886e"),
        palette("Modrobílý strakáč", "#b2968b", "#e3c9b5", "#f4dec9", "#ffe8cf", mask="#887481", ear="#a88494", spot="#927986"),
        palette("Čokoládový", "#704e50", "#926465", "#bd8e85", "#e1b394", mask="#6b4a55", ear="#97666c", spot="#755355"),
    ]),
]
