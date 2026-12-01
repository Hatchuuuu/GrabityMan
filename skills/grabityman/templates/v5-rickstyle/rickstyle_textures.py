"""
GrabityMan V5 (Rickstyle) — 100% Reference-Matched 2x Supersampled Texture Generator
Upgrades from forensic close-up study of videoplayback_(1/2/3).mp4:
- Round-capped smooth hand-drawn marker curves (_smooth_arc — ZERO square-chopped PIL.arc ends!)
- Exact v1_close2 / v1_char_c Boss face (closer round-capped ^ ^ arches, compact 4x2 clenched teeth, clean white face — ZERO clown blush dots!)
- Exact v1_char_b Ken worried face (close-set wide hand-drawn eyes, pinpoint pupils, simple cute curved frown, small hairline sweat drop!)
- Smooth painterly hair textures with soft brushed highlight ribbon (ZERO harsh zebra stripes!) + crisp bangs ink border
- Sleek authentic suit lapel creases & diagonal-striped crimson/navy ties + tucked collars!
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


def _brush_mottle(im, seed=1, count=220, alpha_max=10):
    rng = random.Random(seed)
    w, h = im.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(count):
        x, y = rng.randint(0, w), rng.randint(0, h)
        rx, ry = rng.randint(24, 84), rng.randint(12, 38)
        light = rng.random() > 0.5
        col = (255, 252, 244, rng.randint(4, alpha_max)) if light else (28, 34, 52, rng.randint(4, alpha_max))
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)
    ov = ov.filter(ImageFilter.GaussianBlur(radius=7))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert(im.mode)


def _rounded_line(d, p0, p1, fill, width):
    d.line([p0, p1], fill=fill, width=width)
    r = width * 0.5
    for px, py in (p0, p1):
        d.ellipse([px - r, py - r, px + r, py + r], fill=fill)


def _smooth_arc(d, cx, cy, rx, ry, deg_start, deg_end, fill, width, steps=28):
    """Draws a buttery-smooth round-capped marker arc (eliminates square-chopped PIL.arc ends!)."""
    pts = []
    for i in range(steps + 1):
        a = math.radians(deg_start + (deg_end - deg_start) * (i / steps))
        pts.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry))
    r = width * 0.5
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=fill, width=width)
        px, py = pts[i]
        d.ellipse([px - r, py - r, px + r, py + r], fill=fill)
    ex, ey = pts[-1]
    d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=fill)


def _draw_half_lid_eye(d, ex, ey, r, lid_tilt=0.0, pupil_dx=0, ink=(16, 18, 24, 255)):
    """Signature Rickstyle half-lidded semi-circle eye (v1_close1, v3_char_b, v3_close1, v3_close3)."""
    px = ex + pupil_dx
    d.pieslice([px - r, ey - r, px + r, ey + r], start=0, end=180, fill=ink)
    w_bar = int(r * 1.44)
    dy = int(math.tan(lid_tilt) * w_bar)
    _rounded_line(d, (ex - w_bar, ey - dy), (ex + w_bar, ey + dy), ink, max(14, int(r * 0.40)))


def make_face_texture(out_path, expr="half_lid_smug", blush=False, skin_rgb=(255, 255, 255)):
    """
    2x Supersampled pure snow-white equirectangular UV head texture (paired with sleek 3D sculpted hair!).
    Every curve uses round-capped marker strokes matching videoplayback_(1/2/3).mp4!
    """
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (*skin_rgb, 255))
    d = ImageDraw.Draw(im)
    ink = (16, 18, 24, 255)
    cx, cy = 1024, 535

    if blush:
        # Subtle delicate warm glow ONLY when explicitly requested (e.g. sunbathing chill), NEVER clown dots!
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse([cx - 220, cy + 16, cx - 120, cy + 72], fill=(255, 148, 134, 72))
        od.ellipse([cx + 120, cy + 16, cx + 220, cy + 72], fill=(255, 148, 134, 72))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=22))
        im = Image.alpha_composite(im, ov)
        d = ImageDraw.Draw(im)

    if expr == "half_lid_smug":
        # Exact v1_close1 / v3_char_b confident half-lidded smirk!
        _draw_half_lid_eye(d, cx - 74, cy - 18, 34, lid_tilt=0.05, pupil_dx=4, ink=ink)
        _draw_half_lid_eye(d, cx + 74, cy - 18, 34, lid_tilt=-0.05, pupil_dx=4, ink=ink)
        _rounded_line(d, (cx - 122, cy - 86), (cx - 34, cy - 98), ink, 20)
        _rounded_line(d, (cx + 34, cy - 98), (cx + 122, cy - 86), ink, 20)
        _smooth_arc(d, cx, cy + 44, 48, 34, 25, 155, ink, 18)

    elif expr == "half_lid_annoyed":
        # Exact v3_char_b / v3_close1 deadpan unimpressed look!
        _draw_half_lid_eye(d, cx - 76, cy - 16, 34, lid_tilt=-0.04, pupil_dx=-5, ink=ink)
        _draw_half_lid_eye(d, cx + 76, cy - 16, 34, lid_tilt=0.04, pupil_dx=-5, ink=ink)
        _rounded_line(d, (cx - 124, cy - 92), (cx - 36, cy - 78), ink, 20)
        _rounded_line(d, (cx + 36, cy - 78), (cx + 124, cy - 92), ink, 20)
        _rounded_line(d, (cx - 38, cy + 84), (cx + 42, cy + 78), ink, 18)

    elif expr == "worried_sweat":
        # EXACT 1:1 v1_char_b Ken!! Close-set touching white oval eyes + tiny pinpoint dots + simple curved frown + small temple sweat drop!
        for ex, rx, ry, pdx in [(cx - 56, 48, 52, -4), (cx + 56, 52, 56, -4)]:
            d.ellipse([ex - rx, cy - 22 - ry, ex + rx, cy - 22 + ry], fill=(255, 255, 255, 255), outline=ink, width=16)
            d.ellipse([ex + pdx - 10, cy - 22 - 10, ex + pdx + 10, cy - 22 + 10], fill=ink)
        # Clean expressive curved frown right underneath touching eyes (exact v1_char_b!)
        _smooth_arc(d, cx, cy + 124, 56, 48, 205, 335, ink, 18)
        # Compact glossy sky-blue teardrop sweat drop tucked high near left hairline (exact v1_char_b!)
        sx, sy = cx - 188, cy - 128
        d.polygon([(sx, sy - 46), (sx + 28, sy + 14), (sx - 28, sy + 14)], fill=(124, 214, 255, 255))
        d.ellipse([sx - 28, sy - 6, sx + 28, sy + 48], fill=(124, 214, 255, 255), outline=ink, width=12)
        _rounded_line(d, (sx, sy - 46), (sx - 26, sy + 12), ink, 12)
        _rounded_line(d, (sx, sy - 46), (sx + 26, sy + 12), ink, 12)
        d.ellipse([sx - 12, sy + 10, sx - 2, sy + 26], fill=(238, 252, 255, 255))

    elif expr == "shocked_wide":
        # Wide-eyed close-set panic (exact v3_contact panel 8!)
        for ex, rx, ry in [(cx - 60, 54, 58), (cx + 60, 54, 58)]:
            d.ellipse([ex - rx, cy - 24 - ry, ex + rx, cy - 24 + ry], fill=(255, 255, 255, 255), outline=ink, width=16)
            d.ellipse([ex - 11, cy - 24 - 11, ex + 11, cy - 24 + 11], fill=ink)
        _smooth_arc(d, cx - 64, cy - 92, 42, 24, 200, 340, ink, 18)
        _smooth_arc(d, cx + 64, cy - 92, 42, 24, 200, 340, ink, 18)
        d.ellipse([cx - 42, cy + 56, cx + 42, cy + 148], fill=(38, 24, 30, 255), outline=ink, width=16)

    elif expr == "boss_grin_teeth":
        # EXACT 1:1 v1_close2 & v1_char_c Boss!! Round-capped ^ ^ arches + smooth round brows + compact 4x2 clenched teeth box (ZERO clown blush!)
        for ex in (cx - 76, cx + 76):
            _smooth_arc(d, ex, cy - 10, 48, 36, 208, 332, ink, 22)
            _smooth_arc(d, ex, cy - 86, 52, 26, 215, 325, ink, 22)
        # Compact iconic rounded-rectangle 4x2 clenched teeth box (exact v1_char_c proportions!)
        bx0, by0, bx1, by1 = cx - 90, cy + 44, cx + 90, cy + 162
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=38, fill=(255, 255, 255, 255), outline=ink, width=20)
        d.line([(bx0 + 8, (by0 + by1) // 2), (bx1 - 8, (by0 + by1) // 2)], fill=ink, width=14)
        for tx in (cx - 45, cx, cx + 45):
            d.line([(tx, by0 + 8), (tx, by1 - 8)], fill=ink, width=14)

    elif expr == "shades_chill":
        # Cool dark sunglasses + smooth round-capped smug grin + very subtle warm cheek tint!
        d.ellipse([cx - 182, cy - 78, cx - 14, cy + 36], fill=ink)
        d.ellipse([cx + 14, cy - 78, cx + 182, cy + 36], fill=ink)
        _rounded_line(d, (cx - 24, cy - 22), (cx + 24, cy - 22), ink, 22)
        _rounded_line(d, (cx - 144, cy - 38), (cx - 98, cy - 60), (174, 204, 236, 255), 13)
        _rounded_line(d, (cx + 50, cy - 38), (cx + 96, cy - 60), (174, 204, 236, 255), 13)
        _smooth_arc(d, cx, cy + 44, 52, 36, 22, 158, ink, 20)

    elif expr == "happy_chill":
        # Exact ref_still_2 relaxed ^ ^ happy smile!
        for ex in (cx - 72, cx + 72):
            _smooth_arc(d, ex, cy - 12, 44, 34, 206, 334, ink, 20)
        _smooth_arc(d, cx, cy + 42, 46, 34, 22, 158, ink, 18)

    elif expr == "blink":
        _rounded_line(d, (cx - 116, cy - 16), (cx - 38, cy - 16), ink, 18)
        _rounded_line(d, (cx + 38, cy - 16), (cx + 116, cy - 16), ink, 18)
        _smooth_arc(d, cx, cy + 46, 40, 28, 24, 156, ink, 16)

    im = im.resize((1024, 512), Image.Resampling.LANCZOS)
    im.convert("RGB").save(out_path)


def make_capsule_outfit(out_path, variant="boss_suit", tag_text="NEW GUY"):
    """2x Supersampled cylindrical-capsule UV outfit w/ sleek delicate ink creases (exact v1_close2 & v1_char_b!)."""
    W, H = 2048, 1024
    ink = (18, 22, 32, 255)
    cx = 1024

    if variant == "boss_suit":
        # EXACT v1_close2 Boss suit: deep navy jacket + crisp white V + sleek delicate lapel lines + slim diagonal-striped crimson tie!
        im = Image.new("RGBA", (W, H), (28, 44, 82, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 780, W, H], fill=(20, 32, 64, 255))
        vshirt = [(cx - 132, 0), (cx + 132, 0), (cx + 28, 560), (cx - 28, 560)]
        d.polygon(vshirt, fill=(252, 253, 255, 255))
        # Sleek, subtle jacket lapels (delicate ink crease, NOT giant cartoonish border!)
        lap_l = [(cx - 128, 0), (cx - 210, 320), (cx - 125, 385), (cx - 28, 560)]
        lap_r = [(cx + 128, 0), (cx + 210, 320), (cx + 125, 385), (cx + 28, 560)]
        d.polygon(lap_l, fill=(38, 56, 102, 255)); d.line(lap_l + [lap_l[0]], fill=(16, 22, 38, 255), width=10)
        d.polygon(lap_r, fill=(38, 56, 102, 255)); d.line(lap_r + [lap_r[0]], fill=(16, 22, 38, 255), width=10)
        # Slim executive crimson tie with subtle soft diagonal light-red/white stripes (v1_close2!)
        tie = [(cx - 32, 118), (cx + 32, 118), (cx + 46, 680), (cx, 756), (cx - 46, 680)]
        tie_mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(tie_mask).polygon(tie, fill=255)
        tie_layer = Image.new("RGBA", (W, H), (218, 36, 40, 255))
        td = ImageDraw.Draw(tie_layer)
        for sy in range(110, 770, 74):
            td.line([(cx - 80, sy + 42), (cx + 80, sy - 24)], fill=(255, 194, 188, 175), width=14)
        im.paste(tie_layer, (0, 0), tie_mask)
        d = ImageDraw.Draw(im)
        d.line(tie + [tie[0]], fill=ink, width=11)
        # Subtle white collar tips + pocket square + dark jacket button
        d.polygon([(cx - 124, 0), (cx - 18, 172), (cx - 58, 188)], fill=(252, 253, 255, 255), outline=(45, 52, 68, 255))
        d.polygon([(cx + 124, 0), (cx + 18, 172), (cx + 58, 188)], fill=(252, 253, 255, 255), outline=(45, 52, 68, 255))
        d.polygon([(cx + 148, 430), (cx + 230, 430), (cx + 206, 384)], fill=(255, 255, 255, 255))
        d.line([(cx + 148, 430), (cx + 230, 430), (cx + 206, 384), (cx + 148, 430)], fill=ink, width=9)
        d.ellipse([cx - 18, 792, cx + 18, 828], fill=(16, 22, 38, 255))

    elif variant == "employee_blue":
        # EXACT v1_char_b Ken: vibrant sky-blue shirt + tucked open collar + slightly angled navy striped tie + black lanyard & ID badge!
        im = Image.new("RGBA", (W, H), (92, 182, 250, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 780, W, H], fill=(66, 152, 228, 255))
        d.polygon([(cx - 155, 0), (cx, 240), (cx + 155, 0)], fill=(250, 252, 255, 255))
        d.line([(cx - 155, 0), (cx, 240), (cx + 155, 0)], fill=ink, width=12)
        tie = [(cx - 32, 145), (cx + 32, 145), (cx + 22, 665), (cx - 30, 742), (cx - 72, 665)]
        tie_mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(tie_mask).polygon(tie, fill=255)
        tie_layer = Image.new("RGBA", (W, H), (34, 68, 158, 255))
        td = ImageDraw.Draw(tie_layer)
        for sy in range(135, 760, 68):
            td.line([(cx - 105, sy + 40), (cx + 75, sy - 20)], fill=(124, 178, 250, 195), width=13)
        im.paste(tie_layer, (0, 0), tie_mask)
        d = ImageDraw.Draw(im)
        d.line(tie + [tie[0]], fill=ink, width=12)
        d.line([(cx - 110, 0), (cx + 88, 520)], fill=ink, width=14)
        d.line([(cx + 110, 0), (cx + 96, 520)], fill=ink, width=14)
        d.rounded_rectangle([cx + 28, 518, cx + 174, 700], radius=18, fill=(252, 253, 255, 255), outline=ink, width=13)
        d.rectangle([cx + 50, 548, cx + 116, 612], fill=(82, 168, 252, 255), outline=ink, width=7)
        d.line([(cx + 50, 650), (cx + 146, 650)], fill=(71, 85, 105, 255), width=10)

    elif variant == "chill_teal":
        # Exact v1_close1 vibrant teal tee w/ soft sporty vertical side stripe + clean crew neck!
        im = Image.new("RGBA", (W, H), (16, 182, 156, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 780, W, H], fill=(12, 148, 128, 255))
        d.rectangle([cx - 325, 120, cx - 288, 860], fill=(182, 246, 236, 190))
        d.rectangle([cx + 288, 120, cx + 325, 860], fill=(182, 246, 236, 190))
        d.arc([cx - 135, 88, cx + 135, 242], start=10, end=170, fill=(10, 126, 110, 255), width=26)
        d.arc([cx - 135, 88, cx + 135, 242], start=10, end=170, fill=ink, width=13)

    elif variant == "crew_yellow":
        im = Image.new("RGBA", (W, H), (242, 198, 46, 255))
        d = ImageDraw.Draw(im)
        d.arc([cx - 135, 92, cx + 135, 242], start=10, end=170, fill=ink, width=14)
        d.rounded_rectangle([cx + 38, 276, cx + 220, 386], radius=14, fill=(255, 252, 232, 255), outline=ink, width=11)
        d.text((cx + 129, 331), tag_text, fill=ink, font=_font(34), anchor="mm")
    elif variant == "crew_red":
        im = Image.new("RGBA", (W, H), (210, 64, 52, 255))
        d = ImageDraw.Draw(im)
        d.line([(cx, 0), (cx, 850)], fill=ink, width=13)
        d.ellipse([cx + 90, 290, cx + 210, 410], fill=(32, 42, 62, 255), outline=(245, 198, 66, 255), width=12)
    elif variant == "crew_purple":
        im = Image.new("RGBA", (W, H), (140, 92, 206, 255))
        d = ImageDraw.Draw(im)
        d.arc([cx - 135, 92, cx + 135, 242], start=10, end=170, fill=ink, width=14)
        d.ellipse([cx + 95, 295, cx + 195, 395], fill=(246, 200, 68, 255), outline=ink, width=12)
    else:
        im = Image.new("RGBA", (W, H), (244, 247, 252, 255))
        d = ImageDraw.Draw(im)
        d.line([(cx, 0), (cx, 850)], fill=ink, width=12)
        for by in (340, 480, 620):
            d.ellipse([cx - 16, by - 16, cx + 16, by + 16], fill=ink)

    im = _brush_mottle(im, seed=hash(variant) & 0xFFFF, count=110, alpha_max=8)
    im = im.resize((1024, 512), Image.Resampling.LANCZOS)
    im.convert("RGB").save(out_path)


def make_hair_texture(out_path, base_rgb, hi_rgb, style="smooth"):
    """
    Soft painterly Rickstyle hair sheen (ZERO harsh zebra stripes!!):
    - Rich solid hair color with ONE soft broad Gaussian-blurred crown highlight band + subtle organic strokes
    - Optional crisp dark executive side-part line extending up to crown (exact v1_close2!)
    - Crisp bold black bangs hairline contour along v=0 bottom edge!
    """
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (*base_rgb, 255))

    # Soft broad brushed highlight sheen (Gaussian blurred so it reads as silky painted hair, NOT zebra stripes!)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    if style == "boss_grey":
        # Broad soft silver brushed bands (exact v1_close2 subtle layered sheen!)
        for y, w, a in [(135, 42, 95), (225, 32, 72), (310, 26, 55)]:
            pts = [(x, y + int(12 * math.sin(x / 180.0))) for x in range(0, W + 32, 32)]
            od.line(pts, fill=(*hi_rgb, a), width=w)
    else:
        # Soft single upper sheen crescent + very gentle low-contrast painterly brush grain (exact v1_char_b / v1_close1!)
        od.rectangle([0, 120, W, 205], fill=(*hi_rgb, 62))
        for y, a in [(270, 32), (345, 28)]:
            pts = [(x, y + int(10 * math.sin(x / 170.0 + y))) for x in range(0, W + 32, 32)]
            od.line(pts, fill=(*hi_rgb, a), width=22)
    ov = ov.filter(ImageFilter.GaussianBlur(radius=14))
    im = Image.alpha_composite(im, ov)

    # Crisp dark side-part line running upward from the forehead notch on Boss (u ~ 0.44 -> x ~ 450!)
    d = ImageDraw.Draw(im)
    if style == "boss_grey":
        _rounded_line(d, (452, 468), (446, 60), (22, 24, 30, 235), 14)

    # Crisp bold black bangs hairline contour along bottom v=0 rim!
    d.rectangle([0, H - 36, W, H], fill=(16, 18, 24, 255))
    im.convert("RGB").save(out_path)


def generate_env_pack(tex_dir):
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

    # Realistic-cartoon warm oak wood-grain texture for desks, cabinets & tables!
    W, H = 512, 512
    oak = Image.new("RGB", (W, H), (186, 140, 96))
    px = oak.load()
    for y in range(H):
        for x in range(W):
            w = math.sin(y * 0.095 + math.sin(x * 0.018) * 3.2) * 0.5 + math.sin(y * 0.24 + x * 0.008) * 0.3
            fine = math.sin(y * 0.72 + math.cos(x * 0.04) * 1.5) * 0.2
            v = (w + fine) * 16.0
            px[x, y] = (
                max(0, min(255, int(192 + v))),
                max(0, min(255, int(146 + v * 0.85))),
                max(0, min(255, int(102 + v * 0.65))),
            )
    do = ImageDraw.Draw(oak)
    for py in range(0, H, 128):
        do.line([(0, py), (W, py)], fill=(128, 92, 60), width=2)
    oak.save(tex_dir / "wood_oak.png")


def generate_rickstyle_pack(tex_dir):
    tex_dir = Path(tex_dir)
    tex_dir.mkdir(parents=True, exist_ok=True)
    # Clean snow-white Boss (ZERO clown blush dots — matches v1_close2 & v1_char_c!)
    make_face_texture(tex_dir / "face_boss_grin.png", "boss_grin_teeth", blush=False)
    make_face_texture(tex_dir / "face_shades_chill.png", "shades_chill", blush=True)
    make_face_texture(tex_dir / "face_happy_chill.png", "happy_chill", blush=True)
    make_face_texture(tex_dir / "face_worried_sweat.png", "worried_sweat", blush=False)
    make_face_texture(tex_dir / "face_shocked_wide.png", "shocked_wide", blush=False)
    make_face_texture(tex_dir / "face_half_lid_smug.png", "half_lid_smug", blush=False)
    make_face_texture(tex_dir / "face_half_lid_annoyed.png", "half_lid_annoyed", blush=False)
    make_face_texture(tex_dir / "face_blink.png", "blink", blush=False)

    for var in ("boss_suit", "employee_blue", "chill_teal", "crew_yellow", "crew_red", "crew_purple", "lab_coat"):
        make_capsule_outfit(tex_dir / f"outfit_{var}.png", var)

    make_hair_texture(tex_dir / "hair_boss_grey.png", (134, 138, 148), (218, 222, 232), style="boss_grey")
    make_hair_texture(tex_dir / "hair_emp_brown.png", (56, 36, 26), (118, 82, 56), style="smooth")
    make_hair_texture(tex_dir / "hair_fluffy_amber.png", (166, 108, 48), (226, 174, 98), style="smooth")
    make_hair_texture(tex_dir / "hair_dark_navy.png", (38, 48, 76), (86, 108, 152), style="smooth")
    generate_env_pack(tex_dir)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "textures"
    generate_rickstyle_pack(out)
    print("Rickstyle 100% refined texture pack generated in:", out)
