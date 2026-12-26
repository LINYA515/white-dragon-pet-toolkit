"""Assemble, check and preview locally supplied pet sprites."""

import argparse
import json
from pathlib import Path

from PIL import Image


CELL_WIDTH = 192
CELL_HEIGHT = 208
COLUMNS = 8
MAX_BYTES = 20 * 1024 * 1024
STATES = (
    ("idle", 6),
    ("running-right", 8),
    ("running-left", 8),
    ("waving", 4),
    ("jumping", 5),
    ("failed", 8),
    ("waiting", 6),
    ("running", 6),
    ("review", 6),
)
LOOK_ROWS = (("look-0", 8), ("look-1", 8))
LAYOUTS = {1: STATES, 2: STATES + LOOK_ROWS}


def sheet_size(layout):
    return COLUMNS * CELL_WIDTH, len(layout) * CELL_HEIGHT


def slot(row, column):
    left, top = column * CELL_WIDTH, row * CELL_HEIGHT
    return left, top, left + CELL_WIDTH, top + CELL_HEIGHT


def check_cells(sheet, layout):
    for row, (state, count) in enumerate(layout):
        for column in range(COLUMNS):
            alpha = sheet.crop(slot(row, column)).getchannel("A")
            bounds = alpha.getbbox()
            if column >= count:
                if bounds:
                    raise ValueError(f"{state}: unused slot {column} contains artwork")
                continue
            if not bounds:
                raise ValueError(f"{state}: frame {column:02} is empty")
            if not all(alpha.getpixel(point) == 0 for point in (
                (0, 0), (CELL_WIDTH - 1, 0),
                (0, CELL_HEIGHT - 1), (CELL_WIDTH - 1, CELL_HEIGHT - 1),
            )):
                raise ValueError(f"{state}: frame {column:02} needs transparent corners")


def open_sheet(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Atlas exceeds 20 MiB")
    with Image.open(path) as image:
        if image.format not in {"PNG", "WEBP"} or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Atlas must be a single PNG or WebP image")
        for version, layout in LAYOUTS.items():
            if image.size == sheet_size(layout):
                sheet = image.convert("RGBA")
                check_cells(sheet, layout)
                return sheet, version
    raise ValueError("Atlas dimensions must be 1536×1872 (v1) or 1536×2288 (v2)")


def assemble(source, output, version):
    if output.suffix.lower() != ".png":
        raise ValueError("Output filename must end in .png")
    layout = LAYOUTS[version]
    sheet = Image.new("RGBA", sheet_size(layout))
    for row, (state, count) in enumerate(layout):
        folder = source / state
        paths = [folder / f"{index:02}.png" for index in range(count)]
        if set(folder.glob("*.png")) != set(paths):
            raise ValueError(f"{folder}: expected exactly 00.png through {count - 1:02}.png")
        for column, path in enumerate(paths):
            with Image.open(path) as frame:
                if (frame.format != "PNG" or frame.size != (CELL_WIDTH, CELL_HEIGHT)
                        or getattr(frame, "n_frames", 1) != 1):
                    raise ValueError(f"{path}: expected a single 192×208 PNG")
                sheet.paste(frame.convert("RGBA"), slot(row, column)[:2])
    check_cells(sheet, layout)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        sheet.save(stream, format="PNG")
    return sheet


def preview(sheet, version, output, frame_ms):
    output.mkdir(parents=True, exist_ok=True)
    groups = [(state, [(row, col) for col in range(count)])
              for row, (state, count) in enumerate(STATES)]
    if version == 2:
        groups.append(("look-loop", [(row, col) for row in (9, 10) for col in range(COLUMNS)]))
    for state, cells in groups:
        frames = []
        for row, col in cells:
            sprite = sheet.crop(slot(row, col))
            background = Image.new("RGBA", sprite.size, "#26263a")
            frames.append(Image.alpha_composite(background, sprite).convert("RGB"))
        frames[0].save(output / f"{state}.gif", save_all=True,
                       append_images=frames[1:], duration=frame_ms, loop=0, disposal=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pack = commands.add_parser("pack", help="Assemble numbered PNG frames into one atlas")
    pack.add_argument("frames", type=Path)
    pack.add_argument("output", type=Path)
    pack.add_argument("--version", type=int, choices=LAYOUTS, default=2)
    check = commands.add_parser("check", help="Check the atlas layout and transparent padding")
    check.add_argument("atlas", type=Path)
    view = commands.add_parser("preview", help="Write local GIF loops from a checked atlas")
    view.add_argument("atlas", type=Path)
    view.add_argument("output", type=Path)
    view.add_argument("--frame-ms", type=int, default=160)
    args = parser.parse_args()

    try:
        if args.command == "pack":
            version = args.version
            sheet = assemble(args.frames, args.output, version)
        else:
            sheet, version = open_sheet(args.atlas)
        if args.command == "preview":
            if not 10 <= args.frame_ms <= 60_000 or args.frame_ms % 10:
                raise ValueError("GIF frame duration must be a 10 ms multiple from 10 to 60000")
            preview(sheet, version, args.output, args.frame_ms)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        parser.exit(1, f"error: {error}\n")

    print(json.dumps({"version": version, "size": sheet.size,
                      "frames": sum(count for _, count in LAYOUTS[version])}))


if __name__ == "__main__":
    main()
