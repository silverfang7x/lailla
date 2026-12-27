"""Unified 4-frame cute chibi side-facing walk generator for Lailla.

Draws a plump, side-profile trotting cat with round head, pointed ears,
whiskers, curved tail held up, alternating stubby paws, and a crisp 1-pixel
#000000 outline. Automatically samples the active skin's exact colors (both
Built-in skins/*.json and Custom Comnyang comnyang_skins/*.json rigs).
"""

from __future__ import annotations

from collections import Counter
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter

WALK_W, WALK_H = 30, 26


def _put(g, x: int, y: int, ch: str):
    if 0 <= y < WALK_H and 0 <= x < WALK_W:
        g[y][x] = ch


def _get(g, x: int, y: int) -> str:
    if 0 <= y < WALK_H and 0 <= x < WALK_W:
        return g[y][x]
    return "."


def _fill_rect(g, x0: int, y0: int, x1: int, y1: int, ch: str):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            _put(g, x, y, ch)


def _add_outline(g, color: str = "K"):
    marks = []
    for y in range(WALK_H):
        for x in range(WALK_W):
            if g[y][x] != ".":
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < WALK_W and 0 <= ny < WALK_H:
                    c = g[ny][nx]
                    if c != "." and c != color:
                        marks.append((x, y))
                        break
    for x, y in marks:
        g[y][x] = color


def _build_walk_grid(frame: int) -> list[list[str]]:
    """Return a 30x26 grid for trot frame 0..3 (facing RIGHT)."""
    f = frame % 4
    g = [["." for _ in range(WALK_W)] for _ in range(WALK_H)]
    bob = -1 if f in (1, 3) else 0

    # --- Plump horizontal body ---
    body_rows = [
        (12, 6, 17),
        (13, 5, 19),
        (14, 5, 20),
        (15, 5, 20),
        (16, 5, 20),
        (17, 6, 19),
        (18, 7, 18),
    ]
    for y, x0, x1 in body_rows:
        for x in range(x0, x1 + 1):
            _put(g, x, y + bob, "B")
    # Soft belly highlight along bottom edge
    for x in range(8, 17):
        _put(g, x, 18 + bob, "W")
    # Cute subtle secondary stripes on back
    for sx in (8, 11, 14):
        _put(g, sx, 12 + bob, "S")
        _put(g, sx, 13 + bob, "S")

    # --- Cute curved tail held happily up on the left ---
    tail_sway = 0 if f in (0, 1) else 1
    tail_pts = [
        (5, 13 + bob), (4, 12 + bob), (3, 11 + bob),
        (3 - tail_sway, 9 + bob), (3 - tail_sway, 8 + bob), (4 - tail_sway, 7 + bob),
    ]
    for i, (tx, ty) in enumerate(tail_pts):
        _put(g, tx, ty, "S" if i % 2 == 1 else "B")

    # --- Alternating stubby trotting paws (back pair & front pair) ---
    # Frame 0: stride wide A | Frame 1: pass | Frame 2: stride wide B | Frame 3: pass
    leg_states = {
        0: (6, 20, 10, 19, 15, 19, 19, 20),
        1: (7, 19, 9, 20, 16, 20, 18, 19),
        2: (10, 20, 6, 19, 19, 19, 15, 20),
        3: (9, 19, 7, 20, 18, 20, 16, 19),
    }[f]
    bl_x, bl_y, br_x, br_y, fl_x, fl_y, fr_x, fr_y = leg_states
    for lx, ly in ((bl_x, bl_y), (fl_x, fl_y)):
        _fill_rect(g, lx, 18 + bob, lx + 1, ly, "B")
        _fill_rect(g, lx, ly + 1, lx + 1, ly + 2, "W")
    for lx, ly in ((br_x, br_y), (fr_x, fr_y)):
        _fill_rect(g, lx, 18 + bob, lx + 1, ly, "B")
        _fill_rect(g, lx, ly + 1, lx + 1, ly + 2, "W")

    # --- Compact round side-facing chibi head on the right ---
    head_rows = [
        (5, 17, 23),
        (6, 16, 24),
        (7, 15, 25),
        (8, 15, 26),
        (9, 15, 26),
        (10, 15, 26),
        (11, 16, 25),
        (12, 17, 24),
    ]
    for y, x0, x1 in head_rows:
        for x in range(x0, x1 + 1):
            _put(g, x, y + bob, "B")
    # Small pointed ears
    _put(g, 17, 3 + bob, "B")
    _put(g, 16, 4 + bob, "B")
    _put(g, 17, 4 + bob, "Z")
    _put(g, 18, 4 + bob, "B")
    _put(g, 22, 3 + bob, "B")
    _put(g, 21, 4 + bob, "B")
    _put(g, 22, 4 + bob, "Z")
    _put(g, 23, 4 + bob, "B")
    # Subtle forehead mark
    _put(g, 20, 6 + bob, "S")
    _put(g, 21, 6 + bob, "S")
    # Cute dark dot eye + tiny nose + blush
    _fill_rect(g, 22, 8 + bob, 23, 9 + bob, "E")
    _put(g, 25, 10 + bob, "N")
    _put(g, 23, 10 + bob, "N")

    # Crisp 1-pixel #000000 outer silhouette outline
    _add_outline(g, "K")

    # Clean whiskers sticking out from snout
    _put(g, 27, 9 + bob, "K")
    _put(g, 28, 9 + bob, "K")
    _put(g, 27, 11 + bob, "K")
    _put(g, 28, 11 + bob, "K")
    return g


