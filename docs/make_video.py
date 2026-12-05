# Joins sumo-gui frame folders (base, one-way) side by side with labels and a clock.
# Usage: python make_video.py FRAMES_BASE FRAMES_ONEWAY OUT.(gif|mp4) [SECONDS_PER_FRAME=4] [FPS=12] [EVERY=1]
# Frames: 1390x809 whole-network snapshots (zoom 105 at 1385,1017), cropped to CROP below.
# MP4 needs imageio-ffmpeg (pip install imageio-ffmpeg); GIF only needs Pillow.
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont

base_dir, one_dir, out = sys.argv[1:4]
step = float(sys.argv[4]) if len(sys.argv) > 4 else 4
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 12
every = int(sys.argv[6]) if len(sys.argv) > 6 else 1
CROP = (280, 380, 1300, 800)  # southern half: Diogo Botelho corridor and the side streets where base jams
fb, fo = sorted(glob.glob(os.path.join(base_dir, "*.png"))), sorted(glob.glob(os.path.join(one_dir, "*.png")))
n = min(len(fb), len(fo))
assert n, "no frames"
pw, ph = CROP[2] - CROP[0], CROP[3] - CROP[1]
HEAD, FOOT, GAP = 50, 34, 10
font, small = ImageFont.truetype("arial.ttf", 26), ImageFont.truetype("arial.ttf", 17)

def frame(i):
    img = Image.new("RGB", (2 * pw + GAP, HEAD + ph + FOOT), "white")
    for k, f in enumerate((fb[i], fo[i])):
        img.paste(Image.open(f).convert("RGB").crop(CROP), (k * (pw + GAP), HEAD))
    d = ImageDraw.Draw(img)
    d.line([(pw + GAP // 2, HEAD), (pw + GAP // 2, HEAD + ph)], fill="#999", width=2)
    d.text((10, 12), "Base: Diogo Botelho two-way", fill="black", font=font)
    d.text((pw + GAP + 10, 12), "One-way Diogo Botelho", fill="black", font=font)
    t = int(i * step)
    d.text((2 * pw + GAP - 120, 12), f"t = {t // 60:02d}:{t % 60:02d}", fill="#c00", font=font)
    d.text((10, HEAD + ph + 8), "2x random demand, seed 46, same trips in both. Vehicles coloured by speed: red = stopped, green = moving.", fill="#555", font=small)
    return img

idx = range(0, n, every)
if out.endswith(".mp4"):
    import imageio_ffmpeg
    w, h = frame(0).size
    w, h = w // 2 * 2, h // 2 * 2  # even size for H.264
    writer = imageio_ffmpeg.write_frames(out, (w, h), fps=fps, quality=None, macro_block_size=1, output_params=['-crf', '28', '-preset', 'slow'])  # constant quality; ~11 MB for 900 frames
    writer.send(None)
    for i in idx:
        writer.send(frame(i).crop((0, 0, w, h)).tobytes())
    writer.close()
else:
    frames = [frame(i).quantize(colors=64) for i in idx]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0, optimize=True)
print(out, len(idx), "frames", f"{os.path.getsize(out) / 1e6:.1f} MB")
