# Post-process Blender frames into a hologram: bloom, RGB split, scanlines, glitch.
# python3 post.py FRAMES_DIR OUT_DIR [cols]
import sys, os, glob, random
import numpy as np
from PIL import Image, ImageFilter

src, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 12
os.makedirs(out, exist_ok=True)
files = sorted(glob.glob(os.path.join(src, "f*.png")))
N = len(files)
random.seed(3)
glitch = set(random.sample(range(N), max(1, N // 14)))


def blur(arr, r):
    im = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255


frames = []
for i, f in enumerate(files):
    im = np.asarray(Image.open(f).convert("RGBA"), dtype=np.float32) / 255
    rgb, a = im[..., :3], im[..., 3:4]
    p = rgb * a                                          # premultiplied
    p = p * 0.85 + blur(p, 3) * 0.45 + blur(p, 10) * 0.4 + blur(p, 24) * 0.3
    # chromatic split: red right, blue left
    p[..., 0] = np.roll(p[..., 0], 1, axis=1)
    p[..., 2] = np.roll(p[..., 2], -1, axis=1)
    # scanlines
    if not os.environ.get("NOSCAN"):           # scanlines can live in the SVG instead (smaller sprite)
        rows = np.ones((p.shape[0], 1, 1), np.float32)
        rows[::3] = 0.58
        p *= rows
    # flicker
    p *= 0.9 + 0.1 * random.random()
    if i in glitch:
        y = random.randint(p.shape[0] // 5, p.shape[0] * 4 // 5)
        h = random.randint(6, 18)
        p[y:y + h] = np.roll(p[y:y + h], random.choice((-9, -6, 7, 10)), axis=1)
        p[y:y + h, :, 1:] *= 1.4
    alpha = np.clip(p.max(axis=2, keepdims=True), 0, 1)
    rgb_o = np.where(alpha > 1e-4, p / np.maximum(alpha, 1e-4), 0)
    o = np.concatenate([np.clip(rgb_o, 0, 1), alpha], axis=2)
    img = Image.fromarray((o * 255).astype(np.uint8), "RGBA")
    img.save(os.path.join(out, "h%03d.png" % i))
    frames.append(img)

w, h = frames[0].size
rows_n = (N + cols - 1) // cols
sheet = Image.new("RGBA", (w * cols, h * rows_n))
for i, fr in enumerate(frames):
    sheet.paste(fr, ((i % cols) * w, (i // cols) * h))
sheet.save(os.path.join(out, "sprite.webp"), "WEBP", quality=int(os.environ.get("Q", 74)), alpha_quality=70, method=6)
# animated webp too (standalone use)
frames[0].save(os.path.join(out, "tower.webp"), "WEBP", save_all=True, append_images=frames[1:],
               duration=90, loop=0, quality=80, alpha_quality=80, method=6)
print("frames", N, "size", w, h, "grid", cols, rows_n,
      "sprite KB", os.path.getsize(os.path.join(out, "sprite.webp")) // 1024,
      "anim KB", os.path.getsize(os.path.join(out, "tower.webp")) // 1024)
