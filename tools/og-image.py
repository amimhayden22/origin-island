# Buat gambar pratinjau tautan (og:image) 1200x630 untuk situs Origin Island.
# Ogin digambar dari grid piksel di icons/ogin-pixel.json, jadi tetap tajam di ukuran berapa pun.
#
# Pakai: python3 tools/og-image.py <folder-font>
# Folder font berisi LeagueSpartan[wght].ttf dan PlusJakartaSans[wght].ttf dari github.com/google/fonts (OFL).
# Hasil: docs/assets/og-image.png dan docs/assets/ogin/app-icon.png. Butuh Pillow.
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT = ROOT / "docs/assets/og-image.png"
ICON = ROOT / "docs/assets/ogin/app-icon.png"

W, H = 1200, 630
BG = "#0E0C10"        # --bg-page (tema gelap)
INK = "#0B0203"       # --content-ink
MIST = "#E3E8F1"      # --content-mist
MUTED = "#AEB9CC"
ACCENT = "#F45B69"    # --accent
DONE = "#4ADE80"      # titik status "selesai" di pil

OGIN_STATE, OGIN_FRAME = "done", 0


def font(name, size, weight):
    f = ImageFont.truetype(str(FONTS / name), size, layout_engine=ImageFont.Layout.RAQM)  # RAQM: kerning benar
    f.set_variation_by_axes([weight])
    return f


def stars(d):
    rnd = random.Random(7)
    for _ in range(140):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([0.8, 1, 1.2, 1.6, 2.2])
        a = int(rnd.uniform(60, 200))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(227, 232, 241, a))


def sparkle(d, cx, cy, s, color):
    # bintang empat sudut seperti ornamen di situs
    pts = [(cx, cy - s), (cx + s * 0.18, cy - s * 0.18), (cx + s, cy), (cx + s * 0.18, cy + s * 0.18),
           (cx, cy + s), (cx - s * 0.18, cy + s * 0.18), (cx - s, cy), (cx - s * 0.18, cy - s * 0.18)]
    d.polygon(pts, fill=color)


def ogin(d, cx, cy, px, state=OGIN_STATE, frame=OGIN_FRAME):
    data = json.loads((ROOT / "icons/ogin-pixel.json").read_text())
    pal = data["palette"]
    grid = data["states"][state]["frames"][frame]
    # pusatkan menurut piksel yang terisi, bukan kotak 16x16
    cells = [(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c != "."]
    xs, ys = [x for x, _ in cells], [y for _, y in cells]
    x0 = cx - (min(xs) + max(xs) + 1) * px // 2
    y0 = cy - (min(ys) + max(ys) + 1) * px // 2
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c != ".":
                d.rectangle([x0 + x * px, y0 + y * px, x0 + (x + 1) * px - 1, y0 + (y + 1) * px - 1], fill=pal[c])


def pill(d, x, y, text, f):
    # pil hitam ala Dynamic Island: titik status + teks
    w = d.textlength(text, font=f)
    h = 56
    d.rounded_rectangle([x, y, x + w + 76, y + h], radius=h // 2, fill="#000000", outline="#2A2530", width=2)
    d.ellipse([x + 24, y + h // 2 - 8, x + 40, y + h // 2 + 8], fill=DONE)
    d.text((x + 54, y + h // 2), text, font=f, fill=MIST, anchor="lm")


def main():
    img = Image.new("RGBA", (W, H), BG)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    stars(d)
    sparkle(d, 1130, 70, 22, ACCENT)
    sparkle(d, 560, 560, 14, MIST)

    # Panel tinta berisi Ogin
    px = 20
    panel = (760, 95, 1120, 535)
    d.rounded_rectangle(panel, radius=36, fill=INK)
    ogin(d, (panel[0] + panel[2]) // 2, (panel[1] + panel[3]) // 2, px)

    eyebrow = font("PlusJakartaSans[wght].ttf", 22, 600)
    title = font("LeagueSpartan[wght].ttf", 104, 800)
    lead = font("PlusJakartaSans[wght].ttf", 34, 500)
    small = font("PlusJakartaSans[wght].ttf", 24, 600)

    x = 80
    d.text((x, 150), "NOTIFIKASI CLAUDE CODE DI WINDOWS", font=eyebrow, fill=MUTED)
    d.text((x, 190), "Origin Island", font=title, fill=MIST)
    d.text((x, 320), "Tahu saat Claude selesai,", font=lead, fill=MIST)
    d.text((x, 364), "butuh izin, atau gagal.", font=lead, fill=MIST)
    pill(d, x, 437, "Claude selesai · web-app", small)

    img.alpha_composite(layer)
    img.convert("RGB").save(OUT, optimize=True)
    print(f"og-image: {OUT.relative_to(ROOT)}")
    app_icon()


def app_icon():
    # Ikon aplikasi 256x256 (apple-touch-icon): Ogin siaga di kotak tinta, seperti pil Island.
    size, px = 256, 12
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=56, fill=INK)
    ogin(d, size // 2, size // 2, px, state="idle", frame=0)
    img.save(ICON, optimize=True)
    print(f"app-icon: {ICON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
