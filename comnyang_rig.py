"""Comnyang 9-layer JSON cat rig loader and pixel-art compositor.

Scans comnyang_skins/*.json, parses the 9 independent pixel-layer arrays
(body, head, earL, earR, tail, legFl, legFr, legRl, legRr) plus baseColor,
eyeBgColor, eyeColorLeft, eyeColorRight, eyePupilScale, and oddEye, renders
each part onto its own transparent RGBA surface so animations can move parts
independently, and composites them with crisp 1-pixel #000000 outlines and
white whiskers matching comnyang_skins/goose.png.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter

COMNYANG_PARTS = ("body", "head", "earL", "earR", "tail", "legFl", "legFr", "legRl", "legRr")

# Native canvas for the assembled sitting cat — generous bottom padding so
# rear/front paws + 1px black outline + mini keyboard are NEVER clipped.
CANVAS_W = 42
CANVAS_H = 44

# Layer anchor offsets (top-left x, y inside the 42x44 canvas) matching goose.png:
PART_POS: dict[str, tuple[int, int]] = {
    "earL":  (11, 5),
    "earR":  (25, 5),
    "head":  (10, 9),
    "body":  (10, 22),
    "legRl": (12, 30),
    "legRr": (22, 30),
    "legFl": (10, 25),
    "legFr": (24, 25),
    "tail":  (27, 26),
}

# Dynamic eye socket positions (top-left inside the 42x44 canvas) matching goose.png:
# Two chunky round 5x5 eyes with room for real-time 1px pupil tracking.
EYE_BOXES = (
    {"x": 15, "y": 15, "w": 5, "h": 5, "side": "l"},
    {"x": 23, "y": 15, "w": 5, "h": 5, "side": "r"},
)


def _hex_qcolor(h: str | None, fallback: str = "#000000") -> QColor:
    c = QColor(str(h or fallback))
    if not c.isValid():
        c = QColor(fallback)
    return c


def _load_canonical_masks(skins_dir: str) -> dict[str, set[tuple[int, int]]]:
    """Extract full silhouette masks per part from goose.json (or first full rig)."""
    masks: dict[str, set[tuple[int, int]]] = {k: set() for k in COMNYANG_PARTS}
    if not os.path.isdir(skins_dir):
        return masks

    files = sorted(os.listdir(skins_dir))
    # Prefer goose.json because every one of its 9 parts is fully painted
    ordered = sorted(files, key=lambda fn: (0 if "goose" in fn.lower() else 1, fn.lower()))
    for fn in ordered:
        if not fn.lower().endswith(".json"):
            continue
        path = os.path.join(skins_dir, fn)
        try:
            with open(path, "r", encoding="utf-8") as fp:
                d = json.load(fp)
            pat = _extract_pattern(d)
            if not pat:
                continue
            for part in COMNYANG_PARTS:
                arr = pat.get(part)
                if isinstance(arr, list) and len(arr) > len(masks[part]):
                    s = set()
                    for pt in arr:
                        if isinstance(pt, dict) and "x" in pt and "y" in pt:
                            s.add((int(pt["x"]), int(pt["y"])))
                    if len(s) > len(masks[part]):
                        masks[part] = s
            if all(len(masks[k]) >= 20 for k in COMNYANG_PARTS):
                break
        except Exception:
            continue
    return masks


def _extract_pattern(data: dict[str, Any]) -> dict[str, Any] | None:
    pr = data.get("preset", data)
    pat = pr.get("pattern") if isinstance(pr, dict) else None
    if pat is None:
        pat = data.get("pattern_json") or (pr.get("pattern_json") if isinstance(pr, dict) else None)
    if isinstance(pat, str):
        try:
            pat = json.loads(pat)
        except Exception:
            return None
    return pat if isinstance(pat, dict) else None


def list_comnyang_skins(skins_dir: str) -> list[tuple[str, str, str, dict[str, Any]]]:
    """Return sorted [(skin_id, display_name, full_path, data), ...] from comnyang_skins/."""
    out = []
    if not os.path.isdir(skins_dir):
        return out
    for fn in sorted(os.listdir(skins_dir)):
        if not fn.lower().endswith(".json"):
            continue
        full = os.path.join(skins_dir, fn)
        try:
            with open(full, "r", encoding="utf-8") as fp:
                data = json.load(fp)
            if _extract_pattern(data) is None:
                continue
            sid = "cm:" + os.path.splitext(fn)[0]
            name = str(
                data.get("name")
                or data.get("cat_name")
                or (data.get("preset", {}) if isinstance(data.get("preset"), dict) else {}).get("name")
                or os.path.splitext(fn)[0]
            ).strip()
            out.append((sid, name, full, data))
        except Exception:
            continue
    out.sort(key=lambda t: t[1].lower())
    return out


class ComnyangRig:
    """Holds 9 independent transparent QImage part surfaces for a Comnyang cat."""

    def __init__(self, data: dict[str, Any], masks: dict[str, set[tuple[int, int]]], skin_id: str = ""):
        self.skin_id = skin_id
        self.name = str(data.get("name") or data.get("cat_name") or "Comnyang")
        self.data = data
        self.masks = masks

        pat = _extract_pattern(data) or {}
        self.base_color = str(pat.get("baseColor") or "#fffbf5")
        self.eye_bg_color = str(pat.get("eyeBgColor") or "#72834e")
        self.eye_color = str(pat.get("eyeColor") or "#1a1a1a")
        self.odd_eye = bool(pat.get("oddEye", False))
        self.eye_color_left = str(pat.get("eyeColorLeft") or self.eye_color)
        self.eye_color_right = str(pat.get("eyeColorRight") or self.eye_color)
        try:
            self.pupil_scale = float(pat.get("eyePupilScale", 100)) / 100.0
        except Exception:
            self.pupil_scale = 1.0

        self.parts: dict[str, QImage] = {}
        self._build_part_surfaces(pat)

    def _build_part_surfaces(self, pat: dict[str, Any]):
        """Render each of the 9 parts onto its own transparent QImage surface."""
        base_qc = _hex_qcolor(self.base_color, "#fffbf5")
        for part in COMNYANG_PARTS:
            arr = pat.get(part) or []
            overrides: dict[tuple[int, int], str] = {}
            for pt in arr:
                if isinstance(pt, dict) and "x" in pt and "y" in pt and "color" in pt:
                    overrides[(int(pt["x"]), int(pt["y"]))] = str(pt["color"])

            pts = set(self.masks.get(part, ())) | set(overrides.keys())
            if not pts:
                img = QImage(1, 1, QImage.Format_ARGB32)
                img.fill(Qt.transparent)
                self.parts[part] = img
                continue

            max_x = max(x for x, _ in pts) + 1
            max_y = max(y for _, y in pts) + 1
            img = QImage(max_x, max_y, QImage.Format_ARGB32)
            img.fill(Qt.transparent)
            for (x, y) in pts:
                col_hex = overrides.get((x, y))
                col = _hex_qcolor(col_hex) if col_hex else base_qc
                img.setPixelColor(x, y, col)
            self.parts[part] = img

    @staticmethod
    def _apply_outline(img: QImage, outline_hex: str = "#000000") -> QImage:
        """Add a crisp 1-pixel 4-connected #000000 outer silhouette outline."""
        w, h = img.width(), img.height()
        out = img.copy()
        oc = QColor(outline_hex)
        to_draw = []
        for y in range(h):
            for x in range(w):
                if img.pixelColor(x, y).alpha() > 0:
                    continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and img.pixelColor(nx, ny).alpha() > 0:
                        to_draw.append((x, y))
                        break
        for x, y in to_draw:
            out.setPixelColor(x, y, oc)
        return out

    @staticmethod
    def _draw_whiskers(p: QPainter, hx: int, hy: int):
        """Draw crisp white horizontal whiskers matching goose.png."""
        wh = QColor("#fffbf5")
        # Left upper (3px) & lower (4px) whiskers
        p.fillRect(hx - 3, hy + 8, 4, 1, wh)
        p.fillRect(hx - 4, hy + 11, 5, 1, wh)
        # Right upper (3px) & lower (4px) whiskers
        p.fillRect(hx + 21, hy + 8, 4, 1, wh)
        p.fillRect(hx + 21, hy + 11, 5, 1, wh)

    def _draw_eyes(self, img: QImage, state: str = "open", dx: int = 0, dy: int = 0,
                   hx: int = 9, hy: int = 9):
        """Draw dynamic eyes using JSON eyeBgColor, eyeColorLeft/Right, eyePupilScale."""
        p = QPainter(img)
        bg = _hex_qcolor(self.eye_bg_color, "#72834e")
        pl = _hex_qcolor(self.eye_color_left, "#1a1a1a")
        pr = _hex_qcolor(self.eye_color_right if self.odd_eye else self.eye_color_left, "#1a1a1a")
        blk = QColor("#000000")
        ox, oy = hx - PART_POS["head"][0], hy - PART_POS["head"][1]

        for eb, pcol in zip(EYE_BOXES, (pl, pr)):
            ex, ey = eb["x"] + ox, eb["y"] + oy
            ew, eh = eb["w"], eb["h"]
            if state == "blink":
                p.fillRect(ex, ey + eh // 2 + 1, ew, 1, blk)
            elif state == "half":
                p.fillRect(ex, ey + eh // 2, ew, 1, blk)
                p.fillRect(ex + 1, ey + eh // 2 + 1, ew - 2, 1, pcol)
            elif state == "happy":
                # Happy patting arcs (^ ^)
                p.fillRect(ex, ey + 3, 1, 1, blk)
                p.fillRect(ex + 1, ey + 2, 1, 1, blk)
                p.fillRect(ex + 2, ey + 1, 1, 1, blk)
                p.fillRect(ex + 3, ey + 2, 1, 1, blk)
                p.fillRect(ex + 4, ey + 3, 1, 1, blk)
            elif state == "sleep":
                p.fillRect(ex, ey + 2, 1, 1, blk)
                p.fillRect(ex + 1, ey + 3, ew - 2, 1, blk)
                p.fillRect(ex + ew - 1, ey + 2, 1, 1, blk)
            else:
                # Round eye-bg ring (cut corners for authentic pixel circle)
                p.fillRect(ex + 1, ey, ew - 2, eh, bg)
                p.fillRect(ex, ey + 1, ew, eh - 2, bg)
                # Dynamic pupil scaled by eyePupilScale, GUARANTEED >= 1px travel
                # in every direction inside the 5x5 eyeBgColor socket!
                pw = max(2, min(ew - 2, int(round(3 * max(0.5, min(1.0, self.pupil_scale))))))
                ph = max(2, min(eh - 2, int(round(3 * max(0.5, min(1.0, self.pupil_scale))))))
                # Center position + live gaze shift (-1, 0, +1) clamped cleanly inside socket
                cx0 = ex + (ew - pw) // 2
                cy0 = ey + (eh - ph) // 2
                px = max(ex, min(ex + ew - pw, cx0 + dx))
                py = max(ey, min(ey + eh - ph, cy0 + dy))
                p.fillRect(px, py, pw, ph, pcol)
        p.end()

    @staticmethod
    def _draw_keyboard(p: QPainter, pressed_side: str | None = None):
        """Draw a crisp pixel-art mini keyboard right in front of the cat's paws."""
        kx, ky, kw, kh = 9, 36, 24, 6
        outline = QColor("#000000")
        body = QColor("#2f3342")
        bevel = QColor("#4d5369")
        key_hi = QColor("#f0f2f8")
        key_dn = QColor("#9aa3ba")
        # 1px outer black outline
        p.fillRect(kx - 1, ky - 1, kw + 2, kh + 2, outline)
        # Body + top bevel
        p.fillRect(kx, ky, kw, kh, body)
        p.fillRect(kx, ky, kw, 1, bevel)
        # Top row of tiny keycaps
        for i in range(6):
            tx = kx + 1 + i * 3 + (i // 3)
            down = (pressed_side == "l" and i in (1, 2)) or (pressed_side == "r" and i in (3, 4))
            p.fillRect(tx, ky + (2 if down else 1), 2, 1, key_dn if down else key_hi)
        # Bottom row + spacebar
        for i in range(2):
            p.fillRect(kx + 1 + i * 3, ky + 3, 2, 1, key_hi)
        p.fillRect(kx + 8, ky + 3, 8, 1, key_hi)
        for i in range(2):
            p.fillRect(kx + 17 + i * 3, ky + 3, 2, 1, key_hi)

    def compose_live(self, now: float, state_name: str = "idle",
                     gaze: tuple[int, int] = (0, 0),
                     blinking: bool = False,
                     petting: bool = False,
                     knead_phase: int = 0,
                     moving: bool = False,
                     fast: bool = False,
                     dragging: bool = False,
                     hot: bool = False,
                     flip: bool = False) -> QImage:
        """Real-time 9-layer animator for Comnyang rigs."""
        canvas = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32)
        canvas.fill(Qt.transparent)
        p = QPainter(canvas)

        offsets = {k: list(v) for k, v in PART_POS.items()}
        eye_state = "open"

        # 1. Idle breathing & tail wag with smooth sine easing
        if not dragging and state_name != "peek":
            import math
            breath_wave = 0.5 - 0.5 * math.cos(now * 2.2)   # smooth ease-in-out 0..1
            if breath_wave > 0.62:
                offsets["head"][1] += 1
                offsets["earL"][1] += 1
                offsets["earR"][1] += 1
            # Smooth periodic tail sway/wag cycle
            wag = math.sin(now * 2.4)
            if wag > 0.65:
                offsets["tail"][0] += 1
                offsets["tail"][1] -= 1
            elif wag < -0.78:
                offsets["tail"][1] += 1

        # 2. State-specific independent layer motion
        if state_name == "sleep":
            eye_state = "sleep"
            offsets["head"][1] += 3
            offsets["earL"][1] += 3
            offsets["earR"][1] += 3
            offsets["body"][1] += 2
        elif state_name == "peek":
            offsets["head"][1] += 14
            offsets["earL"][1] += 14
            offsets["earR"][1] += 14
        elif dragging:
            offsets["body"][1] += 1
            offsets["legFl"][1] += 2
            offsets["legFr"][1] += 2
            offsets["legRl"][1] += 2
            offsets["legRr"][1] += 2
            offsets["tail"][1] += 1
        elif state_name in ("knead", "overheat"):
            if knead_phase & 1:
                offsets["legFl"][1] -= 3
                offsets["legFr"][1] += 1
            else:
                offsets["legFr"][1] -= 3
                offsets["legFl"][1] += 1
        elif moving or state_name == "chase":
            import math
            spd = 11.0 if fast else 6.5
            step = int(now * spd) % 2
            if step == 0:
                offsets["legFl"][1] -= 2
                offsets["legRr"][1] -= 1
                offsets["tail"][1] -= 1
            else:
                offsets["legFr"][1] -= 2
                offsets["legRl"][1] -= 1
                offsets["tail"][0] += 1
        elif state_name == "stretch":
            offsets["head"][1] -= 2
            offsets["earL"][1] -= 2
            offsets["earR"][1] -= 2
            offsets["legFl"][1] -= 4
            offsets["legFr"][1] -= 4
        elif state_name == "groom":
            eye_state = "happy"
            if int(now * 4.0) % 2 == 0:
                offsets["legFl"][1] -= 4

        # 3. Patting / clicking the head: flatten/twitch ears + happy (^ ^) eyes!
        if petting and state_name not in ("sleep", "peek"):
            eye_state = "happy"
            offsets["earL"][1] += 1
            offsets["earR"][1] += 1
            if int(now * 9.0) % 2 == 0:
                offsets["earL"][1] += 1
            else:
                offsets["earR"][1] += 1

        # 4. Natural blinking overrides open eyes
        if blinking and eye_state == "open":
            eye_state = "blink"

        if state_name == "peek":
            order = ("earL", "earR", "head")
        else:
            order = ("tail", "body", "legRl", "legRr", "legFl", "legFr", "earL", "earR", "head")

        for part in order:
            img = self.parts.get(part)
            if img is None:
                continue
            ox, oy = offsets[part]
            # Outline individual front paws subtly so they stay visible even on white fur
            if part in ("legFl", "legFr"):
                paw_outlined = self._apply_outline(img, "#000000")
                p.drawImage(ox, oy, paw_outlined)
            else:
                p.drawImage(ox, oy, img)

        hx, hy = offsets["head"]
        self._draw_whiskers(p, hx, hy)
        p.end()

        outlined = self._apply_outline(canvas, "#000000")
        # Fix reversed eye tracking: invert local dx when horizontally flipped so
        # pupils ALWAYS look directly toward the global cursor position!
        local_dx = -gaze[0] if flip else gaze[0]
        self._draw_eyes(outlined, state=eye_state, dx=local_dx, dy=gaze[1], hx=hx, hy=hy)

        # Draw crisp mini keyboard prop right in front of the cat when typing/overheat
        if state_name in ("knead", "overheat"):
            kp = QPainter(outlined)
            self._draw_keyboard(kp, pressed_side=("l" if (knead_phase & 1) else "r"))
            kp.end()

        if state_name == "peek":
            for y in range(42, CANVAS_H):
                for x in range(CANVAS_W):
                    outlined.setPixelColor(x, y, QColor(0, 0, 0, 0))

        if hot:
            hp = QPainter(outlined)
            hp.setCompositionMode(QPainter.CompositionMode_SourceAtop)
            hp.fillRect(outlined.rect(), QColor(255, 45, 25, 110))
            hp.end()

        if flip:
            outlined = outlined.mirrored(True, False)

        return outlined.convertToFormat(QImage.Format_ARGB32_Premultiplied)

    def compose(self, pose: str = "sit_a", gaze: tuple[int, int] = (0, 0),
                include_eyes: bool = True) -> QImage:
        """Composite the 9 independent part layers into a 40x40 RGBA pose."""
        canvas = QImage(CANVAS_W, CANVAS_H, QImage.Format_ARGB32)
        canvas.fill(Qt.transparent)
        p = QPainter(canvas)

        offsets = {k: list(v) for k, v in PART_POS.items()}
        eye_state = "open"

        if pose == "sit_b":
            offsets["tail"][0] += 1
            offsets["tail"][1] -= 1
        elif pose == "blink":
            eye_state = "blink"
        elif pose == "blink_half":
            eye_state = "half"
        elif pose in ("sleep", "lie_mid"):
            eye_state = "sleep"
            offsets["head"][1] += 4
            offsets["earL"][1] += 4
            offsets["earR"][1] += 4
            offsets["body"][1] += 2
        elif pose == "yawn":
            eye_state = "sleep"
        elif pose in ("groom", "groom_b"):
            eye_state = "sleep"
            offsets["legFl"][1] -= 3
        elif pose == "type_a":
            offsets["legFl"][1] -= 2
        elif pose == "type_b":
            offsets["legFr"][1] -= 2
        elif pose in ("walk_1", "walk_3", "walk_5", "run_1", "run_3"):
            offsets["legFl"][1] -= 2
            offsets["legRr"][1] -= 1
            offsets["tail"][1] -= 1
        elif pose in ("walk_2", "walk_4", "walk_6", "run_2", "run_4"):
            offsets["legFr"][1] -= 2
            offsets["legRl"][1] -= 1
            offsets["tail"][0] += 1
        elif pose == "stretch":
            offsets["head"][1] -= 2
            offsets["earL"][1] -= 2
            offsets["earR"][1] -= 2
            offsets["legFl"][1] -= 4
            offsets["legFr"][1] -= 4
        elif pose in ("dangle", "dangle_l"):
            offsets["body"][1] += 1
            offsets["legFl"][1] += 2
            offsets["legFr"][1] += 2
            offsets["legRl"][1] += 2
            offsets["legRr"][1] += 2
        elif pose == "peek":
            offsets["head"][1] += 14
            offsets["earL"][1] += 14
            offsets["earR"][1] += 14

        # Draw order matching goose.png:
        #   tail -> rear legs -> body -> front legs -> ears -> head -> whiskers -> outline -> eyes
        if pose == "peek":
            order = ("earL", "earR", "head")
        else:
            order = ("tail", "body", "legRl", "legRr", "legFl", "legFr", "earL", "earR", "head")

        for part in order:
            img = self.parts.get(part)
            if img is None:
                continue
            ox, oy = offsets[part]
            p.drawImage(ox, oy, img)

        hx, hy = offsets["head"]
        self._draw_whiskers(p, hx, hy)
        p.end()

        # Crisp 1-pixel #000000 outer silhouette outline around the whole cat
        outlined = self._apply_outline(canvas, "#000000")

        if include_eyes:
            self._draw_eyes(outlined, state=eye_state, dx=gaze[0], dy=gaze[1], hx=hx, hy=hy)

        # For peek pose, clip cleanly at the bottom border
        if pose == "peek":
            for y in range(38, CANVAS_H):
                for x in range(CANVAS_W):
                    outlined.setPixelColor(x, y, QColor(0, 0, 0, 0))

        return outlined.convertToFormat(QImage.Format_ARGB32_Premultiplied)


def build_comnyang_atlas(rig: ComnyangRig, frame_names: list[str]) -> tuple[QImage, dict[str, Any]]:
    """Pack a ComnyangRig's composed frames into a SondeR Cat v2 atlas + metadata."""
    cols = 8
    pad = 2
    cell_w = CANVAS_W + pad
    cell_h = CANVAS_H + pad
    rows = (len(frame_names) + cols - 1) // cols

    eye_area_y = rows * cell_h + 4
    kit_area_y = eye_area_y + 20
    atlas_w = cols * cell_w
    atlas_h = kit_area_y + 16

    atlas = QImage(atlas_w, atlas_h, QImage.Format_ARGB32)
    atlas.fill(Qt.transparent)
    p = QPainter(atlas)

    meta_frames: dict[str, Any] = {}
    eye_bg = _hex_qcolor(rig.eye_bg_color, "#72834e")
    pupil_l = _hex_qcolor(rig.eye_color_left, "#1a1a1a")
    pw = max(1, min(4, int(round(3 * max(0.35, min(1.2, rig.pupil_scale))))))

    # Build eyekit patches so SondeR Cat's live eye tracking works cleanly
    white_patch = QImage(5, 5, QImage.Format_ARGB32)
    white_patch.fill(Qt.transparent)
    wp = QPainter(white_patch)
    wp.fillRect(1, 0, 3, 5, eye_bg)
    wp.fillRect(0, 1, 5, 3, eye_bg)
    wp.end()

    inner_patch = QImage(5, 5, QImage.Format_ARGB32)
    inner_patch.fill(Qt.transparent)
    ip = QPainter(inner_patch)
    ip.fillRect(1, 0, 3, 5, QColor(255, 255, 255, 255))
    ip.fillRect(0, 1, 5, 3, QColor(255, 255, 255, 255))
    ip.end()

    pupil_patch = QImage(pw, pw, QImage.Format_ARGB32)
    pupil_patch.fill(pupil_l)

    fill_patch = QImage(5, 5, QImage.Format_ARGB32)
    fill_patch.fill(eye_bg)

    fill_x = 0
    open_eye_poses = {
        "sit_a", "sit_b", "type_a", "type_b", "headphones", "dealer",
        "guard", "blaster", "scroll_1", "scroll_2", "scroll_3", "stretch_mid",
    }

    for idx, name in enumerate(frame_names):
        im = rig.compose(pose=name, include_eyes=True)
        cx_ = (idx % cols) * cell_w
        cy_ = (idx // cols) * cell_h
        p.drawImage(cx_, cy_, im)
        f: dict[str, Any] = {
            "x": cx_, "y": cy_, "w": CANVAS_W, "h": CANVAS_H,
            "gy": 37, "cx": 20.0, "top": 4, "nose": 21,
            "head": [9, 4, 31, 27],
        }
        if name in open_eye_poses or name.startswith("desk_"):
            eyes_m = []
            for eb in EYE_BOXES:
                p.drawImage(fill_x, eye_area_y, fill_patch)
                eyes_m.append({
                    "x": eb["x"], "y": eb["y"], "w": eb["w"], "h": eb["h"],
                    "fill": [fill_x, eye_area_y],
                    "eye": [fill_x, eye_area_y],
                })
                fill_x += 6
                if fill_x + 6 > atlas_w:
                    fill_x = 0
                    eye_area_y += 7
            f["eyes"] = eyes_m
        elif name == "peek":
            eyes_m = []
            for eb in EYE_BOXES:
                p.drawImage(fill_x, eye_area_y, fill_patch)
                eyes_m.append({
                    "x": eb["x"], "y": eb["y"] + 14, "w": eb["w"], "h": eb["h"],
                    "fill": [fill_x, eye_area_y],
                    "eye": [fill_x, eye_area_y],
                })
                fill_x += 6
                if fill_x + 6 > atlas_w:
                    fill_x = 0
                    eye_area_y += 7
            f["eyes"] = eyes_m
        meta_frames[name] = f

    p.drawImage(0, kit_area_y, white_patch)
    p.drawImage(8, kit_area_y, inner_patch)
    p.drawImage(16, kit_area_y, pupil_patch)
    p.end()

    eyekit = {
        "l": {
            "w": 5, "h": 5, "cx": 2.5, "cy": 2.5,
            "icx": 2.5, "icy": 2.5, "pw": pw, "ph": pw,
            "ref_w": 5, "ref_h": 5,
            "white": [0, kit_area_y],
            "inner": [8, kit_area_y],
            "pupil": [16, kit_area_y],
        },
        "r": {
            "w": 5, "h": 5, "cx": 2.5, "cy": 2.5,
            "icx": 2.5, "icy": 2.5, "pw": pw, "ph": pw,
            "ref_w": 5, "ref_h": 5,
            "white": [0, kit_area_y],
            "inner": [8, kit_area_y],
            "pupil": [16, kit_area_y],
        },
    }

    meta = {
        "version": 2,
        "comnyang": True,
        "sit_h": 35,
        "box_w": CANVAS_W,
        "box_h": CANVAS_H,
        "ground": 41,
        "art_k": 0.70,
        "frames": meta_frames,
        "eyekit": eyekit,
    }
    return atlas.convertToFormat(QImage.Format_ARGB32_Premultiplied), meta
