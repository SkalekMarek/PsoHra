"""Draw the bath close-up and front rim at the game's native resolution."""

from pathlib import Path

from PIL import Image, ImageDraw


SIZE = (144, 96)
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "salon" / "closeups"
INK = "#513648"
IVORY = "#fff0d7"
GLAZE = "#e7ccb6"
GLAZE_SHADOW = "#bd9b91"
CARAMEL = "#a86f56"
BRASS_DARK = "#966050"
BRASS = "#cd925e"
GOLD = "#efbb76"
GOLD_LIGHT = "#ffe5ac"
TEAL_DARK = "#45616c"
TEAL = "#709797"
TEAL_LIGHT = "#a7c5b8"
WATER_DARK = "#52869b"
WATER = "#83b5bb"
WATER_LIGHT = "#b0d1cc"


def shape(draw, points, fill, edge=INK):
    draw.polygon(points, fill=fill, outline=edge)


def line(draw, points, fill):
    draw.line(points, fill=fill)


def environment(draw):
    draw.rectangle((0, 0, 143, 48), fill="#d3b2a2")
    ceiling = ("#e2c2ac", "#e9cbb1", "#f0d3b7")
    for y, shift in ((5, 5), (17, 15), (29, 5)):
        for column, x in enumerate(range(-shift, 144, 19)):
            tone = ceiling[(column * 2 + y) % len(ceiling)]
            draw.rectangle((x+1, y+1, x+18, y+11), fill=tone)
            line(draw, [(x+2,y+10),(x+2,y+2),(x+17,y+2)], "#f6dbc0")
            line(draw, [(x+4,y+10),(x+16,y+10),(x+17,y+9)], "#ddbaa6")
    draw.rectangle((0, 0, 143, 4), fill="#d4a78c")
    line(draw, [(0,1),(143,1)], "#ebc39d")
    line(draw, [(0,4),(143,4)], "#ab7d6c")
    draw.rectangle((0, 35, 143, 44), fill="#b99787")
    draw.rectangle((0, 36, 143, 39), fill="#a9aea0")
    line(draw, [(0,36),(143,36)], "#ced1b2")
    line(draw, [(0,39),(143,39)], "#838f8a")
    line(draw, [(0,42),(143,42)], "#efd3ad")
    draw.rectangle((0, 45, 143, 95), fill="#e2b78f")
    for y, divs in ((53,(20,88,131)), (65,(48,115)), (77,(22,82,134)), (89,(49,113))):
        line(draw, [(0,y-1),(143,y-1)], "#ebc39a")
        line(draw, [(0,y),(143,y)], "#cf9d7d")
        for x in divs:
            line(draw, [(x,y),(x-1,min(y+11,95))], "#cf9d7d")
            line(draw, [(x+1,y+1),(x,min(y+11,95))], "#ebc39a")
    for x, y, length in ((3,49,15),(129,57,9),(8,60,14),(1,71,14),(131,71,12),
                          (5,85,14),(18,91,13),(77,93,19),(120,83,15),(129,92,11)):
        line(draw, [(x,y),(x+length,y)], "#d9aa83")
        line(draw, [(x+3,y+1),(x+length-1,y+1)], "#edc49a")
    shape(draw, [(18,80),(40,77),(103,77),(123,81),(128,86),(123,91),
                 (111,93),(29,93),(15,89),(13,85)], "#c28e74", None)
    shape(draw, [(24,82),(41,79),(104,80),(120,83),(124,87),(119,90),
                 (108,91),(27,91),(18,88),(19,84)], "#ab796d", None)


