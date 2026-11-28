"""Paint the drying workstation close-up on the 144 by 96 care grid."""

from build_stations import (
    BRASS,
    BRASS_DARK,
    ESPRESSO,
    GLAZE,
    GLINT,
    GOLD,
    INK,
    IVORY,
    MINT,
    ROOT,
    TEAL,
    TEAL_LIGHT,
    TEAL_SHADE,
    Pixel,
)


WALL = "#ebd8ba"
WALL_LIGHT = "#f3e3c8"
TILE = "#e4cdae"
TILE_JOINT = "#dbc1a1"
WOOD = "#d7ac8e"
WOOD_LIGHT = "#e3bb97"
WOOD_JOINT = "#bc9078"
WOOD_SHADOW = "#c49b83"
MAT_DARK = "#6e8e88"
MAT = "#87a49a"
TURBINE_LIGHT = "#77988f"
TURBINE_DARK = "#384c58"
FELT = "#c4857c"
FELT_SHADE = "#a66a6e"


def studio(p):
    p.box((0, 0, 143, 95), WALL)
    p.fill(((0, 0), (79, 0), (102, 23), (0, 23)), WALL_LIGHT)
    p.fill(((121, 0), (143, 0), (143, 42), (133, 34)), "#e4cdb0")
    p.box((0, 21, 143, 43), TILE)
    p.box((0, 21, 143, 22), "#f1dfc4")
    for x in (8, 44, 80, 116):
        p.line(((x, 23), (x, 33)), TILE_JOINT)
    p.line(((0, 33), (143, 33)), TILE_JOINT)
    for x in (23, 59, 95, 131):
        p.line(((x, 34), (x, 42)), TILE_JOINT)
    p.dots(((38, 29), (42, 30), (92, 26), (99, 35), (6, 35), (138, 24)), "#e9d4b8")

    p.box((0, 43, 143, 95), WOOD)
    p.box((0, 43, 143, 45), WOOD_JOINT)
    p.line(((0, 43), (143, 43)), "#b18573")
    p.line(((0, 44), (143, 44)), "#e6c4a5")
    p.box((0, 46, 143, 54), "#dcb395")
    p.box((0, 68, 143, 80), "#d1a689")
    for y, seams in ((54, (16, 55, 97, 136)), (67, (36, 79, 119)), (80, (4, 50, 96, 141)), (93, (25, 74, 125))):
        p.line(((0, y), (143, y)), WOOD_JOINT)
        p.line(((0, y + 1), (143, y + 1)), WOOD_LIGHT)
        for x in seams:
            p.line(((x, y - 7), (x - 2, y)), WOOD_JOINT)
    for x, y, length in ((7, 50, 8), (124, 49, 10), (2, 72, 13), (128, 73, 9),
                         (13, 88, 10), (49, 90, 7), (87, 88, 9), (116, 85, 16)):
        p.line(((x, y), (x + length, y)), "#e0b795")
        p.dots(((x + 2, y + 1), (x + length - 2, y - 1)), WOOD_SHADOW)
    p.fill(((13, 81), (38, 77), (99, 76), (131, 81), (130, 84),
            (117, 89), (31, 89), (18, 86)), WOOD_SHADOW)


def linen_rail(p):
    p.shape(((10, 24), (44, 24), (44, 28), (11, 29), (8, 27)), BRASS_DARK)
    p.line(((11, 25), (42, 25)), GOLD)
    p.line(((12, 28), (10, 31)), ESPRESSO)
    p.line(((42, 28), (43, 32)), ESPRESSO)

    # Folded terry cloths share the brush and warm knit colors of the salon.
    p.shape(((12, 23), (25, 23), (27, 26), (27, 36), (25, 39), (14, 39),
             (14, 36), (11, 35), (11, 26)), FELT_SHADE)
    p.fill(((13, 24), (22, 24), (24, 27), (24, 36), (15, 37), (15, 34),
            (12, 34), (12, 27)), FELT)
    p.line(((14, 25), (19, 25), (21, 26), (21, 34)), "#dfa491")
    p.line(((16, 35), (23, 35)), "#f1c2a7")
    p.line(((16, 37), (23, 37)), "#cc9286")
    p.shape(((31, 22), (38, 22), (41, 25), (42, 34), (40, 36), (32, 37),
             (29, 35), (29, 25)), TEAL_SHADE)
    p.fill(((31, 24), (37, 24), (39, 28), (39, 34), (32, 35), (30, 33),
            (30, 26)), TEAL_LIGHT)
    p.line(((32, 26), (36, 26), (37, 28), (37, 32)), MINT)
    p.line(((32, 33), (36, 33)), "#d6e2c6")


