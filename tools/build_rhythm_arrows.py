"""Export three states and four cardinal directions for PsoHra's rhythm notes."""

from pathlib import Path

from PIL import Image, ImageColor


CELL_SIZE = 11
# The outline, bevel, and transparent padding stay in register across all states.
UP = (
    "....O....",
    "...OHO...",
    "..OHLSO..",
    ".OHLFLSO.",
    "OHLLFFSSO",
    "OOOLFSOOO",
    "..OLFSO..",
    "..OFFSO..",
    "..OOOOO..",
)
DIRECTION_ROTATIONS = (
    Image.Transpose.ROTATE_90,   # left
    None,                        # up
    Image.Transpose.ROTATE_180,  # down
    Image.Transpose.ROTATE_270,  # right
)
TARGET = ("#303030", "#f4f4f4", "#cccccc", "#9b9b9b", "#676767")
FALLING = (
    ("#63304b", "#ffdfd3", "#ffafae", "#ed6484", "#bf4369"),  # coral
    ("#244957", "#dbfff1", "#a6f6e0", "#48c8c0", "#268fa4"),  # turquoise
    ("#614130", "#fff5cf", "#ffe3a0", "#f5bc53", "#c88538"),  # amber
    ("#473760", "#f8e1ff", "#e2c4fd", "#b282e5", "#825ac5"),  # lilac
)
HIT = ("#37544e", "#fffdf1", "#fbf5c7", "#d4edbc", "#8fbca2")


def arrow(colors, rotation):
    image = Image.new("RGBA", (CELL_SIZE, CELL_SIZE))
    colors_by_role = {role: ImageColor.getcolor(color, "RGBA")
                      for role, color in zip("OHLFS", colors)}
    for y, row in enumerate(UP, start=1):
        for x, role in enumerate(row, start=1):
            if role != ".":
                image.putpixel((x, y), colors_by_role[role])
    if rotation is not None:
        return image.transpose(rotation)
    return image


def build_sheet():
    palettes = ((TARGET,) * 4, FALLING, (HIT,) * 4)
    sheet = Image.new("RGBA", (4 * CELL_SIZE, 3 * CELL_SIZE))
    for row, directions in enumerate(palettes):
        for column, (colors, rotation) in enumerate(zip(directions, DIRECTION_ROTATIONS)):
            sheet.paste(arrow(colors, rotation), (column * CELL_SIZE, row * CELL_SIZE))
    return sheet


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    path = root / "assets/salon/rhythm/arrows.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    build_sheet().save(path, optimize=True)
