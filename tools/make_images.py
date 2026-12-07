"""Draw assets/og.png (1200x630 share image) and assets/apple-touch-icon.png (180x180).
Run: python3 tools/make_images.py   (needs Pillow). Re-run when the name or role changes."""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPER, INK, MUTED, ACCENT = "#f8f6f1", "#17191d", "#555b65", "#1f4fbf"
SERIF = ["/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
SANS = ["/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def font(paths, size):
    for p in paths:
        if pathlib.Path(p).is_file():
            return ImageFont.truetype(p, size)
    raise SystemExit(f"no font found in {paths}")


def og(c):
    p = c["person"]
    im = Image.new("RGB", (1200, 630), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 10], fill=ACCENT)
    photo = ROOT / p["photo"]
    if photo.is_file():  # portrait on the right, rounded like the page
        pic = Image.open(photo).convert("RGB").resize((392, 490), Image.LANCZOS)
        mask = Image.new("L", pic.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, *pic.size], radius=32, fill=255)
        d.rounded_rectangle([744, 92, 1144, 590], radius=34, outline=ACCENT, width=2)
        im.paste(pic, (728, 70), mask)
    d.ellipse([80, 90, 180, 190], outline=INK, width=4)
    d.text((130, 140), "SB", font=font(SERIF, 40), fill=INK, anchor="mm")
    d.multiline_text((80, 230), p["name"].replace(" Saeed", "\nSaeed"), font=font(SERIF, 64), fill=INK, spacing=6)
    d.text((80, 410), "Mobile Architect", font=font(SANS, 36), fill=INK)
    d.text((80, 456), "iOS and React Native · 14+ years", font=font(SANS, 30), fill=MUTED)
    d.text((80, 540), c["site"]["url"].replace("https://", "").rstrip("/"), font=font(SANS, 28), fill=ACCENT)
    im.save(ROOT / "assets/og.png", optimize=True)


def touch():
    im = Image.new("RGB", (180, 180), PAPER)
    d = ImageDraw.Draw(im)
    d.ellipse([14, 14, 166, 166], outline=INK, width=6)
    d.text((90, 92), "SB", font=font(SERIF, 64), fill=INK, anchor="mm")
    im.save(ROOT / "assets/apple-touch-icon.png", optimize=True)


if __name__ == "__main__":
    og(json.loads((ROOT / "content.json").read_text()))
    touch()
    print("drew assets/og.png, assets/apple-touch-icon.png")
