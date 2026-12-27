"""Generate a handcrafted, zone-mapped 32x32 pear-shaped chibi loaf cat atlas.

Hero poses are authored as crisp 32x32 ASCII pixel grids so silhouettes,
1-pixel dark outlines, flat 2-3 tone shading, whiskers, w-mouth, and stubby
tucked paws stay razor-sharp with zero noisy pixels.

Outputs:
  assets/cat/cat.png  -- packed RGBA sprite atlas + eyekit at bottom
  assets/cat/cat.json -- v2 metadata matching SondeR Cat's CatArt loader

Zone placeholder colors (replaced dynamically at runtime by skins/*.json):
  K outline           #1E1E2E
  B primary_fur       #FF00FF
  b primary_shadow    #CC00CC
  h primary_hi        #FF80FF
  S secondary_pattern #00FFFF
  s secondary_shadow  #00CCCC
  W belly_paws        #FFFF00
  Z inner_ear         #FF88AA
  E eye_white         #FCFCFC
  P eye_color         #0000FF
  N nose_blush        #FF4466
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "cat"

ZONES = {
    ".": (0, 0, 0, 0),            # transparent
    "K": (30, 30, 46, 255),       # outline
    "B": (255, 0, 255, 255),      # primary_fur
    "b": (204, 0, 204, 255),      # primary_shadow
    "h": (255, 128, 255, 255),    # primary_hi
    "S": (0, 255, 255, 255),      # secondary_pattern
    "s": (0, 204, 204, 255),      # secondary_shadow
    "W": (255, 255, 0, 255),      # belly_paws
    "Z": (255, 136, 170, 255),    # inner_ear
    "E": (252, 252, 252, 255),    # eye_white
    "P": (0, 0, 255, 255),        # eye_color (2x2 dot eye / pupil)
    "N": (255, 68, 102, 255),     # nose_blush
    # Neutral prop colors (kept consistent across skins)
    "d": (74, 78, 90, 255),       # prop dark
    "m": (140, 146, 164, 255),    # prop mid
    "l": (230, 232, 238, 255),    # prop light
    "a": (102, 184, 255, 255),    # prop accent
    "g": (255, 214, 102, 255),    # prop gold/flame
    "r": (235, 92, 92, 255),      # prop red/flame
    "o": (255, 162, 66, 255),     # prop orange
    "p": (248, 244, 230, 255),    # paper / scroll
    "t": (110, 145, 98, 255),     # tactical helmet green
    "T": (72, 96, 64, 255),       # tactical helmet dark
}

W, H = 32, 32


def parse_grid(rows: list[str]) -> list[list[str]]:
    assert len(rows) == H, f"Expected {H} rows, got {len(rows)}"
    out = []
    for i, r in enumerate(rows):
        assert len(r) == W, f"Row {i} has len {len(r)}, expected {W}: {r!r}"
        out.append(list(r))
    return out


def copy_grid(g):
    return [row[:] for row in g]


def put(g, x: int, y: int, ch: str):
    if 0 <= y < H and 0 <= x < W:
        g[y][x] = ch


def get(g, x: int, y: int) -> str:
    if 0 <= y < H and 0 <= x < W:
        return g[y][x]
    return "."


def fill_rect(g, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(g, x, y, ch)


def add_outline(g, color="K"):
    to_mark = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != ".":
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H:
                    c = g[ny][nx]
                    if c != "." and c != color:
                        to_mark.append((x, y))
                        break
    for x, y in to_mark:
        g[y][x] = color


def overlay_props(g, fn):
    out = copy_grid(g)
    fn(out)
    return out


# =====================================================================
# HERO POSE: Chunky pear-shaped sitting loaf facing forward (32x32)
#   * Wide slightly rounded head with small pointed ears on top
#   * 2x2 dark dot eyes (with 3x3 tracking box at left=(9,11), right=(19,11))
#   * Tiny pink nose + cute w mouth + rosy cheek pixels
#   * 2 horizontal whisker pixels sticking out on EACH side of face
#   * Plump pear body (narrower at neck, wider at bottom)
#   * Two tiny stubby front paws tucked together at the base
#   * Small curved tail curling up on the right side
#   * Crisp 1px dark outline & flat 2-3 tone shading
# =====================================================================
SIT_A = parse_grid([
    "................................",
    "................................",
    "................................",
    "................................",
    ".......KK............KK.........",
    "......KBBK..........KBBK........",
    ".....KBZBBK..KKKK..KBZBKK.......",
    ".....KBZZBBKKBhhBKKBBZZBK.......",
    "....KBBZBBBBBSBBSSBBBBZBBK......",
    "....KBBBBBBBSBSSBSSBBBBBBK......",
    "....KBBBBBBBBBBBBBBBBBBBBK......",
    "...KBBBBBEEEBBBBBBEEEBBBBBK.....",
    "..KKBBBBBEPPBBBBBBBEPPBBBBKK....",
    "...KBBBBBBPPBBBBBBBPPBBBBBK.....",
    "..KKBNNBBBBBBBBBBBBBBBBNNBKK....",
    "...KBBBBBBBBBWWNNWWBBBBBBBK.....",
    "....KBBBBBBBBWKWKWBBBBBBBK......",
    ".....KbbBBBBBBWWWWBBBBBbbK......",
    ".....KBBBBBBBBWWWWBBBBBBBK......",
    "....KBBBBBBBBBWWWWBBBBBBBBK.....",
    "....KSSBWWBBBBWWWWBBBBWWBSK.....",
    "...KBBBBBBBBBBWWWWBBBBBBBBBK..K.",
    "...KBBBBBBBBBBWWWWBBBBBBBBBK.KBK",
    "...KBBbBBBBBBBWWWWBBBBBBBbbKKBSK",
    "...KbbBBBBBBBBBBBBBBBBBBBbbKBBK.",
    "...KbbBBBBBBWWKKKKWWBBBBBbbKBBK.",
    "....KbbBBBBKWWBBBBWWKBBBbbKBBK..",
    ".....KbbBBBKKKKKKKKKKBBbbKBBK...",
    "......KKKKKKKKKKKKKKKKKKKKKK....",
    "................................",
    "................................",
    "................................",
])

# Fix symmetry on mouth, cheeks, eye sockets, and tail cleanly:
SIT_A = parse_grid([
    "................................",
    "................................",
    "................................",
    "................................",
    ".......KK............KK.........",
    "......KhhK..........KhhK........",
    ".....KBZBBK..KKKK..KBBZBK.......",
    ".....KBZZBBKKBhhBKKBBZZBK.......",
    "....KBBZBBBBBSBBSSBBBBZBBK......",
    "....KBBBBBBBSBBSSBBBSBBBBK......",
    "....KBBBBBBBBBBBBBBBBBBBBK......",
    "...KBBBBBBEEEBBBBEEEBBBBBBK.....",
    ".KKKBBBBBBBEPBBBBBEPBBBBBBKKK...",
    "...KBBBBBBBPPBBBBBPPBBBBBBK.....",
    ".KKKBBBBNNBBBBNNBBBBNNBBBBKKK...",
    "...KBBBBBBBBBKWWKBBBBBBBBBK.....",
    "....KbbBBBBBBWWWWBBBBBBbbK......",
    ".....KbbBBBBWWWWWWBBBBbbK.......",
    ".....KBBBBBBWWWWWWBBBBBBBK......",
    "....KBBBBBBBWWWWWWBBBBBBBBK.....",
    "....KSBBBBBBWWWWWWBBBBBBBSK.....",
    "...KSSBBBBBBWWWWWWBBBBBBBSSK..K.",
    "...KBBBBBBBBWWWWWWBBBBBBBBBK.KBK",
    "...KBBBBBBBBWWWWWWBBBBBBBBBK.KSK",
    "...KbbBBBBBBWWWWWWBBBBBBBbbKKBBK",
    "...KbbBBBBBBWWKKKKWWBBBBBbbKBBK.",
    "....KbbBBBBKWWK..KWWKBBBbbKBBK..",
    ".....KbbBBBKKKK..KKKKBBbbKBBK...",
    "......KKKKKKKKKKKKKKKKKKKKKK....",
    "................................",
    "................................",
    "................................",
])

# Re-author SIT_A mathematically row-by-row for 100% pixel perfection!
def make_sit_loaf(
    tail_up: bool = True,
    eyes: str = "open",
    mouth: str = "w",
    paw_lick: bool = False,
    paw_wave: bool = False,
    crouch: int = 0,
):
    g = [["." for _ in range(W)] for _ in range(H)]
    cx = 14  # slightly left of center so the cute curled tail on the right balances the 32px frame!
    dy = crouch

    # --- 1. Plump pear-shaped sitting body (rows 16..27) ---
    # Narrower at neck (y=16), wider and rounder at bottom (y=23..26)
    body_rows = [
        (16, 6),
        (17, 7),
        (18, 7),
        (19, 8),
        (20, 8),
        (21, 9),
        (22, 9),
        (23, 9),
        (24, 9),
        (25, 8),
        (26, 8),
        (27, 7),
    ]
    for y, hw in body_rows:
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y + dy, "B")

    # Flat bottom + lower-side shading (clean 2-tone loaf feel)
    for y in range(24, 28):
        for x in range(cx - 9, cx + 10):
            if get(g, x, y + dy) == "B":
                # soft shadow band along lower sides & bottom
                if y == 27 or x <= cx - 7 or x >= cx + 7:
                    put(g, x, y + dy, "b")

    # Subtle side tabby stripes on the plump body
    for sy in (20, 22):
        put(g, cx - 8, sy + dy, "S")
        put(g, cx - 7, sy + dy, "S")
        put(g, cx + 7, sy + dy, "S")
        put(g, cx + 8, sy + dy, "S")

    # Soft white belly bib
    belly_rows = [
        (17, 2),
        (18, 3),
        (19, 3),
        (20, 4),
        (21, 4),
        (22, 4),
        (23, 4),
        (24, 3),
        (25, 2),
    ]
    for y, hw in belly_rows:
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y + dy, "W")

    # Two tiny stubby front paws tucked together at the base (y=25..27)
    for x in (cx - 4, cx - 3, cx - 2):
        put(g, x, 26 + dy, "W")
        put(g, x, 27 + dy, "W")
    put(g, cx - 3, 25 + dy, "W")
    for x in (cx + 2, cx + 3, cx + 4):
        put(g, x, 26 + dy, "W")
        put(g, x, 27 + dy, "W")
    put(g, cx + 3, 25 + dy, "W")
    # Crisp 1px separator between tucked paws
    put(g, cx, 26 + dy, "K")
    put(g, cx, 27 + dy, "K")
    put(g, cx - 1, 27 + dy, "W")
    put(g, cx + 1, 27 + dy, "W")

    # Small curved tail curling up on the right side
    if tail_up:
        tail = [
            (cx + 9, 25 + dy, "B"),
            (cx + 10, 25 + dy, "B"),
            (cx + 11, 24 + dy, "S"),
            (cx + 12, 23 + dy, "B"),
            (cx + 12, 22 + dy, "B"),
            (cx + 12, 21 + dy, "S"),
            (cx + 11, 20 + dy, "S"),
            (cx + 10, 20 + dy, "S"),
        ]
    else:
        tail = [
            (cx + 9, 26 + dy, "B"),
            (cx + 10, 26 + dy, "B"),
            (cx + 11, 25 + dy, "S"),
            (cx + 12, 24 + dy, "B"),
            (cx + 12, 23 + dy, "S"),
            (cx + 11, 22 + dy, "S"),
        ]
    for tx, ty, tc in tail:
        put(g, tx, ty, tc)
        if tc != "S":
            put(g, tx, ty + 1, "b")

    # --- 2. Wide, slightly rounded head (rows 7..16) ---
    head_rows = [
        (7, 6),
        (8, 8),
        (9, 9),
        (10, 10),
        (11, 10),
        (12, 10),
        (13, 10),
        (14, 9),
        (15, 8),
        (16, 6),
    ]
    for y, hw in head_rows:
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y + dy, "B")

    # Small pointed ears on top (rows 4..7)
    # Left ear
    put(g, cx - 7, 4 + dy, "B")
    put(g, cx - 8, 5 + dy, "B")
    put(g, cx - 7, 5 + dy, "Z")
    put(g, cx - 6, 5 + dy, "B")
    put(g, cx - 8, 6 + dy, "B")
    put(g, cx - 7, 6 + dy, "Z")
    put(g, cx - 6, 6 + dy, "Z")
    put(g, cx - 5, 6 + dy, "B")
    put(g, cx - 7, 7 + dy, "Z")
    put(g, cx - 6, 7 + dy, "Z")
    # Right ear
    put(g, cx + 7, 4 + dy, "B")
    put(g, cx + 6, 5 + dy, "B")
    put(g, cx + 7, 5 + dy, "Z")
    put(g, cx + 8, 5 + dy, "B")
    put(g, cx + 5, 6 + dy, "B")
    put(g, cx + 6, 6 + dy, "Z")
    put(g, cx + 7, 6 + dy, "Z")
    put(g, cx + 8, 6 + dy, "B")
    put(g, cx + 6, 7 + dy, "Z")
    put(g, cx + 7, 7 + dy, "Z")

    # Soft flat top highlight on crown (clean, no noise)
    for x in range(cx - 4, cx + 5):
        put(g, x, 7 + dy, "h")

    # Chin shadow line separating head from plump neck
    for x in range(cx - 5, cx + 6):
        put(g, x, 16 + dy, "b")

    # Cute tabby forehead 'M' stripes
    for x in (cx - 2, cx, cx + 2):
        put(g, x, 8 + dy, "S")
        put(g, x, 9 + dy, "S")
    put(g, cx, 10 + dy, "S")

    # Soft white muzzle cushion under nose
    for x in range(cx - 2, cx + 3):
        put(g, x, 14 + dy, "W")
    for x in range(cx - 1, cx + 2):
        put(g, x, 15 + dy, "W")

    # Eyes (simple chunky 2x2 dot eyes inside 3x3 socket for eye tracking)
    ey = 11 + dy
    lx, rx = cx - 5, cx + 3  # 3px wide: [9..11] and [17..19], compact chibi spacing!
    eyes_meta = []
    if eyes == "open":
        for ex in (lx, rx):
            fill_rect(g, ex, ey, ex + 2, ey + 2, "E")
            # Default 2x2 dark dot pupil with tiny crisp corner sparkle
            fill_rect(g, ex, ey + 1, ex + 1, ey + 2, "P")
            put(g, ex + 1, ey, "P")
            put(g, ex, ey, "E")  # tiny specular catchlight
            eyes_meta.append({"x": ex, "y": ey, "w": 3, "h": 3})
    elif eyes == "wide":
        for ex in (lx, rx):
            fill_rect(g, ex, ey, ex + 2, ey + 2, "E")
            fill_rect(g, ex, ey, ex + 1, ey + 1, "P")
            eyes_meta.append({"x": ex, "y": ey, "w": 3, "h": 3})
    elif eyes == "half":
        for ex in (lx, rx):
            put(g, ex, ey + 1, "K")
            put(g, ex + 1, ey + 1, "K")
            put(g, ex + 2, ey + 1, "K")
            put(g, ex + 1, ey + 2, "P")
    elif eyes == "blink":
        for ex in (lx, rx):
            put(g, ex, ey + 2, "K")
            put(g, ex + 1, ey + 2, "K")
            put(g, ex + 2, ey + 2, "K")
    elif eyes == "happy":
        for ex in (lx, rx):
            put(g, ex, ey + 2, "K")
            put(g, ex + 1, ey + 1, "K")
            put(g, ex + 2, ey + 2, "K")
    elif eyes == "sleep":
        for ex in (lx, rx):
            put(g, ex, ey + 1, "K")
            put(g, ex + 1, ey + 2, "K")
            put(g, ex + 2, ey + 1, "K")

    # Tiny pink nose + cute dainty 'w' mouth
    put(g, cx, 13 + dy, "N")
    if mouth == "w":
        put(g, cx - 1, 14 + dy, "K")
        put(g, cx + 1, 14 + dy, "K")
    elif mouth == "yawn":
        fill_rect(g, cx - 1, 14 + dy, cx + 1, 15 + dy, "N")
        put(g, cx, 15 + dy, "K")
    elif mouth == "o":
        put(g, cx, 14 + dy, "K")
        put(g, cx, 15 + dy, "N")

    # Rosy cheek blush pixels
    put(g, cx - 8, 13 + dy, "N")
    put(g, cx - 7, 13 + dy, "N")
    put(g, cx + 7, 13 + dy, "N")
    put(g, cx + 8, 13 + dy, "N")

    # Optional grooming / wave paw
    if paw_lick:
        fill_rect(g, cx - 3, 15 + dy, cx - 1, 17 + dy, "W")
        put(g, cx - 1, 15 + dy, "N")
    elif paw_wave:
        fill_rect(g, cx - 9, 17 + dy, cx - 7, 19 + dy, "W")

    # Crisp 1-pixel dark outline around the silhouette
    add_outline(g, "K")

    # 2 horizontal whisker pixels sticking out on EACH side of the face!
    # (Added AFTER outline so they stick cleanly out into space.)
    put(g, cx - 12, 11 + dy, "K")
    put(g, cx - 13, 11 + dy, "K")
    put(g, cx - 12, 13 + dy, "K")
    put(g, cx - 13, 13 + dy, "K")
    put(g, cx + 12, 11 + dy, "K")
    put(g, cx + 13, 11 + dy, "K")
    put(g, cx + 12, 13 + dy, "K")
    put(g, cx + 13, 13 + dy, "K")

    return g, eyes_meta, 29, float(cx)


def make_sleep_loaf(mid: bool = False):
    """Cozy curled sleeping loaf matching the chubby pear proportions."""
    g = [["." for _ in range(W)] for _ in range(H)]
    dy = 0 if not mid else -1
    # Wide plump loaf body (rows 18..27)
    rows = [
        (17, 7),
        (18, 9),
        (19, 10),
        (20, 11),
        (21, 11),
        (22, 11),
        (23, 11),
        (24, 11),
        (25, 10),
        (26, 9),
        (27, 8),
    ]
    cx = 15
    for y, hw in rows:
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y + dy, "B")
    # Flat bottom shade
    for x in range(cx - 10, cx + 11):
        if get(g, x, 26 + dy) == "B":
            put(g, x, 26 + dy, "b")
        if get(g, x, 27 + dy) == "B":
            put(g, x, 27 + dy, "b")
    # Soft top highlight
    for x in range(cx - 4, cx + 6):
        put(g, x, 17 + dy, "h")
    # Back tabby stripes
    for sx in (cx + 2, cx + 5, cx + 8):
        for sy in range(18, 22):
            if get(g, sx, sy + dy) == "B":
                put(g, sx, sy + dy, "S")
    # Small tucked ears on the left side of the loaf
    put(g, 7, 14 + dy, "B")
    put(g, 6, 15 + dy, "B")
    put(g, 7, 15 + dy, "Z")
    put(g, 8, 15 + dy, "B")
    put(g, 13, 14 + dy, "B")
    put(g, 12, 15 + dy, "B")
    put(g, 13, 15 + dy, "Z")
    put(g, 14, 15 + dy, "B")
    # Forehead stripes
    put(g, 9, 17 + dy, "S")
    put(g, 11, 17 + dy, "S")
    # Closed sleepy arc eyes
    put(g, 7, 21 + dy, "K")
    put(g, 8, 22 + dy, "K")
    put(g, 9, 21 + dy, "K")
    put(g, 12, 21 + dy, "K")
    put(g, 13, 22 + dy, "K")
    put(g, 14, 21 + dy, "K")
    # Tiny pink nose + blush
    put(g, 10, 22 + dy, "N")
    put(g, 6, 22 + dy, "N")
    put(g, 15, 22 + dy, "N")
    # Tucked white paw
    fill_rect(g, 10, 26 + dy, 13, 27 + dy, "W")
    # Wrapped tail tip on right
    for tx in range(21, 25):
        put(g, tx, 25 + dy, "S" if tx % 2 else "B")
    add_outline(g, "K")
    return g, [], 29, 15.0


def make_peek_loaf():
    """Cute wide head peeking over the bottom edge with tiny tucked paws."""
    g = [["." for _ in range(W)] for _ in range(H)]
    cx = 15
    head_rows = [
        (21, 6),
        (22, 8),
        (23, 9),
        (24, 10),
        (25, 10),
        (26, 10),
        (27, 10),
        (28, 10),
    ]
    for y, hw in head_rows:
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y, "B")
    # Pointed ears
    put(g, cx - 7, 18, "B")
    put(g, cx - 8, 19, "B")
    put(g, cx - 7, 19, "Z")
    put(g, cx - 6, 19, "B")
    put(g, cx - 7, 20, "Z")
    put(g, cx + 7, 18, "B")
    put(g, cx + 6, 19, "B")
    put(g, cx + 7, 19, "Z")
    put(g, cx + 8, 19, "B")
    put(g, cx + 7, 20, "Z")
    for x in range(cx - 4, cx + 5):
        put(g, x, 21, "h")
    for x in (cx - 2, cx, cx + 2):
        put(g, x, 22, "S")
    # 3x3 eyes
    lx, rx, ey = cx - 6, cx + 4, 24
    eyes_meta = []
    for ex in (lx, rx):
        fill_rect(g, ex, ey, ex + 2, ey + 2, "E")
        fill_rect(g, ex, ey, ex + 1, ey + 1, "P")
        eyes_meta.append({"x": ex, "y": ey, "w": 3, "h": 3})
    put(g, cx, 26, "N")
    put(g, cx - 8, 26, "N")
    put(g, cx + 8, 26, "N")
    # Stubby paws gripping edge
    fill_rect(g, cx - 8, 27, cx - 6, 28, "W")
    fill_rect(g, cx + 6, 27, cx + 8, 28, "W")
    add_outline(g, "K")
    # Whiskers
    put(g, cx - 12, 24, "K")
    put(g, cx - 13, 24, "K")
    put(g, cx - 12, 26, "K")
    put(g, cx - 13, 26, "K")
    put(g, cx + 12, 24, "K")
    put(g, cx + 13, 24, "K")
    put(g, cx + 12, 26, "K")
    put(g, cx + 13, 26, "K")
    return g, eyes_meta, 29, 15.0


def make_type_loaf(frame: str = "a"):
    g, eyes_m, gy, cx = make_sit_loaf(tail_up=(frame == "b"), eyes="open", mouth="w")
    # Remove bottom whiskers? No, keep whiskers & place compact desk bar at y=25..28
    fill_rect(g, 5, 25, 23, 28, "d")
    fill_rect(g, 6, 24, 22, 24, "m")
    for kx in (7, 11, 15, 19):
        fill_rect(g, kx, 24, kx + 2, 25, "l")
    # Alternating stubby white paws hitting keys
    if frame == "a":
        fill_rect(g, 8, 23, 10, 24, "W")
        fill_rect(g, 17, 21, 19, 22, "W")
    else:
        fill_rect(g, 8, 21, 10, 22, "W")
        fill_rect(g, 17, 23, 19, 24, "W")
    add_outline(g, "K")
    return g, eyes_m, gy, cx


def make_desk_loaf(mode: str = "up", click: bool = False):
    g, eyes_m, gy, cx = make_sit_loaf(tail_up=click, eyes="open", mouth="w")
    fill_rect(g, 4, 25, 26, 28, "d")
    fill_rect(g, 5, 24, 25, 24, "m")
    for kx in (7, 10, 13, 16):
        put(g, kx, 24, "l")
        put(g, kx + 1, 24, "l")
    fill_rect(g, 22, 23, 24, 25, "l")
    if click:
        put(g, 21, 22, "a")
        put(g, 22, 21, "a")
    px_map = {"up": (10, 22), "kl": (8, 23), "km": (12, 23), "kr": (16, 23)}
    lx, ly = px_map.get(mode, (10, 22))
    fill_rect(g, lx, ly, lx + 2, ly + 1, "W")
    fill_rect(g, 21, 23 if click else 22, 23, 24 if click else 23, "W")
    add_outline(g, "K")
    return g, eyes_m, gy, cx, (23, 24)


def make_stretch_loaf():
    g = [["." for _ in range(W)] for _ in range(H)]
    cx = 14
    # Tall plump stretching loaf with stubby arms reaching high
    fill_rect(g, cx - 3, 2, cx - 1, 6, "B")
    fill_rect(g, cx - 3, 1, cx - 1, 3, "W")
    fill_rect(g, cx + 1, 2, cx + 3, 6, "B")
    fill_rect(g, cx + 1, 1, cx + 3, 3, "W")
    g_base, eyes_m, _, _ = make_sit_loaf(tail_up=True, eyes="open", mouth="w")
    for y in range(4, H):
        for x in range(W):
            if g_base[y][x] != ".":
                g[y][x] = g_base[y][x]
    add_outline(g, "K")
    return g, eyes_m, 29, float(cx)


def make_dangle_loaf(scruff: bool = False):
    """Elongated mochi dangle matching the chubby pear style."""
    g = [["." for _ in range(W)] for _ in range(H)]
    cx = 14
    # Stretched pear body
    for y in range(15, 28):
        hw = 5 if y < 18 else (6 if y < 24 else 5)
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y, "B")
    for y in range(17, 25):
        hw = 3 if y < 23 else 2
        for x in range(cx - hw, cx + hw + 1):
            put(g, x, y, "W")
    # Dangling stubby back paws
    fill_rect(g, cx - 4, 27, cx - 2, 28, "W")
    fill_rect(g, cx + 2, 27, cx + 4, 28, "W")
    # Hanging tail
    for ty in range(23, 28):
        put(g, cx + 7, ty, "S" if ty % 2 else "B")
    # Reuse head from sit loaf shifted up 1px
    base, eyes_m, _, _ = make_sit_loaf(
        tail_up=False, eyes=("sleep" if scruff else "wide"), mouth="o"
    )
    for y in range(4, 17):
        for x in range(W):
            c = base[y][x]
            if c != "." and c != "K":
                put(g, x, y, c)
    if not scruff:
        fill_rect(g, cx - 9, 6, cx - 7, 8, "W")
        fill_rect(g, cx + 7, 6, cx + 9, 8, "W")
    add_outline(g, "K")
    return g, eyes_m, 29, float(cx)


def make_side_cat(step: int = 1, running: bool = False):
    """Chubby side-view walking / running cat matching the loaf proportions."""
    g = [["." for _ in range(W)] for _ in range(H)]
    bob = -1 if (running and step in (1, 3)) or (not running and step in (2, 5)) else 0
    # Plump round body (centered x=13, y=20..25)
    body_rows = [
        (17, 6),
        (18, 7),
        (19, 8),
        (20, 8),
        (21, 8),
        (22, 8),
        (23, 7),
        (24, 6),
    ]
    for y, hw in body_rows:
        for x in range(13 - hw, 13 + hw + 1):
            put(g, x, y + bob, "B")
    for x in range(6, 20):
        if get(g, x, 24 + bob) == "B":
            put(g, x, 24 + bob, "b")
    for x in range(9, 18):
        put(g, x, 24 + bob, "W")
    for sx in (9, 12, 15):
        put(g, sx, 18 + bob, "S")
        put(g, sx, 19 + bob, "S")
    # Cute waving tail on left
    for i in range(5):
        ty = 19 + bob - (i if not running else i // 2)
        put(g, 5 - (1 if i > 2 else 0), ty, "S" if i % 2 else "B")
    # Stubby paws stepping
    spread = (-2, 2) if step % 2 == 1 else (2, -2)
    fill_rect(g, 8 + spread[0], 25 + bob, 10 + spread[0], 27 + bob, "W")
    fill_rect(g, 16 + spread[1], 25 + bob, 18 + spread[1], 27 + bob, "W")
    # Round head on right
    head_rows = [
        (10, 5),
        (11, 6),
        (12, 7),
        (13, 7),
        (14, 7),
        (15, 7),
        (16, 6),
        (17, 5),
    ]
    for y, hw in head_rows:
        for x in range(21 - hw, 21 + hw + 1):
            put(g, x, y + bob, "B")
    # Ears
    put(g, 17, 8 + bob, "B")
    put(g, 16, 9 + bob, "B")
    put(g, 17, 9 + bob, "Z")
    put(g, 24, 8 + bob, "B")
    put(g, 23, 9 + bob, "B")
    put(g, 24, 9 + bob, "Z")
    put(g, 21, 10 + bob, "h")
    put(g, 20, 11 + bob, "S")
    put(g, 22, 11 + bob, "S")
    # Dot eye, nose, rosy cheek
    fill_rect(g, 22, 13 + bob, 23, 14 + bob, "P")
    put(g, 27, 15 + bob, "N")
    put(g, 24, 15 + bob, "N")
    add_outline(g, "K")
    # 2 side whiskers on the snout
    put(g, 29, 14 + bob, "K")
    put(g, 30, 14 + bob, "K")
    put(g, 29, 16 + bob, "K")
    put(g, 30, 16 + bob, "K")
    return g, [], 29, 15.0


def make_walk_vert(up: bool = True, step: int = 1):
    g, _, _, _ = make_sit_loaf(tail_up=(step % 2 == 0), eyes=("blink" if up else "open"))
    if up:
        # Turn into cute back view (remove face features, keep stripes & tail)
        for y in range(10, 17):
            for x in range(8, 22):
                if get(g, x, y) in ("E", "P", "N", "W"):
                    put(g, x, y, "B")
        for x in (12, 14, 16):
            put(g, x, 11, "S")
    return g, [], 29, 14.0


def make_prop_loaf(prop: str):
    g, eyes_m, gy, cx = make_sit_loaf(tail_up=False, eyes="open", mouth="w")
    extra = {}
    if prop == "headphones":
        for x in range(6, 23):
            put(g, x, 3, "d")
        fill_rect(g, 2, 9, 4, 14, "d")
        fill_rect(g, 3, 10, 3, 13, "a")
        fill_rect(g, 24, 9, 26, 14, "d")
        fill_rect(g, 25, 10, 25, 13, "a")
    elif prop == "guard":
        fill_rect(g, 6, 4, 22, 6, "t")
        fill_rect(g, 5, 6, 23, 7, "T")
        fill_rect(g, 20, 19, 26, 21, "d")
        put(g, 26, 20, "g")
        extra["lens"] = [27, 20]
    elif prop == "dealer":
        fill_rect(g, 12, 17, 16, 18, "r")
        put(g, 14, 17, "g")
        fill_rect(g, 10, 2, 18, 5, "d")
        fill_rect(g, 8, 5, 20, 6, "d")
    elif prop == "blaster":
        fill_rect(g, 19, 19, 25, 21, "d")
        put(g, 25, 19, "a")
        extra["muzzle"] = [26, 20]
    elif prop in ("scroll_1", "scroll_2", "scroll_3"):
        fill_rect(g, 2, 16, 6, 26, "p")
        fill_rect(g, 1, 16, 7, 17, "m")
        extra["strip"] = [2, 17, 26]
        if prop == "scroll_2":
            fill_rect(g, 5, 20, 8, 22, "W")
        elif prop == "scroll_3":
            fill_rect(g, 5, 18, 8, 20, "W")
    elif prop == "parachute":
        fill_rect(g, 5, 1, 23, 3, "a")
        fill_rect(g, 8, 0, 20, 1, "l")
        for y in range(4, 7):
            put(g, 7, y, "m")
            put(g, 21, y, "m")
    add_outline(g, "K")
    return g, eyes_m, gy, cx, extra


def make_jet_loaf(frame: int = 0):
    g, _, gy, cx = make_sit_loaf(tail_up=False, eyes="open", mouth="w")
    fill_rect(g, 3, 17, 6, 23, "d")
    put(g, 4, 18, "a")
    fh = 2 + (frame % 3)
    for dy in range(fh):
        put(g, 4, 24 + dy, "g" if dy == 0 else "r")
        put(g, 5, 24 + dy, "o" if dy < fh - 1 else "r")
    add_outline(g, "K")
    return g, [], gy, cx


def grid_to_img(g) -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()
    for y in range(H):
        for x in range(W):
            px[x, y] = ZONES.get(g[y][x], (255, 0, 255, 255))
    return im


def build_all():
    frames_data: dict[str, tuple[Image.Image, dict]] = {}

    def reg(name, g, eyes_m, gy=29, cx=14.0, extra=None):
        im = grid_to_img(g)
        f = {
            "w": im.width,
            "h": im.height,
            "gy": gy,
            "cx": cx,
            "top": 4,
            "nose": 13,
            "head": [4, 4, 24, 17],
        }
        if eyes_m:
            f["eyes"] = eyes_m
        if extra:
            f.update(extra)
        frames_data[name] = (im, f)

    # Idle / expressions
    reg("sit_a", *make_sit_loaf(tail_up=True, eyes="open"))
    reg("sit_b", *make_sit_loaf(tail_up=False, eyes="open"))
    reg("blink_half", *make_sit_loaf(tail_up=True, eyes="half"))
    reg("blink", *make_sit_loaf(tail_up=True, eyes="blink"))
    reg("yawn", *make_sit_loaf(tail_up=True, eyes="sleep", mouth="yawn"))
    reg("groom", *make_sit_loaf(tail_up=True, eyes="happy", mouth="w", paw_lick=True))
    reg("groom_b", *make_sit_loaf(tail_up=False, eyes="happy", mouth="w", paw_wave=True))

    # Typing / desk
    reg("type_a", *make_type_loaf("a"))
    reg("type_b", *make_type_loaf("b"))
    for m in ("up", "kl", "km", "kr"):
        for click in (False, True):
            nm = f"desk_{m}{'_c' if click else ''}"
            g, em, gy, cx, mp = make_desk_loaf(m, click)
            reg(nm, g, em, gy, cx, {"mouse": list(mp)})

    # Stretch / dangle
    reg("stretch_mid", *make_sit_loaf(tail_up=True, eyes="open", crouch=1))
    reg("stretch", *make_stretch_loaf())
    reg("dangle", *make_dangle_loaf(scruff=False))
    reg("dangle_l", *make_dangle_loaf(scruff=True), extra={"grab": [14, 5]})

    # Jumps
    reg("jump_1", *make_sit_loaf(tail_up=False, eyes="open", crouch=2))
    reg("jump_2", *make_sit_loaf(tail_up=True, eyes="wide", crouch=-1))
    reg("jump_3", *make_sit_loaf(tail_up=False, eyes="open", crouch=1))
    reg("jump_4", *make_sit_loaf(tail_up=True, eyes="open", crouch=0))

    # Peek & startle
    reg("peek", *make_peek_loaf())
    reg("startle", *make_sit_loaf(tail_up=True, eyes="wide", mouth="o", crouch=-1))

    # Props
    for p in ("headphones", "guard", "dealer", "blaster",
              "scroll_1", "scroll_2", "scroll_3", "parachute"):
        g, em, gy, cx, ex = make_prop_loaf(p)
        reg(p, g, em, gy, cx, ex)

    # Sleep
    reg("lie_mid", *make_sleep_loaf(mid=True))
    reg("sleep", *make_sleep_loaf(mid=False))

    # Jetpack
    for i in range(4):
        reg(f"jet_{i}", *make_jet_loaf(i))

    # Run / walk
    for i in range(1, 5):
        reg(f"run_{i}", *make_side_cat(i, running=True))
        reg(f"runm_{i}", *make_side_cat(i, running=True))
    for i in range(1, 7):
        reg(f"walk_{i}", *make_side_cat(i, running=False))
        reg(f"walku_{i}", *make_walk_vert(up=True, step=i))
        reg(f"walkd_{i}", *make_walk_vert(up=False, step=i))

    # Pack into atlas
    cols = 8
    pad = 2
    cell = W + pad
    names = list(frames_data.keys())
    rows = (len(names) + cols - 1) // cols

    eye_area_y = rows * cell + 4
    kit_area_y = eye_area_y + 20
    atlas_w = cols * cell
    atlas_h = kit_area_y + 16

    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    meta_frames = {}

    fur_fill = Image.new("RGBA", (3, 3), ZONES["B"])
    white_patch = Image.new("RGBA", (3, 3), ZONES["E"])
    inner_patch = Image.new("RGBA", (3, 3), (255, 255, 255, 255))
    pupil_patch = Image.new("RGBA", (2, 2), ZONES["P"])

    fill_x = 0
    for idx, name in enumerate(names):
        im, f = frames_data[name]
        cx_ = (idx % cols) * cell
        cy_ = (idx // cols) * cell
        atlas.paste(im, (cx_, cy_))
        f["x"] = cx_
        f["y"] = cy_
        if "eyes" in f:
            for e in f["eyes"]:
                atlas.paste(fur_fill, (fill_x, eye_area_y))
                e["fill"] = [fill_x, eye_area_y]
                e["eye"] = [fill_x, eye_area_y + 5]
                atlas.paste(white_patch, (fill_x, eye_area_y + 5))
                fill_x += 4
                if fill_x + 4 > atlas_w:
                    fill_x = 0
                    eye_area_y += 10
        meta_frames[name] = f

    atlas.paste(white_patch, (0, kit_area_y))
    atlas.paste(inner_patch, (6, kit_area_y))
    atlas.paste(pupil_patch, (12, kit_area_y))

    eyekit = {
        "l": {
            "w": 3, "h": 3, "cx": 1.5, "cy": 1.5,
            "icx": 1.5, "icy": 1.5, "pw": 2, "ph": 2,
            "ref_w": 3, "ref_h": 3,
            "white": [0, kit_area_y],
            "inner": [6, kit_area_y],
            "pupil": [12, kit_area_y],
        },
        "r": {
            "w": 3, "h": 3, "cx": 1.5, "cy": 1.5,
            "icx": 1.5, "icy": 1.5, "pw": 2, "ph": 2,
            "ref_w": 3, "ref_h": 3,
            "white": [0, kit_area_y],
            "inner": [6, kit_area_y],
            "pupil": [12, kit_area_y],
        },
    }

    meta = {
        "version": 2,
        "zone_mapped": True,
        "sit_h": 24,
        "box_w": 34,
        "box_h": 30,
        "ground": 29,
        "art_k": 0.90,
        "frames": meta_frames,
        "eyekit": eyekit,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT_DIR / "cat.png")
    with open(OUT_DIR / "cat.json", "w", encoding="utf-8") as fp:
        json.dump(meta, fp, indent=2)

    print(f"Generated {len(meta_frames)} pear-shaped loaf frames -> "
          f"{OUT_DIR / 'cat.png'} ({atlas.width}x{atlas.height})")


if __name__ == "__main__":
    build_all()