def turbine(p):
    # A low outlet and bundled connection feed the turbine from its side.
    p.box((124, 8, 134, 17), GLAZE, ESPRESSO)
    p.line(((125, 9), (132, 9)), IVORY)
    p.box((127, 11, 131, 14), WOOD_SHADOW)
    p.dots(((128, 12), (130, 12)), ESPRESSO)
    p.line(((130, 13), (132, 16), (136, 17), (138, 21), (138, 38),
            (136, 48), (132, 54), (131, 56)), INK, 3)
    p.line(((131, 14), (133, 17), (136, 18), (137, 22), (137, 37),
            (135, 46), (132, 51)), ESPRESSO)

    p.shape(((116, 44), (134, 42), (136, 73), (133, 78), (122, 81),
             (112, 78), (108, 73), (109, 55)), TURBINE_DARK)
    p.fill(((111, 55), (120, 49), (123, 75), (120, 78), (114, 77),
            (109, 73)), TEAL_SHADE)
    p.line(((114, 61), (114, 71), (117, 74)), TEAL)
    p.line(((133, 55), (134, 71), (131, 75)), TEAL)

    # Case, side seam, and a recessed vent with brass louvers.
    p.shape(((105, 23), (111, 18), (126, 18), (132, 21), (135, 27),
             (135, 49), (132, 55), (128, 58), (109, 58), (103, 54),
             (100, 48), (100, 32)), TEAL_SHADE)
    p.fill(((103, 31), (108, 23), (114, 20), (126, 20), (130, 23),
            (132, 27), (132, 42), (129, 48), (125, 50), (109, 50),
            (104, 47), (102, 42)), TEAL)
    p.fill(((130, 25), (134, 27), (134, 49), (130, 54), (127, 55),
            (129, 48), (131, 40)), TURBINE_DARK)
    p.line(((104, 28), (108, 23), (113, 20), (125, 20), (129, 22)), TURBINE_LIGHT)
    p.line(((105, 51), (108, 54), (125, 54)), MAT_DARK)
    p.shape(((110, 26), (126, 26), (129, 29), (129, 41), (126, 44),
             (110, 44), (107, 41), (107, 30)), ESPRESSO)
    p.box((111, 29, 125, 41), TURBINE_DARK)
    p.line(((110, 27), (126, 27)), BRASS_DARK)
    for y in (31, 34, 37, 40):
        p.line(((111, y), (125, y)), BRASS)
        p.line(((113, y), (123, y)), "#deb37a")
        p.dots(((110, y + 1), (126, y + 1)), BRASS_DARK)
    p.dots(((109, 29), (127, 29), (109, 42), (127, 42)), GOLD)

    p.shape(((113, 47), (127, 47), (129, 50), (127, 53), (113, 53),
             (111, 51), (111, 48)), TURBINE_DARK)
    p.shape(((113, 48), (116, 47), (118, 48), (118, 51), (116, 52),
             (113, 51)), BRASS)
    p.dots(((114, 49), (123, 49)), GLINT)
    p.dots(((121, 50), (126, 50)), TEAL_LIGHT)

    # A fixed brass air port remains outside the dog and cursor target area.
    p.shape(((103, 33), (106, 34), (107, 37), (105, 40), (101, 41),
             (98, 43), (95, 42), (95, 38), (97, 36)), BRASS_DARK)
    p.fill(((96, 38), (100, 36), (104, 35), (105, 36), (103, 38),
            (100, 38), (97, 40), (96, 40)), GOLD)
    p.line(((96, 40), (96, 41), (98, 42)), ESPRESSO)


def drying_deck(p):
    for x, far in ((29, False), (108, True)):
        p.shape(((x - 1, 74), (x + 7, 73), (x + 7, 82), (x + 5, 86),
                 (x - 1, 86), (x - 3, 84), (x - 3, 79)), TURBINE_DARK)
        p.line(((x - 1, 80), (x - 1, 83), (x + 1, 84)), TEAL if far else TEAL_LIGHT)

    p.shape(((23, 61), (117, 61), (123, 65), (123, 73), (120, 79),
             (115, 83), (30, 83), (24, 80), (20, 75), (20, 66)), TEAL_SHADE)
    p.fill(((22, 70), (27, 74), (117, 73), (121, 70), (121, 75),
            (116, 80), (30, 81), (25, 78)), TEAL)
    p.line(((30, 81), (114, 81), (117, 79)), TURBINE_DARK)

    p.shape(((23, 54), (33, 47), (42, 45), (105, 45), (112, 47), (120, 52),
             (125, 59), (125, 65), (121, 71), (114, 74), (29, 74),
             (22, 71), (18, 67), (18, 60)), MAT_DARK)
    p.fill(((22, 58), (33, 49), (42, 47), (104, 47), (111, 49), (119, 54),
            (123, 59), (123, 65), (120, 69), (114, 72), (30, 72), (23, 69),
            (20, 65), (20, 61)), MAT)
    p.line(((21, 61), (24, 55), (34, 48), (42, 46), (101, 46)), MINT)
    p.line(((103, 46), (111, 48), (119, 53), (122, 57)), TEAL_LIGHT)
    p.line(((23, 70), (29, 73), (113, 73), (120, 70)), TEAL_LIGHT)

    # Rubber channels narrow with the angle of the table.
    for y, xmin, xmax in ((50, 36, 106), (54, 29, 115), (58, 24, 119),
                          (62, 24, 119), (66, 26, 117), (70, 31, 112)):
        p.line(((xmin, y), (xmax, y)), "#78968c")
        for x in range(xmin + 4, xmax - 3, 8):
            p.dots(((x, y + 1), (x + 1, y + 1)), "#91ab9d")
    p.shape(((55, 76), (88, 76), (90, 78), (89, 80), (55, 80), (53, 78)), BRASS_DARK)
    p.line(((56, 77), (86, 77)), GOLD)
    p.dots(((56, 78), (87, 78), (29, 76), (114, 76)), GLINT)


def main():
    scene = Pixel((144, 96))
    studio(scene)
    linen_rail(scene)
    turbine(scene)
    drying_deck(scene)
    destination = ROOT / "assets/salon/closeups/dry.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    scene.image.save(destination, optimize=True)


if __name__ == "__main__":
    main()