def shelf(draw):
    shape(draw, [(7,26),(48,26),(51,28),(50,31),(8,31),(5,29)], "#b78068")
    line(draw, [(8,27),(47,27),(49,28)], GOLD_LIGHT)
    shape(draw, [(11,31),(17,31),(17,34),(13,34)], CARAMEL)
    shape(draw, [(41,31),(46,31),(45,34),(41,34)], CARAMEL)
    shape(draw, [(11,16),(14,14),(14,10),(21,10),(21,14),(24,16),(24,25),
                 (22,27),(13,27),(11,24)], "#8ba6a0")
    shape(draw, [(15,18),(20,18),(22,20),(22,24),(20,25),(14,25),(13,23),(13,20)], IVORY, None)
    line(draw, [(13,16),(13,17),(14,17)], "#c0d0b4")
    shape(draw, [(14,10),(14,8),(17,7),(23,7),(25,9),(25,10),
                 (22,10),(21,9),(17,9),(17,10)], BRASS)
    line(draw, [(16,8),(22,8)], GOLD_LIGHT)
    draw.point([(16,21),(18,20),(20,21)], fill=CARAMEL)
    line(draw, [(17,23),(19,23),(19,22),(18,22)], CARAMEL)
    shape(draw, [(29,17),(35,17),(37,19),(37,25),(35,27),(29,27),(27,25),(27,20)], "#d5917d")
    draw.rectangle((29,19,34,22), fill="#edb091")
    draw.rectangle((28,15,36,17), fill=GLAZE, outline=INK)
    line(draw, [(29,16),(35,16)], IVORY)
    shape(draw, [(40,21),(47,21),(48,23),(47,26),(40,26),(39,24)], TEAL)
    line(draw, [(41,22),(46,22)], TEAL_LIGHT)


def fixtures(draw):
    # A porcelain-backed valve and arched brass swan neck match the floor sprite.
    shape(draw, [(103,29),(106,25),(112,24),(119,27),(121,32),(118,36),
                 (106,36),(103,34)], GLAZE_SHADOW)
    shape(draw, [(105,29),(109,26),(116,26),(119,29),(119,33),(115,35),
                 (108,35),(104,33)], GLAZE)
    line(draw, [(106,29),(109,27),(116,27),(118,29)], IVORY)
    shape(draw, [(109,39),(109,23),(110,17),(113,12),(118,9),(125,9),
                 (130,12),(131,16),(130,20),(126,21),(124,19),(125,16),
                 (123,14),(119,14),(117,16),(115,20),(115,39)], BRASS)
    shape(draw, [(110,25),(111,18),(114,13),(118,11),(124,10),(128,12),
                 (129,15),(127,16),(125,14),(122,13),(118,13),(115,16),(113,20),(113,38),(110,39)],
          GOLD, None)
    line(draw, [(111,22),(112,17),(116,12),(121,11),(124,11)], GOLD_LIGHT)
    line(draw, [(114,24),(114,37),(113,39)], BRASS_DARK)
    shape(draw, [(123,18),(126,16),(131,17),(134,20),(134,23),(132,26),
                 (128,27),(125,26),(122,23)], BRASS_DARK)
    shape(draw, [(124,19),(127,17),(130,18),(133,20),(132,22),(129,23),
                 (126,22),(123,22)], BRASS, None)
    line(draw, [(125,19),(128,18),(131,19)], GOLD_LIGHT)
    line(draw, [(126,24),(129,25),(132,23)], INK)
    draw.point([(126,23),(128,24),(130,24)], fill="#d5aa86")
    shape(draw, [(107,33),(109,30),(114,29),(118,31),(119,35),(116,37),
                 (111,38),(108,36)], BRASS_DARK)
    line(draw, [(108,33),(111,31),(115,31),(117,32)], GOLD_LIGHT)
    line(draw, [(110,35),(114,35),(117,33)], GOLD)


