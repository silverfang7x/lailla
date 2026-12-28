"""Universal 3-slot pixel-art accessory layer for Lailla.

Renders crisp nearest-neighbor overlays anchored to the cat's head position so
accessories work consistently on:
  - Built-in zone-mapped cats (32x32 canvas)
  - Custom Lailla_skins/ 9-layer JSON cats (42x44 Comnyang canvas)
  - Unified side-facing walk frames (30x26 canvas)

Slots:
  - headphones: none, obsidian_sage, cat_ear_neon, retro_orange, checkerboard
  - headwear:   none, cap_striped, cap_checkered, beanie, nightcap, bucket_sage, crown
  - eyewear:    none, pixel_shades, round_glasses, amber_aviators, cyber_visor, star_shades
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap

# ---------------------------------------------------------------------------
# Slot registries (order preserved for UI display)
# ---------------------------------------------------------------------------

HEADPHONES: List[Tuple[str, str]] = [
    ("none", "None"),
    ("obsidian_sage", "Studio Obsidian-Sage"),
    ("cat_ear_neon", "Cat-Ear Neon"),
    ("retro_orange", "Retro Orange Foam"),
    ("checkerboard", "Checkerboard"),
    ("pastel_mint", "Pastel Mint Studio"),
    ("cyber_rgb", "Cyber RGB"),
    ("gold_dj", "Gold DJ Cans"),
    ("cozy_earmuffs", "Cozy Earmuffs"),
]

HEADWEAR: List[Tuple[str, str]] = [
    ("none", "None"),
    ("cap_striped", "Backward Cap (Striped)"),
    ("cap_checkered", "Backward Cap (Checkered)"),
    ("beanie", "Cozy Ribbed Beanie"),
    ("nightcap", "Starry Nightcap"),
    ("nightcap_striped", "Classic Striped Nightcap"),
    ("nightcap_sakura", "Sakura Pink Nightcap"),
    ("sleep_mask", "Sleep Mask"),
    ("nightcap_moon", "Moon & Stars Sleep Cap"),
    ("bucket_sage", "Bucket Hat (Sage)"),
    ("crown", "Tiny Crown"),
]

SLEEP_CAPS: List[Tuple[str, str]] = [
    ("nightcap", "Starry Nightcap"),
    ("nightcap_striped", "Classic Striped Nightcap"),
    ("nightcap_sakura", "Sakura Pink Nightcap"),
    ("sleep_mask", "Sleep Mask"),
    ("nightcap_moon", "Moon & Stars Sleep Cap"),
]

EYEWEAR: List[Tuple[str, str]] = [
    ("none", "None"),
    ("pixel_shades", "Pixel Shades"),
    ("round_glasses", "Round Study Glasses"),
    ("amber_aviators", "Amber Aviators"),
    ("cyber_visor", "Cyber Visor"),
    ("star_shades", "Star Shades"),
    ("half_rim", "Half-Rim Reading Glasses"),
    ("cat_eye", "Cat-Eye Frames"),
    ("heart_shades", "Heart-Shaped Shades"),
    ("monocle", "Monocle"),
    ("nerd_glasses", "Pixel Nerd Glasses"),
]

SLOT_OPTIONS: Dict[str, List[Tuple[str, str]]] = {
    "headphones": HEADPHONES,
    "headwear": HEADWEAR,
    "eyewear": EYEWEAR,
}

SLOT_LABELS: Dict[str, str] = {
    "headphones": "Headphones",
    "headwear": "Caps & Hats",
    "eyewear": "Eyewear",
}

SLOT_CONFIG_KEYS: Dict[str, str] = {
    "headphones": "accessory_headphones",
    "headwear": "accessory_headwear",
    "eyewear": "accessory_eyewear",
}

# ---------------------------------------------------------------------------
# Pixel-art raster helpers
# ---------------------------------------------------------------------------

_IMAGE_CACHE: Dict[Tuple[str, str], QImage] = {}
_SCALED_CACHE: Dict[Tuple[str, str, bool, int, int], QPixmap] = {}
_PREVIEW_CACHE: Dict[Tuple[str, str, int], QPixmap] = {}


def _grid_to_qimage(rows: List[str], palette: Dict[str, str]) -> QImage:
    h = len(rows)
    w = max((len(r) for r in rows), default=1)
    img = QImage(w, h, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    qcols = {k: QColor(v) for k, v in palette.items()}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            qc = qcols.get(ch)
            if qc is not None and qc.isValid():
                img.setPixelColor(x, y, qc)
    return img


# ---------------------------------------------------------------------------
# HEADPHONES sprites (26x10, widened +2px, shortened -1px at bottom)
# ---------------------------------------------------------------------------

_HP_SPECS: Dict[str, Tuple[List[str], Dict[str, str]]] = {
    "obsidian_sage": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKDDSSSSSSSSSSSSDDKK...",
            "..KDK................KDK..",
            ".KDK..................KDK.",
            "KSSK..................KSSK",
            "KGSK..................KGSK",
            "KGDK..................KGDK",
            "KDDK..................KDDK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#0D100F",  # outline
            "D": "#1D2321",  # obsidian dark
            "S": "#3A4440",  # slate highlight
            "G": "#7EB08D",  # sage accent
        },
    ),
    "cat_ear_neon": (
        [
            "..KK..................KK..",
            ".KPPK.KKKKKKKKKKKKKK.KPPK.",
            ".KPCPKDDCCCCCCCCCCDDKPCPK.",
            ".KDK..................KDK.",
            "KPPK..................KPPK",
            "KCCK..................KCCK",
            "KPPK..................KPPK",
            "KDDK..................KDDK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#0E0C14",
            "D": "#242131",
            "P": "#FF4FA3",  # neon pink
            "C": "#3BF2FF",  # neon cyan
        },
    ),
    "retro_orange": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKMMLMMMMMMMMMMLMKK....",
            "..KMK................KMK..",
            ".KMK..................KMK.",
            "KOOK..................KOOK",
            "KOYK..................KOYK",
            "KOFK..................KOFK",
            "KDDK..................KDDK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#1A1412",
            "M": "#9DA3A8",  # brushed metal band
            "L": "#D5DBE0",  # highlight
            "D": "#5A331C",  # dark rim
            "O": "#E87A30",  # retro orange foam
            "F": "#B85518",  # shaded foam
            "Y": "#F7B55E",  # foam highlight
        },
    ),
    "checkerboard": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKWBWBWBWBWBWBWBWBKK...",
            "..KWK................KBK..",
            ".KBK..................KWK.",
            "KWBK..................KBWK",
            "KBWK..................KWBK",
            "KWBK..................KBWK",
            "KDDK..................KDDK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#0C0C0C",
            "W": "#F2F0E8",
            "B": "#22252A",
            "D": "#454A52",
        },
    ),
    "pastel_mint": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKMMMMMMMMMMMMMMMMKK...",
            "..KMC................CMK..",
            ".KMK..................KMK.",
            "KCCK..................KCCK",
            "KMMK..................KMMK",
            "KLLK..................KLLK",
            "KMMK..................KMMK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#243631",
            "M": "#95D5B2",  # soft mint
            "L": "#B7E4C7",  # light mint highlight
            "C": "#F6F3E8",  # warm cream pads
        },
    ),
    "cyber_rgb": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKCCDDDDDDDDDDDDPPKK...",
            "..KDK................KDK..",
            ".KCK..................KPK.",
            "KCCK..................KPPK",
            "KDDK..................KDDK",
            "KCPK..................KPCK",
            "KPPK..................KCCK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#0A0B10",
            "D": "#1E222E",
            "C": "#3BF2FF",  # cyan RGB glow
            "P": "#FF4FB8",  # magenta RGB glow
        },
    ),
    "gold_dj": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKDDGGGGGGGGGGGGDDKK...",
            "..KDK................KDK..",
            ".KGK..................KGK.",
            "KDDK..................KDDK",
            "KGGK..................KGGK",
            "KYYK..................KYYK",
            "KGDK..................KGDK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#141210",
            "D": "#242220",
            "G": "#D9A441",  # warm gold
            "Y": "#F7D47A",  # specular gold highlight
        },
    ),
    "cozy_earmuffs": (
        [
            ".....KKKKKKKKKKKKKKKK.....",
            "...KKBBBBBBBBBBBBBBBBKK...",
            "..KBK................KBK..",
            ".KKK..................KKK.",
            "KWWWK................KWWWK",
            "KWCCK................KCCWK",
            "KWCWK................KWCWK",
            "KWWWK................KWWWK",
            ".KKK..................KKK.",
            "..........................",
        ],
        {
            "K": "#2B1E16",
            "B": "#7A543E",  # warm brown band
            "W": "#F7F1E3",  # fluffy cream outer
            "C": "#E3D3BA",  # soft tan fluff shade
        },
    ),
}

# ---------------------------------------------------------------------------
# HEADWEAR sprites (22x11, anchored on crown above eyes)
# ---------------------------------------------------------------------------

_HW_SPECS: Dict[str, Tuple[List[str], Dict[str, str]]] = {
    "cap_striped": (
        [
            "......................",
            "......KKKKKKKKKK......",
            "....KKRRRRWWWRRRKK....",
            "...KRRWWWRRRWWWRRRK...",
            "..KRRRWWWRRRWWWRRRRK..",
            "..KRRWWWRRRWWWRRRRRK..",
            "..KDDDDDDDDDDDDDDDDKK.",
            ".KBBBBBBBBBBBBBBBBBDDK",
            ".KKKKKKKKKKKKKKKKKKKKK",
            "......................",
            "......................",
        ],
        {
            "K": "#141010",
            "R": "#C94A4A",  # crimson stripe
            "W": "#F3ECE1",  # cream stripe
            "D": "#7F2A2A",  # dark rim
            "B": "#2A2E33",  # backward brim tab
        },
    ),
    "cap_checkered": (
        [
            "......................",
            "......KKKKKKKKKK......",
            "....KKWBBWBBWBBWKK....",
            "...KBWBBWBBWBBWBBWK...",
            "..KWBBWBBWBBWBBWBBWK..",
            "..KBWBBWBBWBBWBBWBBK..",
            "..KDDDDDDDDDDDDDDDDKK.",
            ".KBBBBBBBBBBBBBBBBBDDK",
            ".KKKKKKKKKKKKKKKKKKKKK",
            "......................",
            "......................",
        ],
        {
            "K": "#111214",
            "W": "#ECEAE2",
            "B": "#2A3038",
            "D": "#49505C",
        },
    ),
    "beanie": (
        [
            ".........KKKK.........",
            ".......KKTTTTKK.......",
            ".....KKTLLTLLTTKK.....",
            "....KTTLLTLLTLLTTK....",
            "...KTTTLLTLLTLLTTTK...",
            "...KTTLLTLLTLLTLLTK...",
            "..KKKKKKKKKKKKKKKKKK..",
            "..KDDDDLDLDLDLDLDLDK..",
            "..KLLLLDLDLDLDLDLLDK..",
            "..KKKKKKKKKKKKKKKKKK..",
            "......................",
        ],
        {
            "K": "#171411",
            "T": "#C97D5D",  # terracotta knit
            "L": "#E3A382",  # ribbed highlight
            "D": "#8E513A",  # ribbed shadow
        },
    ),
    "nightcap": (
        [
            "...............KKKK...",
            ".............KKNNNNK..",
            "...........KKNNYNNNK..",
            "........KKKNNNNNNNWK..",
            "......KKNNYNNNNNNKWWK.",
            "....KKNNNNNNNNNNK.KK..",
            "...KNNNNYNNNNNNNK.....",
            "..KBBBBBBBBBBBBBBK....",
            "..KWWBWWBWWBWWBWWK....",
            "..KKKKKKKKKKKKKKKK....",
            "......................",
        ],
        {
            "K": "#0D1020",
            "N": "#2D3D75",  # midnight blue
            "B": "#1E2A54",  # dark cuff trim
            "Y": "#FFD86B",  # golden star
            "W": "#F4F2EA",  # fluffy pom & trim
        },
    ),
    "nightcap_striped": (
        [
            "...............KKKK...",
            ".............KKBBWWK..",
            "...........KKBBWWBBK..",
            "........KKKWWBBWWBWK..",
            "......KKBBWWBBWWBKWWK.",
            "....KKWWBBWWBBWWK.KK..",
            "...KBBWWBBWWBBWWK.....",
            "..KBBBBBBBBBBBBBBK....",
            "..KWWWWWWWWWWWWWWK....",
            "..KKKKKKKKKKKKKKKK....",
            "......................",
        ],
        {
            "K": "#101828",
            "B": "#4A78C2",  # classic blue stripe
            "W": "#F6F5F0",  # soft white stripe & pom
        },
    ),
    "nightcap_sakura": (
        [
            "...............KKKK...",
            ".............KKPPPPK..",
            "...........KKPPLPPPK..",
            "........KKKPPPPPPPWK..",
            "......KKPPPLPPPPPKWWK.",
            "....KKPPPPPPPPPPK.KK..",
            "...KPPPLPPPPPPPPK.....",
            "..KDDDDDDDDDDDDDDK....",
            "..KWWWWWWWWWWWWWWK....",
            "..KKKKKKKKKKKKKKKK....",
            "......................",
        ],
        {
            "K": "#331D28",
            "P": "#F5A8C2",  # sakura pink
            "L": "#FAD3E0",  # blossom highlight
            "D": "#D67E9D",  # shaded rose cuff
            "W": "#FFF8F9",  # white fluffy trim
        },
    ),
    "sleep_mask": (
        [
            "......................",
            "......................",
            "......................",
            "...KKKKKKKKKKKKKKKK...",
            "..KPPPLLPPLLPPPLLLPK..",
            "..KPPDPLLPDDPPLPPDPK..",
            "..KPPPPPPPPPPPPPPPPK..",
            "...KKKKKKK..KKKKKKK...",
            "......................",
            "......................",
            "......................",
        ],
        {
            "K": "#24192E",
            "P": "#9A82C9",  # cozy lavender mask
            "L": "#C5B4E3",  # soft highlight
            "D": "#5E478C",  # closed-eye stitch curves
        },
    ),
    "nightcap_moon": (
        [
            "...............KKKK...",
            ".............KKNNNNK..",
            "...........KKNNYNNNK..",
            "........KKKNNNYYNNYK..",
            "......KKNNYNNYNNNKYYK.",
            "....KKNNNNNNNNNNK.KK..",
            "...KNNNYYNNNNNNNK.....",
            "..KDDDDDDDDDDDDDDK....",
            "..KYYYYDDYYYYDDYYK....",
            "..KKKKKKKKKKKKKKKK....",
            "......................",
        ],
        {
            "K": "#080B18",
            "N": "#18244D",  # deep navy
            "D": "#111A38",  # cuff navy
            "Y": "#F5CE5C",  # gold crescent & stars
        },
    ),
    "bucket_sage": (
        [
            "......................",
            "......KKKKKKKKKK......",
            ".....KGGGGGGGGGGK.....",
            "....KGGLLLLLLLLGGK....",
            "....KGGGGGGGGGGGGK....",
            "....KDDDDDDDDDDDDK....",
            "...KGGGGGGGGGGGGGGK...",
            "..KGGLLLLGGGGLLLLGGK..",
            ".KKKKKKKKKKKKKKKKKKKK.",
            "......................",
            "......................",
        ],
        {
            "K": "#141A16",
            "G": "#7EB08D",  # signature sage
            "L": "#A8D1B4",  # light sage weave
            "D": "#4E745A",  # stitched band
        },
    ),
    "crown": (
        [
            "......................",
            ".....K....KK....K.....",
            "....KGK..KGGK..KGK....",
            "....KGGKKGYYGKKGGK....",
            "....KGYGRGYGYGRYGK....",
            "....KGYGGGGGGGGYGK....",
            "....KDDGDDGDDGDDDK....",
            "....KKKKKKKKKKKKKK....",
            "......................",
            "......................",
            "......................",
        ],
        {
            "K": "#23190B",
            "G": "#F0B93A",  # gold
            "Y": "#FFE57F",  # bright gold shine
            "D": "#B8811C",  # shadow gold
            "R": "#E04A5E",  # ruby jewel
        },
    ),
}

# ---------------------------------------------------------------------------
# EYEWEAR sprites (20x7, centered across both eyes)
# ---------------------------------------------------------------------------

_EW_SPECS: Dict[str, Tuple[List[str], Dict[str, str]]] = {
    "pixel_shades": (
        [
            "KKKKKKKKKKKKKKKKKKKK",
            "KBBBBWWBBKKBBWWBBBBK",
            "KBBBWWBBBKKBBBWWBBBK",
            "KBBBBBBBBKKBBBBBBBBK",
            ".KBBBBBBK..KBBBBBBK.",
            "..KKKKKK....KKKKKK..",
            "....................",
        ],
        {
            "K": "#0B0C0E",
            "B": "#1C2128",
            "W": "#E6ECEF",  # crisp pixel glint
        },
    ),
    "round_glasses": (
        [
            "..KKKKKK....KKKKKK..",
            ".KGGLLGGK..KGGLLGGK.",
            "KGGLGGGGLKKLGGGLGGGK",
            "KGGGGGGGG..GGGGGGGGK",
            ".KGGGGGGK..KGGGGGGK.",
            "..KKKKKK....KKKKKK..",
            "....................",
        ],
        {
            "K": "#2E2620",  # warm tortoiseshell frame
            "G": "#C7E4EA88",  # soft glass tint
            "L": "#FFFFFFCC",  # lens reflection
        },
    ),
    "amber_aviators": (
        [
            "KKKKKKKKKKKKKKKKKKKK",
            "KMAAAAAMMMMMMAAAAAMK",
            "KMAALAAAK..KAAALAAAK",
            "KMAAAAAMK..KMAAAAAMK",
            ".KAAAAMK....KMAAAAK.",
            "..KKKKK......KKKKK..",
            "....................",
        ],
        {
            "K": "#3B2814",  # dark bronze frame
            "M": "#D9A441",  # gold bridge/rim
            "A": "#D47A2CD8",  # amber tinted lens
            "L": "#FFD68ACC",  # amber reflection
        },
    ),
    "cyber_visor": (
        [
            "KKKKKKKKKKKKKKKKKKKK",
            "KCCWWWWCCCCCCCCCCPPK",
            "KCCCCCCCCCCPPPPPCPPK",
            "KDDDDDCCPPPPPDDDDDDK",
            ".KKKKKKKKKKKKKKKKKK.",
            "....................",
            "....................",
        ],
        {
            "K": "#0E0F18",
            "C": "#2EE6F5E0",  # neon cyan visor
            "P": "#F24EB4E0",  # neon magenta sweep
            "W": "#FFFFFFEE",  # crisp sheen
            "D": "#1E263D",  # lower shade
        },
    ),
    "star_shades": (
        [
            "...KK..........KK...",
            ".KKYYKK..KK..KKYYKK.",
            "KYYWWYYKKYYKKYYWWYYK",
            ".KYYYYK..KK..KYYYYK.",
            ".KY..YK......KY..YK.",
            "....................",
            "....................",
        ],
        {
            "K": "#381B2C",
            "Y": "#FF6FA5",  # playful pink-gold star
            "W": "#FFF3A1",  # sparkle highlight
        },
    ),
    "half_rim": (
        [
            "KKKKKKKKKKKKKKKKKKKK",
            "KMMGGMMKK..KKMMGGMMK",
            ".KGLLGK......KGLLGK.",
            ".KGGGGK......KGGGGK.",
            "..KKKK........KKKK..",
            "....................",
            "....................",
        ],
        {
            "K": "#1D2228",  # dark metal top bar
            "M": "#4F5B66",  # brushed steel highlight
            "G": "#D6E8EE66",  # clear glass tint
            "L": "#FFFFFFBB",  # reflection
        },
    ),
    "cat_eye": (
        [
            "KK..KKK......KKK..KK",
            "KBBBBBKKGGGGKKBBBBBK",
            ".KBLBGK......KGBLBK.",
            ".KBBBBK......KBBBBK.",
            "..KKKK........KKKK..",
            "....................",
            "....................",
        ],
        {
            "K": "#241016",
            "B": "#8C2D46",  # retro burgundy frame
            "G": "#E0B24C",  # gold bridge & corner studs
            "L": "#F7E5ECAA",  # soft lens glint
        },
    ),
    "heart_shades": (
        [
            ".KK..KK......KK..KK.",
            "KRRKKRRK.KK.KRRKKRRK",
            "KRLRRRPKKKKKPRRRLRRK",
            ".KRRRRK......KRRRRK.",
            "..KRRK........KRRK..",
            "...KK..........KK...",
            "....................",
        ],
        {
            "K": "#3D1627",
            "R": "#F06292",  # rose pink lens
            "P": "#F8BBD0",  # soft inner tint
            "L": "#FFFFFFCC",  # sparkle highlight
        },
    ),
    "monocle": (
        [
            "............GGGGGG..",
            "...........GGLLGGGG.",
            "...........GGLGGGGG.",
            "...........GGGGGGGG.",
            "............GGGGGGK.",
            "..................K.",
            ".................K..",
        ],
        {
            "G": "#E2B13C",  # gold rim
            "L": "#E8F6FFCC",  # glint
            "K": "#C49228",  # tiny hanging chain
        },
    ),
    "nerd_glasses": (
        [
            "KKKKKKKKKKKKKKKKKKKK",
            "KKGGGGKKWWWWKKGGGGKK",
            "KKGLGGKKWWWWKKGLGGKK",
            "KKGGGGKK....KKGGGGKK",
            "KKKKKKKK....KKKKKKKK",
            "....................",
            "....................",
        ],
        {
            "K": "#101214",  # thick black frame
            "W": "#F2EFE8",  # white tape bridge
            "G": "#D6EEF588",  # lens
            "L": "#FFFFFFCC",  # reflection
        },
    ),
}


def get_sprite(slot: str, variant_id: str) -> QImage | None:
    """Return cached nearest-neighbor QImage for (slot, variant_id)."""
    if not variant_id or variant_id == "none":
        return None
    key = (slot, variant_id)
    hit = _IMAGE_CACHE.get(key)
    if hit is not None:
        return hit
    table = {
        "headphones": _HP_SPECS,
        "headwear": _HW_SPECS,
        "eyewear": _EW_SPECS,
    }.get(slot, {})
    spec = table.get(variant_id)
    if spec is None:
        return None
    rows, pal = spec
    img = _grid_to_qimage(rows, pal)
    _IMAGE_CACHE[key] = img
    return img


def _get_scaled_pixmap(slot: str, variant_id: str, flip: bool, tw: int, th: int) -> QPixmap | None:
    """Return cached nearest-neighbor QPixmap keyed by (slot, variant_id, flip, tw, th)."""
    tw = max(1, int(round(tw)))
    th = max(1, int(round(th)))
    key = (slot, variant_id, bool(flip), tw, th)
    hit = _SCALED_CACHE.get(key)
    if hit is not None:
        return hit
    img = get_sprite(slot, variant_id)
    if img is None:
        return None
    if flip:
        img = img.mirrored(True, False)
    if len(_SCALED_CACHE) > 256:
        _SCALED_CACHE.clear()
    pm = QPixmap.fromImage(
        img.scaled(tw, th, Qt.IgnoreAspectRatio, Qt.FastTransformation)
    )
    _SCALED_CACHE[key] = pm
    return pm


# ---------------------------------------------------------------------------
# Head anchor table per render rig
# ---------------------------------------------------------------------------
# Returns normalized coordinates relative to the drawn sprite rect (x, y, w, h):
#   (cx, crown_y, eye_y, head_w_frac, hp_y_frac)
def _head_anchor(rig_kind: str, flip: bool, sleeping: bool = False) -> Tuple[float, float, float, float, float]:
    if rig_kind == "comnyang":
        # 42x44 canvas: Comnyang cats sleep sitting upright, so keep upright anchor
        cx = (42.0 - 21.5) / 42.0 if flip else 21.5 / 42.0
        return cx, 10.5 / 44.0, 17.5 / 44.0, 0.56, 9.2 / 44.0
    if rig_kind == "side_walk":
        # 30x26 canvas: round head on the right (x=15..26, cx=20.5, headband shifted up ~2px)
        cx = (30.0 - 20.5) / 30.0 if flip else 20.5 / 30.0
        return cx, 5.5 / 26.0, 8.8 / 26.0, 0.44, 3.4 / 26.0
    if sleeping:
        # Built-in 32x32 sleep sprite curls down (bbox y=13..29 vs sit_a y=3..29)
        # Resting head sits lower and slightly left.
        cx = (32.0 - 11.0) / 32.0 if flip else 11.0 / 32.0
        return cx, 16.0 / 32.0, 20.6 / 32.0, 0.56, 15.2 / 32.0
    # Built-in zone-mapped 32x32 standing/sitting canvas
    cx = (32.0 - 14.5) / 32.0 if flip else 14.5 / 32.0
    return cx, 6.8 / 32.0, 12.5 / 32.0, 0.62, 5.6 / 32.0


def draw_accessories(
    p: QPainter,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    headwear: str = "none",
    eyewear: str = "none",
    headphones: str = "none",
    rig_kind: str = "builtin",
    flip: bool = False,
    bob_px: float = 0.0,
    peeking: bool = False,
    sleeping: bool = False,
) -> None:
    """Draw all active accessory slots anchored to the cat's head using cached
    nearest-neighbor QPixmaps."""
    try:
        if not any(v and v != "none" for v in (headwear, eyewear, headphones)):
            return

        cx_f, crown_f, eye_f, hw_f, hp_f = _head_anchor(rig_kind, flip, sleeping=sleeping)
        head_cx = x + w * cx_f
        pose_dy = h * 0.04 if peeking else 0.0
        crown_y = y + h * crown_f + bob_px + pose_dy
        hp_top_y = y + h * hp_f + bob_px + pose_dy
        eye_y = y + h * eye_f + bob_px + pose_dy
        head_w = max(8.0, w * hw_f)

        # Layer order: headphones -> eyewear -> headwear
        if not peeking and headphones and headphones != "none":
            src = get_sprite("headphones", headphones)
            if src is not None:
                dw = head_w * 1.24
                dh = dw * (src.height() / max(1, src.width()))
                pm = _get_scaled_pixmap("headphones", headphones, flip, int(round(dw)), int(round(dh)))
                if pm is not None:
                    p.drawPixmap(int(round(head_cx - pm.width() * 0.5)), int(round(hp_top_y)), pm)

        if eyewear and eyewear != "none":
            src = get_sprite("eyewear", eyewear)
            if src is not None:
                ew = head_w * (0.68 if rig_kind == "side_walk" else 0.78)
                eh = ew * (src.height() / max(1, src.width()))
                ex = head_cx - ew * 0.5
                if rig_kind == "side_walk":
                    ex += (-ew * 0.10 if flip else ew * 0.10)
                pm = _get_scaled_pixmap("eyewear", eyewear, flip, int(round(ew)), int(round(eh)))
                if pm is not None:
                    p.drawPixmap(int(round(ex)), int(round(eye_y - pm.height() * 0.45)), pm)

        if not peeking and headwear and headwear != "none":
            src = get_sprite("headwear", headwear)
            if src is not None:
                hw_ = head_w * (0.94 if headwear == "sleep_mask" else 1.06)
                hh_ = hw_ * (src.height() / max(1, src.width()))
                pm = _get_scaled_pixmap("headwear", headwear, flip, int(round(hw_)), int(round(hh_)))
                if pm is not None:
                    # Sleep Mask pulls down over the eyes when sleeping, rests on forehead when awake
                    my = (eye_y - pm.height() * 0.50) if (headwear == "sleep_mask" and sleeping) else (crown_y - pm.height() * 0.76)
                    p.drawPixmap(
                        int(round(head_cx - pm.width() * 0.5)),
                        int(round(my)),
                        pm,
                    )
    except Exception:
        pass


def render_preview(slot: str, variant_id: str, size: int = 44) -> QPixmap:
    """Render a crisp nearest-neighbor preview pixmap for Wardrobe cards."""
    key = (slot, variant_id, size)
    hit = _PREVIEW_CACHE.get(key)
    if hit is not None and not hit.isNull():
        return hit

    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    img = get_sprite(slot, variant_id)
    if img is not None:
        scaled = img.scaled(
            size - 6, size - 6,
            Qt.KeepAspectRatio,
            Qt.FastTransformation,
        )
        p = QPainter(pm)
        p.drawImage(
            (size - scaled.width()) // 2,
            (size - scaled.height()) // 2,
            scaled,
        )
        p.end()
    else:
        # Subtle empty glyph for "None"
        p = QPainter(pm)
        p.setPen(QColor("#5C6660"))
        p.drawEllipse(size // 2 - 8, size // 2 - 8, 16, 16)
        p.drawLine(size // 2 - 6, size // 2 + 6, size // 2 + 6, size // 2 - 6)
        p.end()

    _PREVIEW_CACHE[key] = pm
    return pm
