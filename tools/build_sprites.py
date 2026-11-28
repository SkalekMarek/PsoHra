"""Export a sheet per dog and make magnified PNGs for visual review."""

import argparse
from importlib import import_module
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SIZE = 48
DIRECTIONS = ("south", "west", "east", "north")
LOOKS = ("normal", "overgrown", "trimming", "trimmed", "wet")
MOTIONS = ("idle", "walk", "reaction")
FRAMES = 4
PALETTES = 3
PALETTE_WIDTH = len(MOTIONS) * FRAMES
COLUMNS = PALETTE_WIDTH * PALETTES
ROWS = len(LOOKS) * len(DIRECTIONS)
PACKS = ("companions", "fluffy", "athletic", "salon")

CLIP_TIMES_MS = {
    "idle": [420, 185, 420, 265],
    "walk": [125, 125, 125, 125],
    "reaction": [70, 100, 110, 230],
}


def read_dogs(packs):
    dogs = []
    seen = set()
    for pack in packs:
        for dog in import_module(f"dogs.{pack}").DOGS:
            dog_id = dog["id"]
            if dog_id in seen or len(dog["palettes"]) != PALETTES:
                raise ValueError(f"Duplicate ID or incorrect palette count for {dog_id}")
            dogs.append(dog)
            seen.add(dog_id)
    return dogs


def frame_image(dog, palette, direction, look, motion, frame):
    image = Image.new("RGBA", (SIZE, SIZE))
    dog["draw"](image, dog["palettes"][palette], direction, look, motion, frame)
    alpha = image.getchannel("A")
    bounds = alpha.getbbox()
    if not bounds or min(bounds[:2]) < 1 or max(bounds[2:]) > SIZE - 1:
        raise ValueError(f"Frame empty or touches edge: {dog['id']}, {palette}, {direction}, {look}, {motion}, {frame}, {bounds}")
    if sum(alpha.histogram()[1:255]):
        raise ValueError(f"Non-binary alpha in {dog['id']}")
    return image


def export(dogs):
    destination = ROOT / "assets" / "dogs"
    destination.mkdir(parents=True, exist_ok=True)
    manifest = []
    for dog in dogs:
        sheet = Image.new("RGBA", (COLUMNS * SIZE, ROWS * SIZE))
        for look_index, look in enumerate(LOOKS):
            for direction_index, direction in enumerate(DIRECTIONS):
                row = look_index * len(DIRECTIONS) + direction_index
                for palette in range(PALETTES):
                    for motion_index, motion in enumerate(MOTIONS):
                        for frame in range(FRAMES):
                            col = palette * PALETTE_WIDTH + motion_index * FRAMES + frame
                            image = frame_image(dog, palette, direction, look, motion, frame)
                            sheet.paste(image, (col * SIZE, row * SIZE))
        filename = f"{dog['id']}.png"
        sheet.save(destination / filename, optimize=True)
        manifest.append({
            "id": dog["id"],
            "name": dog["name"],
            "description": dog["description"],
            "palettes": [
                {"name": palette["name"], "swatch": palette["mid"]}
                for palette in dog["palettes"]
            ],
            "sheet": f"assets/dogs/{filename}",
        })

    metadata = {
        "size": SIZE,
        "columns": COLUMNS,
        "rows": ROWS,
        "directions": DIRECTIONS,
        "looks": LOOKS,
        "motions": MOTIONS,
        "frames": FRAMES,
        "paletteWidth": PALETTE_WIDTH,
        "clipTimesMs": CLIP_TIMES_MS,
        "dogs": manifest,
    }
    output = "window.PSOHRA_SPRITES = " + json.dumps(metadata, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "assets" / "sprite-data.js").write_text(output, encoding="utf-8")


def review_board(dog, destination):
    """Show coats and colors on one board and full motion cycles on a second."""
    step = 96
    font = ImageFont.load_default()

    def board(suffix, row_labels, column_labels, args):
        left, top = 94, 46
        surface = Image.new("RGB", (left + step * len(column_labels) + 12, top + step * len(row_labels) + 12), "#282436")
        draw = ImageDraw.Draw(surface)
        draw.text((12, 8), dog["name"], fill="#ffffff", font=font)
        for col, label in enumerate(column_labels):
            draw.text((left + col * step + 6, 28), label, fill="#ede6d8", font=font)
        for row, label in enumerate(row_labels):
            draw.text((12, top + row * step + 38), label, fill="#ede6d8", font=font)
            for col in range(len(column_labels)):
                x, y = left + col * step, top + row * step
                draw.rectangle((x + 1, y + 1, x + step - 2, y + step - 2), fill="#e4d7cb" if row % 2 == 0 else "#f1e5d7")
                sprite = frame_image(dog, *args(row, col)).resize((step, step), Image.Resampling.NEAREST)
                surface.paste(sprite, (x, y), sprite)
        surface.save(destination / f"{dog['id']}-{suffix}.png")

    clips = [(direction, motion) for motion in MOTIONS for direction in DIRECTIONS]
    board("looks", DIRECTIONS, (*LOOKS, "palette 2", "palette 3"), lambda row, col: (
        max(0, col - 4), DIRECTIONS[row], LOOKS[col] if col < len(LOOKS) else "normal",
        "idle", 0,
    ))
    board("motion", [f"{motion} {direction}" for direction, motion in clips], ["frame 1", "frame 2", "frame 3", "frame 4"], lambda row, col: (
        0, clips[row][0], "normal", clips[row][1], col,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", choices=PACKS, action="append")
    parser.add_argument("--dog", action="append", help="Filter IDs for review boards")
    parser.add_argument("--review", type=Path, help="Write review boards here instead of exporting sheets")
    args = parser.parse_args()
    if (args.pack or args.dog) and not args.review:
        parser.error("Pack and dog filters are available only for visual review")
    dogs = read_dogs(args.pack or PACKS)
    if args.dog:
        dogs = [dog for dog in dogs if dog["id"] in args.dog]
        if len(dogs) != len(set(args.dog)):
            parser.error("At least one dog ID was not found in these packs")
    if args.review:
        args.review.mkdir(parents=True, exist_ok=True)
        for dog in dogs:
            review_board(dog, args.review)
    else:
        export(dogs)
    print(f"{len(dogs)} psů")


if __name__ == "__main__":
    main()