def bath(draw):
    for legs in (
        [(20,73),(33,74),(31,85),(29,90),(24,90),(21,88)],
        [(109,75),(122,72),(122,84),(120,89),(114,91),(111,89)],
    ):
        shape(draw, legs, TEAL_DARK)
    line(draw, [(23,81),(24,87),(27,88)], TEAL_LIGHT)
    line(draw, [(113,83),(114,88),(118,88)], TEAL_LIGHT)
    shape(draw, [(12,48),(23,44),(120,43),(129,49),(130,67),(127,77),
                 (123,82),(115,86),(106,87),(34,87),(25,85),
                 (19,82),(15,77),(12,69)], GLAZE)
    shape(draw, [(128,58),(129,65),(126,76),(121,81),(114,85),(106,86),
                 (34,86),(28,85),(33,83),(101,83),(111,81),(118,76),(121,66)],
          GLAZE_SHADOW, None)
    shape(draw, [(13,63),(18,67),(21,74),(27,80),(35,82),(45,84),
                 (31,85),(23,82),(18,78),(15,73)], "#c6a799", None)
    line(draw, [(17,68),(19,74),(22,77),(28,80),(41,80)], IVORY)
    line(draw, [(43,74),(53,75),(63,75)], "#f4d9bd")
    line(draw, [(94,76),(105,76),(112,74)], "#f4d9bd")
    shape(draw, [(58,76),(60,73),(81,73),(85,76),(84,80),(82,81),
                 (59,81),(57,79)], BRASS_DARK)
    line(draw, [(59,77),(61,75),(81,75),(83,76)], GOLD)
    line(draw, [(61,76),(78,76)], GOLD_LIGHT)
    draw.point([(60,78),(82,78)], fill="#e2b28c")
    draw.point([(61,78),(81,78)], fill=INK)
    shape(draw, [(12,49),(14,44),(19,40),(27,36),(38,34),(104,34),
                 (116,37),(124,41),(129,46),(130,54),(127,61),(121,66),
                 (111,69),(104,71),(37,71),(28,69),(19,66),(15,62),(12,57)],
          IVORY)
    shape(draw, [(17,49),(21,44),(29,41),(40,38),(103,38),(112,40),
                 (120,45),(124,49),(125,54),(122,58),(116,62),(106,65),
                 (37,65),(26,63),(20,59),(17,54)], TEAL_DARK)
    shape(draw, [(18,52),(22,47),(30,44),(42,42),(103,42),(113,44),
                 (120,48),(124,52),(124,54),(120,58),(115,61),(106,64),
                 (37,64),(27,62),(21,58),(18,55)], WATER_DARK, None)
    shape(draw, [(19,53),(24,49),(34,47),(45,46),(100,45),(112,47),
                 (120,50),(123,54),(119,58),(114,60),(105,63),
                 (40,64),(30,62),(22,58),(19,55)], WATER, None)
    line(draw, [(17,48),(19,44),(27,40),(35,38),(53,37)], "#fff9e5")
    line(draw, [(55,37),(63,37)], "#fff9e5")
    line(draw, [(106,36),(116,39),(123,43),(126,46)], GLAZE)
    line(draw, [(20,52),(24,49),(30,48),(37,48),(44,47)], WATER_LIGHT)
    line(draw, [(24,53),(33,51),(43,51)], "#9cc5c4")
    line(draw, [(24,58),(30,60),(42,61),(51,61)], WATER_LIGHT)
    line(draw, [(93,50),(102,50),(107,49),(116,50)], WATER_LIGHT)
    line(draw, [(111,54),(117,53),(121,54)], "#9cc5c4")
    line(draw, [(96,59),(101,58),(111,58),(117,56)], WATER_LIGHT)
    line(draw, [(27,46),(34,44),(46,43),(59,43)], "#6da2ae")
    draw.point([(37,54),(38,55),(40,55),(107,53),(110,56),(114,56)], fill="#c6dad0")
    line(draw, [(33,55),(31,56),(33,57),(37,57)], "#75a8b1")
    line(draw, [(104,54),(106,55),(108,55)], "#75a8b1")


def front_rim():
    art = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(art)
    shape(draw, [(12,54),(15,57),(20,60),(27,63),(37,65),(105,65),
                 (115,63),(122,60),(127,56),(130,54),(129,59),(126,64),
                 (121,67),(112,70),(105,72),(36,72),(26,70),(19,67),
                 (15,64),(12,58)], GLAZE)
    shape(draw, [(13,55),(16,58),(22,62),(28,64),(37,66),(105,66),
                 (115,64),(122,61),(127,57),(129,56),(126,61),(121,65),
                 (112,68),(105,70),(37,70),(27,68),(20,65),(16,62)],
          IVORY, None)
    line(draw, [(19,62),(25,65),(37,67),(52,67)], "#fff9e5")
    line(draw, [(54,67),(63,67)], "#fff9e5")
    line(draw, [(111,68),(117,66),(123,63),(127,60)], "#cead9c")
    return art


def build():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    art = Image.new("RGBA", SIZE)
    draw = ImageDraw.Draw(art)
    environment(draw)
    shelf(draw)
    fixtures(draw)
    bath(draw)
    art.save(OUTPUT / "wash.png", optimize=True)
    front_rim().save(OUTPUT / "wash-front.png", optimize=True)


if __name__ == "__main__":
    build()
