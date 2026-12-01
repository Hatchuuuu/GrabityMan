"""
GrabityMan V5 (Rickstyle) — 2x Supersampled Hand-Inked Character & Environment Texture Generator
Generates pure snow-white expressive marker faces (8 presets), true cylindrical pill-capsule outfits (7 presets),
3D sculpted hair strand textures (4 presets), and core painterly architectural textures (ceiling, cinderblocks,
office carpet, floor tiles, sunbeam, clock, corkboard, calendar).
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def _font(sz):
    for fp in FONT_CANDIDATES:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def _brush_mottle(im, seed=1, count=260, alpha_max=14):
    rng = random.Random(seed)
    w, h = im.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(count):
        x, y = rng.randint(0, w), rng.randint(0, h)
        rx, ry = rng.randint(18, 70), rng.randint(10, 32)
        light = rng.random() > 0.5
        col = (255, 252, 244, rng.randint(5, alpha_max)) if light else (28, 34, 52, rng.randint(5, alpha_max))
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)
    ov = ov.filter(ImageFilter.GaussianBlur(radius=5))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert(im.mode)


def _rounded_line(d, p0, p1, fill, width):
    d.line([p0, p1], fill=fill, width=width)
    r = width // 2
    for px, py in (p0, p1):
        d.ellipse([px - r, py - r, px + r, py + r], fill=fill)


def _draw_half_lid_eye(d, ex, ey, r, lid_tilt=0.0, pupil_dx=0, ink=(16, 18, 24, 255)):
    px = ex + pupil_dx
    d.pieslice([px - r, ey - r, px + r, ey + r], start=0, end=180, fill=ink)
    w_bar = int(r * 1.48)
    dy = int(math.tan(lid_tilt) * w_bar)
    _rounded_line(d, (ex - w_bar, ey - dy), (ex + w_bar, ey + dy), ink, max(14, int(r * 0.42)))


def make_face_texture(out_path, expr="half_lid_smug", blush=False, skin_rgb=(255, 254, 252)):
    """2x Supersampled pure snow-white equirectangular UV head texture (paired with 3D sculpted hair!)."""
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (*skin_rgb, 255))
    d = ImageDraw.Draw(im)
    ink = (16, 18, 24, 255)
    cx, cy = 1024, 555

    if blush:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse([cx - 275, cy - 35, cx - 135, cy + 55], fill=(255, 130, 118, 135))
        od.ellipse([cx + 135, cy - 35, cx + 275, cy + 55], fill=(255, 130, 118, 135))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=22))
        im = Image.alpha_composite(im, ov)
        d = ImageDraw.Draw(im)

    if expr == "half_lid_smug":
        _draw_half_lid_eye(d, cx - 88, cy - 20, 36, lid_tilt=0.06, pupil_dx=4, ink=ink)
        _draw_half_lid_eye(d, cx + 88, cy - 20, 36, lid_tilt=-0.06, pupil_dx=4, ink=ink)
        _rounded_line(d, (cx - 142, cy - 92), (cx - 42, cy - 106), ink, 22)
        _rounded_line(d, (cx + 42, cy - 106), (cx + 142, cy - 92), ink, 22)
        d.arc([cx - 56, cy + 44, cx + 56, cy + 122], start=20, end=162, fill=ink, width=20)
    elif expr == "half_lid_annoyed":
        _draw_half_lid_eye(d, cx - 90, cy - 16, 36, lid_tilt=-0.04, pupil_dx=-6, ink=ink)
        _draw_half_lid_eye(d, cx + 90, cy - 16, 36, lid_tilt=0.04, pupil_dx=-6, ink=ink)
        _rounded_line(d, (cx - 145, cy - 98), (cx - 44, cy - 82), ink, 22)
        _rounded_line(d, (cx + 44, cy - 82), (cx + 145, cy - 98), ink, 22)
        _rounded_line(d, (cx - 42, cy + 92), (cx + 46, cy + 84), ink, 20)
    elif expr == "worried_sweat":
        for ex, rx, ry, pdx in [(cx - 86, 46, 52, -8), (cx + 88, 52, 56, -8)]:
            d.ellipse([ex - rx, cy - 24 - ry, ex + rx, cy - 24 + ry], fill=(255, 255, 255, 255), outline=ink, width=18)
            d.ellipse([ex + pdx - 11, cy - 24 - 11, ex + pdx + 11, cy - 24 + 11], fill=ink)
        _rounded_line(d, (cx - 148, cy - 96), (cx - 46, cy - 126), ink, 20)
        _rounded_line(d, (cx + 46, cy - 126), (cx + 148, cy - 94), ink, 20)
        pts = [(cx - 76, cy + 112), (cx - 34, cy + 72), (cx, cy + 92), (cx + 34, cy + 72), (cx + 76, cy + 112)]
        d.line(pts, fill=ink, width=20, joint="curve")
        for px, py in (pts[0], pts[-1]):
            d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=ink)
        sx, sy = cx - 212, cy - 116
        d.polygon([(sx, sy - 58), (sx + 38, sy + 20), (sx - 38, sy + 20)], fill=(122, 212, 255, 255))
        d.ellipse([sx - 38, sy - 6, sx + 38, sy + 64], fill=(122, 212, 255, 255), outline=ink, width=14)
        _rounded_line(d, (sx, sy - 58), (sx - 35, sy + 18), ink, 14)
        _rounded_line(d, (sx, sy - 58), (sx + 35, sy + 18), ink, 14)
        d.ellipse([sx - 16, sy + 14, sx - 2, sy + 36], fill=(235, 250, 255, 255))
    elif expr == "shocked_wide":
        for ex, rx, ry in [(cx - 90, 56, 62), (cx + 90, 56, 62)]:
            d.ellipse([ex - rx, cy - 28 - ry, ex + rx, cy - 28 + ry], fill=(255, 255, 255, 255), outline=ink, width=18)
            d.ellipse([ex - 12, cy - 28 - 12, ex + 12, cy - 28 + 12], fill=ink)
        d.arc([cx - 152, cy - 154, cx - 32, cy - 88], start=195, end=345, fill=ink, width=20)
        d.arc([cx + 32, cy - 154, cx + 152, cy - 88], start=195, end=345, fill=ink, width=20)
        d.ellipse([cx - 46, cy + 56, cx + 46, cy + 162], fill=(42, 24, 32, 255), outline=ink, width=18)
    elif expr == "boss_grin_teeth":
        for ex in (cx - 94, cx + 94):
            d.arc([ex - 58, cy - 68, ex + 58, cy + 28], start=200, end=340, fill=ink, width=24)
            d.arc([ex - 64, cy - 144, ex + 64, cy - 58], start=210, end=330, fill=ink, width=24)
        bx0, by0, bx1, by1 = cx - 108, cy + 44, cx + 108, cy + 166
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=42, fill=(255, 255, 255, 255), outline=ink, width=22)
        d.line([(bx0 + 10, (by0 + by1) // 2), (bx1 - 10, (by0 + by1) // 2)], fill=ink, width=16)
        for tx in (cx - 54, cx, cx + 54):
            d.line([(tx, by0 + 10), (tx, by1 - 10)], fill=ink, width=16)
    elif expr == "shades_chill":
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse([cx - 220, cy + 16, cx - 115, cy + 84], fill=(255, 130, 112, 145))
        od.ellipse([cx + 115, cy + 16, cx + 220, cy + 84], fill=(255, 130, 112, 145))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=14))
        im = Image.alpha_composite(im, ov)
        d = ImageDraw.Draw(im)
        d.ellipse([cx - 196, cy - 86, cx - 16, cy + 38], fill=ink)
        d.ellipse([cx + 16, cy - 86, cx + 196, cy + 38], fill=ink)
        _rounded_line(d, (cx - 28, cy - 26), (cx + 28, cy - 26), ink, 24)
        _rounded_line(d, (cx - 156, cy - 42), (cx - 108, cy - 66), (170, 200, 232, 255), 14)
        _rounded_line(d, (cx + 56, cy - 42), (cx + 104, cy - 66), (170, 200, 232, 255), 14)
        d.arc([cx - 64, cy + 52, cx + 64, cy + 136], start=18, end=162, fill=ink, width=22)
    elif expr == "happy_chill":
        for ex in (cx - 88, cx + 88):
            d.arc([ex - 52, cy - 58, ex + 52, cy + 28], start=200, end=340, fill=ink, width=22)
        d.arc([cx - 56, cy + 44, cx + 56, cy + 124], start=18, end=162, fill=ink, width=20)
    elif expr == "blink":
        _rounded_line(d, (cx - 134, cy - 18), (cx - 46, cy - 18), ink, 20)
        _rounded_line(d, (cx + 46, cy - 18), (cx + 134, cy - 18), ink, 20)
        d.arc([cx - 46, cy + 52, cx + 46, cy + 114], start=22, end=158, fill=ink, width=18)

    im = im.resize((1024, 512), Image.Resampling.LANCZOS)
    im.convert("RGB").save(out_path)


def make_capsule_outfit(out_path, variant="boss_suit", tag_text="NEW GUY"):
    """2x Supersampled cylindrical-capsule UV outfit (collar & lanyard extend seamlessly to y=0 under chin)."""
    W, H = 2048, 1024
    ink = (16, 18, 24, 255)
    cx = 1024

    if variant == "boss_suit":
        im = Image.new("RGBA", (W, H), (30, 44, 80, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 770, W, H], fill=(20, 32, 64, 255))
        vshirt = [(cx - 155, 0), (cx + 155, 0), (cx + 34, 615), (cx - 34, 615)]
        d.polygon(vshirt, fill=(252, 253, 255, 255))
        lap_l = [(cx - 148, 0), (cx - 228, 345), (cx - 135, 420), (cx - 34, 615)]
        lap_r = [(cx + 148, 0), (cx + 228, 345), (cx + 135, 420), (cx + 34, 615)]
        d.polygon(lap_l, fill=(42, 60, 106, 255)); d.line(lap_l + [lap_l[0]], fill=ink, width=16)
        d.polygon(lap_r, fill=(42, 60, 106, 255)); d.line(lap_r + [lap_r[0]], fill=ink, width=16)
        tie = [(cx - 38, 125), (cx + 38, 125), (cx + 54, 690), (cx, 768), (cx - 54, 690)]
        tie_mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(tie_mask).polygon(tie, fill=255)
        tie_layer = Image.new("RGBA", (W, H), (226, 38, 42, 255))
        td = ImageDraw.Draw(tie_layer)
        for sy in range(110, 780, 68):
            td.line([(cx - 85, sy + 45), (cx + 85, sy - 25)], fill=(255, 182, 178, 225), width=16)
        im.paste(tie_layer, (0, 0), tie_mask)
        d = ImageDraw.Draw(im)
        d.line(tie + [tie[0]], fill=ink, width=16)
        d.polygon([(cx - 142, 0), (cx - 20, 178), (cx - 64, 196)], fill=(252, 253, 255, 255), outline=ink)
        d.polygon([(cx + 142, 0), (cx + 20, 178), (cx + 64, 196)], fill=(252, 253, 255, 255), outline=ink)
        d.polygon([(cx + 150, 446), (cx + 245, 446), (cx + 216, 392)], fill=(255, 255, 255, 255))
        d.line([(cx + 150, 446), (cx + 245, 446), (cx + 216, 392), (cx + 150, 446)], fill=ink, width=12)
        d.ellipse([cx - 20, 795, cx + 20, 835], fill=(18, 24, 40, 255), outline=ink, width=8)
    elif variant == "employee_blue":
        im = Image.new("RGBA", (W, H), (88, 178, 248, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 770, W, H], fill=(64, 148, 224, 255))
        d.polygon([(cx - 175, 0), (cx, 265), (cx + 175, 0)], fill=(250, 252, 255, 255))
        d.line([(cx - 175, 0), (cx, 265), (cx + 175, 0)], fill=ink, width=16)
        tie = [(cx - 36, 150), (cx + 36, 150), (cx + 30, 680), (cx - 24, 758), (cx - 72, 680)]
        tie_mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(tie_mask).polygon(tie, fill=255)
        tie_layer = Image.new("RGBA", (W, H), (34, 68, 158, 255))
        td = ImageDraw.Draw(tie_layer)
        for sy in range(140, 770, 64):
            td.line([(cx - 100, sy + 40), (cx + 80, sy - 20)], fill=(120, 172, 248, 220), width=14)
        im.paste(tie_layer, (0, 0), tie_mask)
        d = ImageDraw.Draw(im)
        d.line(tie + [tie[0]], fill=ink, width=16)
        d.line([(cx - 125, 0), (cx + 88, 530)], fill=ink, width=18)
        d.line([(cx + 125, 0), (cx + 96, 530)], fill=ink, width=18)
        d.rounded_rectangle([cx + 26, 526, cx + 178, 712], radius=20, fill=(252, 253, 255, 255), outline=ink, width=16)
        d.rectangle([cx + 50, 558, cx + 118, 624], fill=(82, 168, 252, 255), outline=ink, width=8)
        d.line([(cx + 50, 662), (cx + 150, 662)], fill=(71, 85, 105, 255), width=12)
    elif variant == "chill_teal":
        im = Image.new("RGBA", (W, H), (16, 178, 154, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 770, W, H], fill=(12, 146, 128, 255))
        d.rectangle([cx - 335, 140, cx - 295, 860], fill=(176, 244, 232, 210))
        d.rectangle([cx + 295, 140, cx + 335, 860], fill=(176, 244, 232, 210))
        d.arc([cx - 145, 95, cx + 145, 255], start=10, end=170, fill=(10, 126, 110, 255), width=30)
        d.arc([cx - 145, 95, cx + 145, 255], start=10, end=170, fill=ink, width=16)
    elif variant == "crew_yellow":
        im = Image.new("RGBA", (W, H), (242, 198, 46, 255))
        d = ImageDraw.Draw(im)
        d.arc([cx - 140, 100, cx + 140, 255], start=10, end=170, fill=ink, width=18)
        d.rounded_rectangle([cx + 38, 280, cx + 220, 392], radius=14, fill=(255, 252, 232, 255), outline=ink, width=12)
        d.text((cx + 129, 336), tag_text, fill=ink, font=_font(34), anchor="mm")
    elif variant == "crew_red":
        im = Image.new("RGBA", (W, H), (210, 64, 52, 255))
        d = ImageDraw.Draw(im)
        d.line([(cx, 0), (cx, 850)], fill=ink, width=16)
        d.ellipse([cx + 90, 290, cx + 210, 410], fill=(32, 42, 62, 255), outline=(245, 198, 66, 255), width=14)
    elif variant == "crew_purple":
        im = Image.new("RGBA", (W, H), (140, 92, 206, 255))
        d = ImageDraw.Draw(im)
        d.arc([cx - 140, 100, cx + 140, 255], start=10, end=170, fill=ink, width=18)
        d.ellipse([cx + 95, 295, cx + 195, 395], fill=(246, 200, 68, 255), outline=ink, width=14)
    else:  # lab_coat
        im = Image.new("RGBA", (W, H), (244, 247, 252, 255))
        d = ImageDraw.Draw(im)
        d.line([(cx, 0), (cx, 850)], fill=ink, width=14)
        for by in (340, 480, 620):
            d.ellipse([cx - 18, by - 18, cx + 18, by + 18], fill=ink)

    im = _brush_mottle(im, seed=hash(variant) & 0xFFFF, count=140, alpha_max=10)
    im = im.resize((1024, 512), Image.Resampling.LANCZOS)
    im.convert("RGB").save(out_path)


def make_hair_texture(out_path, base_rgb, stripe_rgb, stripe_count=7):
    """Painted strand stripes + bold black bangs hairline border along v=0 bottom edge."""
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (*base_rgb, 255))
    d = ImageDraw.Draw(im)
    for i in range(stripe_count):
        y = int(48 + i * (360 / max(1, stripe_count)))
        w = 24 if i % 2 == 0 else 14
        pts = [(x, y + int(18 * math.sin(x / 160.0 + i))) for x in range(0, W + 32, 32)]
        d.line(pts, fill=(*stripe_rgb, 155), width=w)
    d.rectangle([0, H - 52, W, H], fill=(16, 18, 24, 255))
    im = _brush_mottle(im, seed=hash(str(out_path)) & 0xFFFF, count=110, alpha_max=10)
    ImageDraw.Draw(im).rectangle([0, H - 44, W, H], fill=(16, 18, 24, 255))
    im.convert("RGB").save(out_path)


def generate_env_pack(tex_dir):
    """Generates reusable Rickstyle architectural textures (ceiling, cinderblock, carpet, tiles, sunbeam, clock, calendar)."""
    tex_dir = Path(tex_dir)
    tex_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(99)

    im = Image.new("RGB", (512, 512), (242, 244, 248))
    d = ImageDraw.Draw(im)
    for g in range(0, 512, 128):
        d.line([(g, 0), (g, 512)], fill=(204, 210, 220), width=4)
        d.line([(0, g), (512, g)], fill=(204, 210, 220), width=4)
    im.save(tex_dir / "ceiling_grid.png")

    w, h = 1024, 1024
    im = Image.new("RGB", (w, h), (154, 198, 122))
    d = ImageDraw.Draw(im)
    rows, cols = 14, 7
    rh, cw = h // rows, w // cols
    for r in range(rows):
        off = (r % 2) * (cw // 2)
        for c in range(-1, cols + 1):
            x0, y0 = c * cw + off, r * rh
            j = rng.randint(-10, 10)
            col = (max(95, 156 + j), max(145, 200 + j), max(85, 122 + j // 2))
            d.rectangle([x0 + 2, y0 + 2, x0 + cw - 2, y0 + rh - 2], fill=col, outline=(126, 168, 100), width=3)
    _brush_mottle(im, seed=101, count=420, alpha_max=14).save(tex_dir / "green_brick.png")

    _brush_mottle(Image.new("RGB", (512, 512), (20, 74, 234)), seed=202, count=480, alpha_max=22).save(tex_dir / "office_carpet.png")

    im = Image.new("RGB", (512, 512), (182, 188, 202))
    d = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(8):
            col = (198, 204, 216) if (r + c) % 2 == 0 else (168, 176, 194)
            d.rectangle([c * 64, r * 64, (c + 1) * 64, (r + 1) * 64], fill=col, outline=(148, 156, 172), width=2)
    _brush_mottle(im, seed=303, count=180, alpha_max=10).save(tex_dir / "floor_tile_gray.png")

    # Bold golden-yellow diagonal sunbeam shaft
    bw, bh = 512, 256
    bm = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    px = bm.load()
    for y in range(bh):
        yn = abs((y / (bh - 1)) * 2.0 - 1.0)
        vy = 1.0 if yn < 0.72 else max(0.0, (1.0 - (yn - 0.72) / 0.28) ** 1.4)
        for x in range(bw):
            vx = min(1.0, ((x / (bw - 1)) ** 0.55) * 1.15)
            px[x, y] = (255, 224, 48, int(195 * vx * vy))
    bm.save(tex_dir / "sunbeam_soft.png")

    # Red analog wall clock (RGBA transparent corners)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([36, 36, 988, 988], fill=(252, 250, 244, 255), outline=(212, 42, 42, 255), width=70)
    d.ellipse([28, 28, 996, 996], outline=(20, 22, 28, 255), width=22)
    for i in range(12):
        a = i * math.pi / 6
        d.line([(512 + math.sin(a) * 332, 512 - math.cos(a) * 332), (512 + math.sin(a) * 396, 512 - math.cos(a) * 396)],
               fill=(24, 24, 30, 255), width=22 if i % 3 == 0 else 12)
    d.line([(512, 512), (512, 244)], fill=(20, 22, 28, 255), width=30)
    d.line([(512, 512), (696, 588)], fill=(20, 22, 28, 255), width=24)
    d.ellipse([476, 476, 548, 548], fill=(206, 38, 38, 255), outline=(20, 22, 28, 255), width=12)
    im.resize((512, 512), Image.Resampling.LANCZOS).save(tex_dir / "clock_face.png")

    # Corkboard
    im = Image.new("RGB", (1024, 640), (196, 140, 82))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 1004, 620], outline=(112, 68, 34), width=40)
    for x, y, w2, h2, col in [
        (84, 84, 248, 204, (254, 242, 144)), (376, 104, 228, 264, (250, 252, 254)),
        (656, 92, 268, 196, (188, 232, 254)), (168, 348, 284, 192, (254, 206, 214)),
        (528, 392, 304, 164, (254, 242, 144)),
    ]:
        d.rectangle([x, y, x + w2, y + h2], fill=col, outline=(22, 24, 30), width=10)
        d.ellipse([x + w2 // 2 - 16, y + 12, x + w2 // 2 + 16, y + 44], fill=(224, 42, 42))
    im.resize((512, 320), Image.Resampling.LANCZOS).save(tex_dir / "corkboard.png")


def generate_rickstyle_pack(tex_dir):
    """Generates both the full Rickstyle character texture pack AND base environment textures."""
    tex_dir = Path(tex_dir)
    tex_dir.mkdir(parents=True, exist_ok=True)
    make_face_texture(tex_dir / "face_boss_grin.png", "boss_grin_teeth", blush=True)
    make_face_texture(tex_dir / "face_shades_chill.png", "shades_chill", blush=False)
    make_face_texture(tex_dir / "face_happy_chill.png", "happy_chill", blush=True)
    make_face_texture(tex_dir / "face_worried_sweat.png", "worried_sweat", blush=False)
    make_face_texture(tex_dir / "face_shocked_wide.png", "shocked_wide", blush=False)
    make_face_texture(tex_dir / "face_half_lid_smug.png", "half_lid_smug", blush=False)
    make_face_texture(tex_dir / "face_half_lid_annoyed.png", "half_lid_annoyed", blush=False)
    make_face_texture(tex_dir / "face_blink.png", "blink", blush=False)

    for var in ("boss_suit", "employee_blue", "chill_teal", "crew_yellow", "crew_red", "crew_purple", "lab_coat"):
        make_capsule_outfit(tex_dir / f"outfit_{var}.png", var)

    make_hair_texture(tex_dir / "hair_boss_grey.png", (142, 146, 158), (206, 210, 222), stripe_count=6)
    make_hair_texture(tex_dir / "hair_emp_brown.png", (76, 46, 28), (124, 82, 50), stripe_count=7)
    make_hair_texture(tex_dir / "hair_fluffy_amber.png", (166, 108, 48), (222, 168, 92), stripe_count=7)
    make_hair_texture(tex_dir / "hair_dark_navy.png", (38, 48, 76), (82, 102, 146), stripe_count=5)
    generate_env_pack(tex_dir)
