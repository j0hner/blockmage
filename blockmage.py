from canvas import canvas
from sprite import sprite
from constants import ESC
import time
from PIL import Image

import argparse
import os
import shutil
from PIL import Image

parser = argparse.ArgumentParser()

group = parser.add_mutually_exclusive_group(required=True)
group.add_argument("-i", "--image", type=str, help="Specify an image to render")
group.add_argument("-g", "--gif", type=str, help="Specify a gif to render")

parser.add_argument("-W", "--width", type=int, default=None)
parser.add_argument("-H", "--height", type=int, default=None)
parser.add_argument("-S", "--scale", type=float, default=1)

args = parser.parse_args()


# ---- File existence ----

path = args.image or args.gif

if not os.path.isfile(path):
    raise FileNotFoundError(path)


# ---- File type validation ----

try:
    with Image.open(path) as img:
        img.verify()
except Exception:
    raise ValueError("Unsupported or corrupted image file")

ext = os.path.splitext(path)[1].lower()

if args.gif and ext != ".gif":
    raise ValueError("Expected a .gif file")

if args.image and ext == ".gif":
    raise ValueError("Use -g for gif files")


# ---- Scale validation ----

if args.scale < .1:
    raise ValueError("Scale must be >= .1")


term_cols, term_rows = shutil.get_terminal_size()
max_pixel_width = term_cols
max_pixel_height = term_rows  # 2 vertical pixels per terminal row

with Image.open(path) as img:
    img_width, img_height = img.size

if round(img_width * args.scale) > max_pixel_width or round(img_height  / 2 * args.scale) > max_pixel_height:
    print(img_width * args.scale, img_height * args.scale, max_pixel_width, max_pixel_height)
    input("The render will be bigger than your terminal. Lowering the font size is recomanded. [Enter]")

if args.gif:

    frames: list[sprite] = []
    durations = []

    scale = 1

    with Image.open(args.gif, "r") as gif:
        for frame_idx in range(gif.n_frames): # type: ignore
            print(f"\r{frame_idx}/{gif.n_frames}", end= "") # type: ignore
            gif.seek(frame_idx)

            frame = gif.convert("RGBA")

            w, h = frame.size
            if args.width: w = args.width
            if args.height: h = args.height
            
            frame = frame.resize(
                (int(w * args.scale), int(h * args.scale)),
                Image.Resampling.LANCZOS
            )

            frames.append(sprite.from_pil_image(frame))
            durations.append(gif.info.get("duration", 100))  # ms (fallback 100)

    if frames[0].height % 2 != 0: canvas_h = frames[0].height - 1
    else: canvas_h = frames[0].height

    gif_canvas = canvas(frames[0].width, canvas_h)

    i = 0

    try:
        while True:
            start = time.perf_counter()

            gif_canvas.blit(frames[i], 0, 0)
            gif_canvas.draw()
            print("Ctrl + C to exit")

            frame_time = durations[i] / 1000  # convert ms → seconds

            elapsed = time.perf_counter() - start
            sleep_time = frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

            i = (i + 1) % len(frames)
    except KeyboardInterrupt:
        print(f"{ESC}H{ESC}J")

else:
    image = Image.open(args.image)
    image = image.convert("RGBA")

    w, h = image.size
    if args.width: w = args.width
    if args.height: h = args.height
    
    image = image.resize(
        (int(w * args.scale), int(h * args.scale)),
        Image.Resampling.LANCZOS
    )

    if image.height % 2 != 0: canvas_h = image.height - 1
    else: canvas_h = image.height

    img_sprite = sprite.from_pil_image(image)
    img_canvas = canvas(image.width, canvas_h)

    img_canvas.blit(img_sprite, 0, 0)

    img_canvas.draw()