def _qcol(hx: str, fallback: str = "#000000") -> QColor:
    c = QColor(str(hx or fallback))
    return c if c.isValid() else QColor(fallback)


def palette_from_builtin_skin(skin_data: dict | None) -> dict[str, QColor]:
    cols = (skin_data or {}).get("colors", {})
    return {
        "K": QColor("#000000"),
        "B": _qcol(cols.get("primary_fur", "#F4A259")),
        "S": _qcol(cols.get("secondary_pattern", cols.get("primary_fur", "#C86D2D"))),
        "W": _qcol(cols.get("belly_paws", "#FFF3E2")),
        "Z": _qcol(cols.get("inner_ear", "#F5B0A8")),
        "E": _qcol(cols.get("eye_color", "#2E241C")),
        "N": _qcol(cols.get("nose_blush", "#EC8B92")),
    }


def palette_from_comnyang_rig(rig) -> dict[str, QColor]:
    """Sample actual colors from a loaded ComnyangRig's head/body/ear/eye layers."""
    counts: Counter[str] = Counter()
    for part in ("head", "body"):
        img = rig.parts.get(part)
        if img is None:
            continue
        for y in range(img.height()):
            for x in range(img.width()):
                c = img.pixelColor(x, y)
                if c.alpha() > 200:
                    counts[c.name().lower()] += 1
    def _lum(hx: str) -> int:
        c = QColor(hx)
        return c.red() + c.green() + c.blue()

    top = [h for h, _n in counts.most_common(8)]
    non_white = [h for h in top if _lum(h) < 690]
    # Prefer the cat's actual fur tone over a white chest bib (e.g. Goose)
    primary = (non_white[0] if (non_white and len(non_white) >= 2) else (top[0] if top else rig.base_color))
    secondary = (non_white[1] if len(non_white) > 1 else (top[1] if len(top) > 1 else primary))

    belly = max(top, key=_lum) if top else rig.base_color
    if _lum(belly) < 120:
        belly = primary

    return {
        "K": QColor("#000000"),
        "B": _qcol(primary),
        "S": _qcol(secondary),
        "W": _qcol(belly),
        "Z": QColor("#D6A5A5") if _lum(primary) > 120 else QColor("#59494D"),
        "E": _qcol(rig.eye_color_left, "#1A1A1A"),
        "N": QColor("#E298A0"),
    }


def render_walk_frame(frame: int, palette: dict[str, QColor],
                      flip: bool = False, hot: bool = False) -> QImage:
    """Render one crisp 30x26 side-walking frame tinted to `palette`."""
    g = _build_walk_grid(frame)
    img = QImage(WALK_W, WALK_H, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    for y in range(WALK_H):
        for x in range(WALK_W):
            ch = g[y][x]
            if ch == ".":
                continue
            col = palette.get(ch)
            if col is not None:
                img.setPixelColor(x, y, col)
    if hot:
        p = QPainter(img)
        p.setCompositionMode(QPainter.CompositionMode_SourceAtop)
        p.fillRect(img.rect(), QColor(255, 45, 25, 110))
        p.end()
    if flip:
        img = img.mirrored(True, False)
    return img.convertToFormat(QImage.Format_ARGB32_Premultiplied)
