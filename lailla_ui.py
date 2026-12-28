"""Lailla v1.0.0 settings UI — Botanical Obsidian & Sage theme.

Palette:
  Background : #111312 (botanical obsidian)
  Surface    : #191C1A (sidebar & elevated cards)
  Hover      : #222724 (subtle hover surface)
  Border     : #272C29 (crisp 1px border)
  Text       : #ECECE7 (warm stone white)
  Muted      : #8E9690 (muted sage-grey)
  Accent     : #7EB08D (sage green, #111312 text on filled controls)
"""

from __future__ import annotations

import os
import time

from PySide6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QRectF,
    Qt,
    QTimer,
    QUrl,
    Property,
    Signal,
)
from PySide6.QtGui import (
    QColor,
    QDesktopServices,
    QPainter,
    QPainterPath,
    QPixmap,
)
from PySide6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

BG = "#111312"
CARD = "#191C1A"
HOVER = "#222724"
BORDER = "#272C29"
TEXT = "#ECECE7"
MUTED = "#8E9690"
ACCENT = "#7EB08D"
ACCENT_SOFT = "#1E2620"
ACCENT_BORDER = "#314437"

LAILLA_QSS = f"""
QWidget#lailla_root {{
    background: {BG};
    color: {TEXT};
    font-family: "Segoe UI", "Inter", system-ui, sans-serif;
    font-size: 13px;
}}
QFrame#sidebar {{
    background: {CARD};
    border-right: 1px solid {BORDER};
}}
QLabel {{
    color: {TEXT};
    background: transparent;
}}
QLabel#brand {{
    font-size: 20px;
    font-weight: 700;
    color: {TEXT};
    letter-spacing: 0.3px;
}}
QLabel#version {{
    font-size: 11px;
    color: {MUTED};
    font-weight: 500;
}}
QLabel#page_title {{
    font-size: 22px;
    font-weight: 700;
    color: {TEXT};
}}
QLabel#page_sub {{
    font-size: 13px;
    color: {MUTED};
}}
QLabel#card_title {{
    font-size: 14px;
    font-weight: 600;
    color: {TEXT};
}}
QLabel#muted {{
    font-size: 12px;
    color: {MUTED};
}}
QLabel#badge {{
    font-size: 11px;
    font-weight: 600;
    color: {ACCENT};
    background: {ACCENT_SOFT};
    border: 1px solid {ACCENT_BORDER};
    border-radius: 6px;
    padding: 2px 8px;
}}
QFrame#card {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#skin_card {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#skin_card:hover {{
    background: {HOVER};
    border: 1px solid #39423D;
}}
QFrame#skin_card[active="true"] {{
    background: {ACCENT_SOFT};
    border: 2px solid {ACCENT};
}}
QListWidget#nav {{
    background: transparent;
    border: none;
    outline: none;
    font-size: 13px;
    font-weight: 500;
}}
QListWidget#nav::item {{
    color: {MUTED};
    padding: 10px 14px;
    margin: 2px 0;
    border-radius: 9px;
}}
QListWidget#nav::item:hover {{
    background: {HOVER};
    color: {TEXT};
}}
QListWidget#nav::item:selected {{
    background: {ACCENT_SOFT};
    color: {ACCENT};
    font-weight: 600;
    border: 1px solid {ACCENT_BORDER};
}}
QPushButton {{
    background: {HOVER};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton:hover {{
    background: #2A302C;
    border-color: #3A423D;
}}
QPushButton:pressed {{
    background: #1C201E;
}}
QPushButton#primary {{
    background: {ACCENT};
    color: {BG};
    border: 1px solid {ACCENT};
    font-weight: 600;
}}
QPushButton#primary:hover {{
    background: #8FC09D;
    border-color: #8FC09D;
}}
QPushButton#pill {{
    background: {HOVER};
    color: {MUTED};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 6px 11px;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton#pill:hover {{
    color: {TEXT};
    border-color: #39423D;
}}
QPushButton#pill:checked {{
    background: {ACCENT};
    color: {BG};
    border-color: {ACCENT};
    font-weight: 600;
}}
QPushButton#danger {{
    background: #221B1B;
    color: #D49494;
    border: 1px solid #3A2A2A;
}}
QPushButton#danger:hover {{
    background: #2C2222;
}}
QScrollArea {{
    background: transparent;
    border: none;
}}
QWidget#scroll_inner {{
    background: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 4px 0;
}}
QScrollBar::handle:vertical {{
    background: #2C332F;
    border-radius: 4px;
    min-height: 28px;
}}
QScrollBar::handle:vertical:hover {{
    background: #3B443F;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QSlider::groove:horizontal {{
    height: 6px;
    background: {BORDER};
    border-radius: 3px;
}}
QSlider::sub-page:horizontal {{
    background: {ACCENT};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
    background: {TEXT};
    border: 2px solid {ACCENT};
}}
"""


def _load_rounded_pfp(path: str, size: int = 104, radius: int = 18) -> QPixmap | None:
    """Load an image cropped to a rounded square with smooth antialiasing."""
    if not os.path.exists(path):
        return None
    src = QPixmap(path)
    if src.isNull():
        return None
    scaled = src.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    x = max(0, (scaled.width() - size) // 2)
    y = max(0, (scaled.height() - size) // 2)
    cropped = scaled.copy(x, y, size, size)

    out = QPixmap(size, size)
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setRenderHint(QPainter.SmoothPixmapTransform, True)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, size, size), radius, radius)
    p.setClipPath(clip)
    p.drawPixmap(0, 0, cropped)
    p.end()
    return out


class ToggleSwitch(QWidget):
    """Smooth custom pill toggle switch."""
    toggled = Signal(bool)

    def __init__(self, checked: bool = False, parent: QWidget | None = None):
        super().__init__(parent)
        self._checked = bool(checked)
        self._pos = 1.0 if self._checked else 0.0
        self.setFixedSize(42, 24)
        self.setCursor(Qt.PointingHandCursor)
        self._anim = QPropertyAnimation(self, b"thumb_pos", self)
        self._anim.setDuration(140)
        self._anim.setEasingCurve(QEasingCurve.InOutCubic)

    def get_thumb_pos(self) -> float:
        return self._pos

    def set_thumb_pos(self, v: float):
        self._pos = float(v)
        self.update()

    thumb_pos = Property(float, get_thumb_pos, set_thumb_pos)

    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, val: bool, emit: bool = False):
        val = bool(val)
        if val == self._checked:
            return
        self._checked = val
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if val else 0.0)
        self._anim.start()
        if emit:
            self.toggled.emit(val)

    def mouseReleaseEvent(self, ev):
        if ev.button() == Qt.LeftButton and self.isEnabled():
            self.setChecked(not self._checked, emit=True)
        super().mouseReleaseEvent(ev)

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        track_col = QColor(ACCENT) if self._checked else QColor(BORDER)
        if not self.isEnabled():
            track_col.setAlpha(110)
        p.setPen(Qt.NoPen)
        p.setBrush(track_col)
        p.drawRoundedRect(0, 0, w, h, h / 2.0, h / 2.0)

        pad = 3
        d = h - 2 * pad
        x = pad + (w - 2 * pad - d) * self._pos
        thumb = QColor(BG) if self._checked else QColor(TEXT)
        if not self.isEnabled():
            thumb.setAlpha(150)
        p.setBrush(thumb)
        p.drawEllipse(QRectF(x, pad, d, d))
        p.end()


class SegmentedPills(QWidget):
    """Horizontal row of pill buttons acting as a crisp single-choice selector."""
    changed = Signal(object)

    def __init__(self, options: list[tuple[str, object]], value: object = None,
                 parent: QWidget | None = None):
        super().__init__(parent)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self._btns: dict[object, QPushButton] = {}
        for label, val in options:
            btn = QPushButton(label)
            btn.setObjectName("pill")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, v=val: self.changed.emit(v))
            self._group.addButton(btn)
            self._btns[val] = btn
            lay.addWidget(btn)
        lay.addStretch(1)
        self.set_value(value)

    def set_value(self, val: object):
        btn = self._btns.get(val)
        if btn is not None:
            btn.setChecked(True)


class SkinCard(QFrame):
    """Clickable visual skin card with crisp centered 64x64 pixel preview."""
    clicked = Signal(str)

    def __init__(self, skin_id: str, name: str, subtitle: str,
                 pixmap: QPixmap | None, active: bool = False):
        super().__init__()
        self.skin_id = skin_id
        self.setObjectName("skin_card")
        self.setProperty("active", "true" if active else "false")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(136)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 12, 10, 10)
        lay.setSpacing(6)
        lay.setAlignment(Qt.AlignCenter)

        self._pixmap = pixmap
        self.thumb = QLabel()
        self.thumb.setFixedSize(74, 74)
        self.thumb.setContentsMargins(0, 0, 0, 0)
        self.thumb.setAlignment(Qt.AlignCenter)
        self.thumb.setScaledContents(False)
        self.thumb.setStyleSheet(
            f"background:{BG}; border:1px solid {BORDER}; border-radius:10px; padding:2px;")
        if self._pixmap is not None and not self._pixmap.isNull():
            self.thumb.setPixmap(self._pixmap)
        lay.addWidget(self.thumb, 0, Qt.AlignHCenter)

        self._name_lbl = QLabel(name)
        self._name_lbl.setAlignment(Qt.AlignCenter)
        self._name_lbl.setStyleSheet(
            f"font-size:12px; font-weight:600; color:{ACCENT if active else TEXT};")
        lay.addWidget(self._name_lbl)

        sub = QLabel(subtitle)
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet(f"font-size:10px; color:{MUTED};")
        lay.addWidget(sub)

    def set_active(self, active: bool):
        self.setProperty("active", "true" if active else "false")
        self._name_lbl.setStyleSheet(
            f"font-size:12px; font-weight:600; color:{ACCENT if active else TEXT};")
        self.style().unpolish(self)
        self.style().polish(self)

    def mouseReleaseEvent(self, ev):
        if ev.button() == Qt.LeftButton:
            self.clicked.emit(self.skin_id)
        super().mouseReleaseEvent(ev)


def _make_card(title: str | None = None, subtitle: str | None = None) -> tuple[QFrame, QVBoxLayout]:
    card = QFrame()
    card.setObjectName("card")
    lay = QVBoxLayout(card)
    lay.setContentsMargins(18, 16, 18, 16)
    lay.setSpacing(10)
    if title:
        tl = QLabel(title)
        tl.setObjectName("card_title")
        lay.addWidget(tl)
    if subtitle:
        sl = QLabel(subtitle)
        sl.setObjectName("muted")
        sl.setWordWrap(True)
        lay.addWidget(sl)
    return card, lay


def _make_toggle_row(title: str, desc: str, checked: bool, on_toggle,
                     enabled: bool = True, badge: str | None = None) -> tuple[QWidget, ToggleSwitch]:
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 2, 0, 2)
    lay.setSpacing(12)
    left = QVBoxLayout()
    left.setSpacing(1)
    top = QHBoxLayout()
    top.setSpacing(8)
    tl = QLabel(title)
    tl.setStyleSheet(f"font-size:13px; font-weight:500; color:{TEXT};")
    top.addWidget(tl)
    if badge:
        bl = QLabel(badge)
        bl.setObjectName("badge")
        top.addWidget(bl)
    top.addStretch(1)
    left.addLayout(top)
    if desc:
        dl = QLabel(desc)
        dl.setObjectName("muted")
        left.addWidget(dl)
    lay.addLayout(left, 1)
    sw = ToggleSwitch(checked)
    sw.setEnabled(enabled)
    if enabled and on_toggle is not None:
        sw.toggled.connect(on_toggle)
    lay.addWidget(sw, 0, Qt.AlignVCenter)
    return w, sw


def _wrap_scroll(content: QWidget) -> QScrollArea:
    sc = QScrollArea()
    sc.setWidgetResizable(True)
    sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    content.setObjectName("scroll_inner")
    sc.setWidget(content)
    return sc


class LaillaSettingsWindow(QWidget):
    """Botanical Obsidian & Sage settings window for Lailla v1.0.0."""

    def __init__(self, mgr):
        super().__init__()
        self.mgr = mgr
        self._mod = None
        self._thumb_cache: dict[str, QPixmap] = {}
        self._skin_cards: dict[str, SkinCard] = {}
        import lailla_paths
        self._pfp_path = lailla_paths.get_resource_path("assets", "lailla_pfp.jpg")
        self.setObjectName("lailla_root")
        self.setWindowTitle("Lailla Settings")
        self.resize(940, 680)
        self.setMinimumSize(820, 560)
        self.setStyleSheet(LAILLA_QSS)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---- Sidebar ----
        sb = QFrame()
        sb.setObjectName("sidebar")
        sb.setFixedWidth(212)
        sbl = QVBoxLayout(sb)
        sbl.setContentsMargins(18, 22, 18, 18)
        sbl.setSpacing(14)

        head = QHBoxLayout()
        head.setSpacing(10)
        self._sb_pic = QLabel()
        self._sb_pic.setFixedSize(40, 40)
        self._sb_pic.setAlignment(Qt.AlignCenter)
        head.addWidget(self._sb_pic)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        brand = QLabel("Lailla")
        brand.setObjectName("brand")
        ver = QLabel("v1.0.0")
        ver.setObjectName("version")
        titles.addWidget(brand)
        titles.addWidget(ver)
        head.addLayout(titles, 1)
        sbl.addLayout(head)

        self.nav = QListWidget()
        self.nav.setObjectName("nav")
        for label in ("Wardrobe", "Behavior", "Playground", "System", "About"):
            self.nav.addItem(label)
        self.nav.setCurrentRow(0)
        sbl.addWidget(self.nav, 1)

        quit_btn = QPushButton("Quit Lailla")
        quit_btn.setObjectName("danger")
        quit_btn.clicked.connect(lambda: self._quit())
        sbl.addWidget(quit_btn)

        root.addWidget(sb)

        # ---- Content stack ----
        self.stack = QStackedWidget()
        root.addWidget(self.stack, 1)

        self._build_all_pages()
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)

    def _api(self):
        if self._mod is None:
            import sys
            m = sys.modules.get("__main__")
            if m is not None and hasattr(m, "CAT_ART"):
                self._mod = m
            else:
                import main
                self._mod = main
        return self._mod

    def _cat(self):
        return self.mgr.primary()

    def _quit(self):
        from PySide6.QtWidgets import QApplication
        QApplication.instance().quit()

    def _render_skin_thumb(self, skin_id: str, data: dict, is_comnyang: bool) -> QPixmap | None:
        return self.render_skin_preview(skin_id, size=56, data=data, is_comnyang=is_comnyang)

    def render_skin_preview(self, skin_id: str, size: int = 56,
                            data: dict | None = None,
                            is_comnyang: bool | None = None) -> QPixmap | None:
        """Render one idle frame using the exact desktop renderer, auto-crop to
        its visible pixels (getbbox), center on a square transparent canvas, and
        scale to `size`x`size` with Qt.FastTransformation."""
        hit = self._thumb_cache.get(skin_id)
        if hit is not None and not hit.isNull():
            return hit
        mod = self._api()
        art = mod.CAT_ART
        if art is None:
            raise RuntimeError("CAT_ART is not loaded yet")

        from PIL import Image
        from PySide6.QtGui import QImage

        if is_comnyang is None:
            is_comnyang = str(skin_id).startswith("cm:")
        if is_comnyang:
            import comnyang_rig
            if data is None:
                _, data = mod.load_comnyang_skin_by_id(skin_id)
            masks = mod._COMNYANG_MASKS or comnyang_rig._load_canonical_masks(mod.COMNYANG_DIR)
            mod._COMNYANG_MASKS = masks
            rig = comnyang_rig.ComnyangRig(data, masks, skin_id)
            qsrc = rig.compose("sit_a", gaze=(0, 0), include_eyes=True)
        else:
            if data is None:
                _, data = mod.load_skin_by_id(skin_id)
            preview = art.clone_for_preview()
            preview.apply_skin(data, skin_id)
            qsrc = preview.full("sit_a")

        qrgba = qsrc.convertToFormat(QImage.Format_RGBA8888)
        w, h = qrgba.width(), qrgba.height()
        pil_img = Image.frombytes("RGBA", (w, h), bytes(qrgba.constBits()), "raw", "RGBA")

        # Auto-crop to visible opaque pixels, then center on a square canvas
        bbox = pil_img.getbbox()
        if bbox is not None:
            pil_img = pil_img.crop(bbox)
        side = max(pil_img.width, pil_img.height, 1) + 2
        square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        square.paste(pil_img, ((side - pil_img.width) // 2, (side - pil_img.height) // 2))

        raw = square.convert("RGBA").tobytes("raw", "RGBA")
        qimg = QImage(raw, side, side, side * 4, QImage.Format_RGBA8888).copy()
        pm = QPixmap.fromImage(qimg).scaled(
            size, size, Qt.KeepAspectRatio, Qt.FastTransformation
        )
        if not pm.isNull():
            self._thumb_cache[skin_id] = pm
        return pm

    def _refresh_sb_pic(self):
        mod = self._api()
        art = mod.CAT_ART
        if art is None:
            return
        try:
            raw = art.full("sit_a")
            pm = QPixmap.fromImage(raw.scaled(38, 38, Qt.KeepAspectRatio, Qt.FastTransformation))
            self._sb_pic.setPixmap(pm)
        except Exception:
            pass

    def _build_all_pages(self):
        while self.stack.count():
            w = self.stack.widget(0)
            self.stack.removeWidget(w)
            w.deleteLater()
        self._thumb_cache.clear()
        self._skin_cards.clear()

        self.stack.addWidget(self._build_wardrobe_page())
        self.stack.addWidget(self._build_behavior_page())
        self.stack.addWidget(self._build_playground_page())
        self.stack.addWidget(self._build_system_page())
        self.stack.addWidget(self._build_about_page())
        self._refresh_sb_pic()

    def rebuild(self):
        cur = max(0, self.nav.currentRow())
        self._build_all_pages()
        self.nav.setCurrentRow(min(cur, self.stack.count() - 1))

    # ------------------------------------------------------------ Wardrobe ----
    def _build_wardrobe_page(self) -> QWidget:
        mod = self._api()
        cat = self._cat()
        cur_skin = self.mgr.cfg["global"].get("skin", "cm:comnyang-pattern-goose")

        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(16)

        hdr = QHBoxLayout()
        ht = QVBoxLayout()
        ht.setSpacing(2)
        t = QLabel("Wardrobe")
        t.setObjectName("page_title")
        s = QLabel("Pick a look for Lailla. Changes apply live.")
        s.setObjectName("page_sub")
        ht.addWidget(t)
        ht.addWidget(s)
        hdr.addLayout(ht, 1)

        cust_btn = QPushButton("Customize Skin")
        cust_btn.clicked.connect(lambda: self.mgr.open_skin_editor())
        imp_btn = QPushButton("Import Skin")
        imp_btn.setObjectName("primary")
        imp_btn.clicked.connect(lambda: self.mgr.import_skin())
        hdr.addWidget(cust_btn)
        hdr.addWidget(imp_btn)
        lay.addLayout(hdr)

        # User's custom cat profile header (defaults to "Lailla" + active skin preview)
        prof_card, prof_lay = _make_card()
        prow = QHBoxLayout()
        prow.setSpacing(16)

        self._user_pfp_lbl = QLabel()
        self._user_pfp_lbl.setFixedSize(64, 64)
        self._user_pfp_lbl.setAlignment(Qt.AlignCenter)
        self._user_pfp_lbl.setStyleSheet(
            f"background:{BG}; border:1px solid {BORDER}; border-radius:14px;")
        prow.addWidget(self._user_pfp_lbl)

        pinfo = QVBoxLayout()
        pinfo.setSpacing(2)
        cur_name = self.mgr.cfg["global"].get("custom_cat_name") or "Lailla"
        self._user_name_lbl = QLabel(cur_name)
        self._user_name_lbl.setStyleSheet(f"font-size:18px; font-weight:700; color:{TEXT};")
        psub = QLabel("Your desktop companion")
        psub.setObjectName("muted")
        pinfo.addStretch(1)
        pinfo.addWidget(self._user_name_lbl)
        pinfo.addWidget(psub)
        pinfo.addStretch(1)
        prow.addLayout(pinfo, 1)

        rename_btn = QPushButton("Rename")
        rename_btn.clicked.connect(self._on_rename_cat)
        pfp_btn = QPushButton("Upload PFP")
        pfp_btn.clicked.connect(self._on_upload_pfp)
        prow.addWidget(rename_btn)
        prow.addWidget(pfp_btn)
        if self.mgr.cfg["global"].get("custom_cat_pfp"):
            rst_btn = QPushButton("Reset PFP")
            rst_btn.clicked.connect(self._on_reset_pfp)
            prow.addWidget(rst_btn)

        prof_lay.addLayout(prow)
        lay.addWidget(prof_card)
        self._refresh_user_pfp()

        sz_card, sz_lay = _make_card("Size", "Nearest-neighbor pixel scaling from 2x to 10x.")
        cur_scale = cat.scale if cat else 6
        self._size_pills = SegmentedPills(
            [(f"{x}x", x) for x in (2, 3, 4, 5, 6, 8, 10)],
            value=cur_scale,
        )
        self._size_pills.changed.connect(self._on_size_changed)
        sz_lay.addWidget(self._size_pills)
        lay.addWidget(sz_card)

        # Accessories (universal 3-slot pixel overlays)
        import accessories
        g = self.mgr.cfg["global"]
        self._acc_cards = {"headphones": {}, "headwear": {}, "eyewear": {}}
        acc_card, acc_lay = _make_card(
            "Accessories",
            "Mix and match pixel headphones, hats, and eyewear across every cat.",
        )
        r_rand, _ = _make_toggle_row(
            "Randomize occasionally",
            "Switch up Lailla's outfit every ~8 minutes while awake.",
            bool(g.get("accessory_randomize", False)),
            lambda _v: self.mgr.toggle_accessory_randomize(),
        )
        acc_lay.addWidget(r_rand)

        for slot in ("headphones", "headwear", "eyewear"):
            sl_lbl = QLabel(accessories.SLOT_LABELS[slot])
            sl_lbl.setStyleSheet(f"font-size:12px; font-weight:600; color:{TEXT}; margin-top:6px;")
            acc_lay.addWidget(sl_lbl)
            cur_vid = g.get(accessories.SLOT_CONFIG_KEYS[slot], "none")
            sg = QGridLayout()
            sg.setSpacing(8)
            for idx, (vid, vlabel) in enumerate(accessories.SLOT_OPTIONS[slot]):
                pm = accessories.render_preview(slot, vid, size=40)
                card = SkinCard(vid, vlabel, "", pm, active=(vid == cur_vid))
                card.clicked.connect(
                    lambda chosen_vid, s_key=slot: self._on_accessory_clicked(s_key, chosen_vid)
                )
                self._acc_cards[slot][vid] = card
                sg.addWidget(card, idx // 4, idx % 4)
            acc_lay.addLayout(sg)
        lay.addWidget(acc_card)

        # Section 1: Custom JSON Cats (from Lailla_skins/)
        cm_list = mod.list_all_comnyang_skins()
        cm_card, cm_lay = _make_card(
            "Custom JSON Cats",
            "Layered pixel rigs loaded from Lailla_skins/.",
        )
        cm_grid = QGridLayout()
        cm_grid.setSpacing(10)
        for idx, (sid, sname, _sp, sdata) in enumerate(cm_list):
            pm = self._render_skin_thumb(sid, sdata, True)
            card = SkinCard(sid, sname, "Rigged Cat", pm, active=(sid == cur_skin))
            card.clicked.connect(self._on_skin_clicked)
            self._skin_cards[sid] = card
            cm_grid.addWidget(card, idx // 3, idx % 3)
        cm_lay.addLayout(cm_grid)
        lay.addWidget(cm_card)

        # Section 2: Built-in Cats (from skins/)
        bi_list = mod.list_skins()
        bi_card, bi_lay = _make_card(
            "Built-in Cats",
            "Zone-mapped skins loaded from skins/.",
        )
        bi_grid = QGridLayout()
        bi_grid.setSpacing(10)
        for idx, (sid, sname, _sp, sdata) in enumerate(bi_list):
            pat = str(sdata.get("pattern", "tabby")).replace("_", " ").title()
            pm = self._render_skin_thumb(sid, sdata, False)
            card = SkinCard(sid, sname, pat, pm, active=(sid == cur_skin))
            card.clicked.connect(self._on_skin_clicked)
            self._skin_cards[sid] = card
            bi_grid.addWidget(card, idx // 3, idx % 3)
        bi_lay.addLayout(bi_grid)
        lay.addWidget(bi_card)

        comp_card, comp_lay = _make_card("Companions", "Keep one Lailla or add a second cat to your desk.")
        crow = QHBoxLayout()
        add_btn = QPushButton("Add Cat")
        add_btn.clicked.connect(lambda: (self.mgr.add_cat(), self.rebuild()))
        rem_btn = QPushButton("Remove Active Cat")
        rem_btn.setObjectName("danger")
        rem_btn.setEnabled(len(self.mgr.cats) > 1)
        rem_btn.clicked.connect(lambda: (self.mgr.remove_cat(self._cat()), self.rebuild()))
        crow.addWidget(add_btn)
        crow.addWidget(rem_btn)
        crow.addStretch(1)
        comp_lay.addLayout(crow)
        lay.addWidget(comp_card)

        lay.addStretch(1)
        return _wrap_scroll(page)

    def _on_size_changed(self, s):
        for c in self.mgr.cats:
            c.set_scale(int(s))

    def _refresh_user_pfp(self):
        lbl = getattr(self, "_user_pfp_lbl", None)
        if lbl is None:
            return
        custom_path = self.mgr.cfg["global"].get("custom_cat_pfp") or ""
        if custom_path and os.path.exists(custom_path):
            pm = _load_rounded_pfp(custom_path, size=60, radius=12)
            if pm is not None:
                lbl.setPixmap(pm)
                return
        cur_skin = self.mgr.cfg["global"].get("skin", "cm:comnyang-pattern-goose")
        pm = self.render_skin_preview(cur_skin, size=56)
        if pm is not None:
            lbl.setPixmap(pm)

    def _on_rename_cat(self):
        cur = self.mgr.cfg["global"].get("custom_cat_name") or "Lailla"
        name, ok = QInputDialog.getText(self, "Rename your cat", "Cat name:", text=cur)
        if ok:
            self.mgr.set_custom_cat_name(name)
            self._user_name_lbl.setText(self.mgr.cfg["global"].get("custom_cat_name") or "Lailla")

    def _on_upload_pfp(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose cat profile picture", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if path:
            self.mgr.set_custom_cat_pfp(path)
            self.rebuild()

    def _on_reset_pfp(self):
        self.mgr.set_custom_cat_pfp("")
        self.rebuild()

    def _on_skin_clicked(self, sid: str):
        self.mgr.set_skin(sid)
        for k, card in self._skin_cards.items():
            card.set_active(k == sid)
        self._refresh_sb_pic()
        self._refresh_user_pfp()

    def _on_accessory_clicked(self, slot: str, vid: str):
        self.mgr.set_accessory(slot, vid)
        self.refresh_accessories_ui()

    def refresh_accessories_ui(self):
        """Sync Wardrobe accessory card highlights with active ~/.lailla.json state."""
        import accessories
        g = self.mgr.cfg["global"]
        for slot, cards in getattr(self, "_acc_cards", {}).items():
            cur_vid = g.get(accessories.SLOT_CONFIG_KEYS[slot], "none")
            for k, card in cards.items():
                card.set_active(k == cur_vid)

    def _on_save_quotes(self):
        ed = getattr(self, "_quotes_edit", None)
        if ed is None:
            return
        lines = ed.toPlainText().splitlines()
        self.mgr.set_custom_quotes(lines)
        c = self._cat()
        if c is not None:
            c.say("saved your quotes!", 2.5)

    def _on_nightcap_start_changed(self, _idx: int):
        cb = getattr(self, "_nc_start_cb", None)
        if cb is None:
            return
        hr = cb.currentData()
        if hr is not None:
            self.mgr.set_nightcap_start_hour(int(hr))

    def _on_nightcap_style_changed(self, _idx: int):
        cb = getattr(self, "_nc_style_cb", None)
        if cb is None:
            return
        vid = cb.currentData()
        if vid is not None:
            self.mgr.set_nightcap_style(str(vid))

    def _on_typing_glasses_style_changed(self, _idx: int):
        cb = getattr(self, "_tg_style_cb", None)
        if cb is None:
            return
        vid = cb.currentData()
        if vid is not None:
            self.mgr.set_typing_glasses_style(str(vid))

    # ------------------------------------------------------------ Behavior ----
    def _build_behavior_page(self) -> QWidget:
        g = self.mgr.cfg["global"]
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(16)

        t = QLabel("Behavior")
        t.setObjectName("page_title")
        s = QLabel("Shape how Lailla moves, reacts, and keeps you company.")
        s.setObjectName("page_sub")
        lay.addWidget(t)
        lay.addWidget(s)

        mv_card, mv_lay = _make_card("Movement and Physics")
        for title, desc, key, cb in (
            ("Gravity", "Walk along the floor and jump up with momentum.", "gravity", self.mgr.toggle_gravity),
            ("Chase cursor", "Run after quick mouse movements across the screen.", "chase_enabled", self.mgr.toggle_chase),
            ("Laser wiggles only", "Trigger chasing only on deliberate side-to-side wiggles.", "laser_only", self.mgr.toggle_laser),
            ("Wiggle at bottom to hide", "Tuck Lailla behind the screen edge when you wiggle low.", "wiggle_hide", self.mgr.toggle_wiggle_hide),
        ):
            row, _sw = _make_toggle_row(title, desc, bool(g.get(key, True)), lambda _v, f=cb: f())
            mv_lay.addWidget(row)
        lay.addWidget(mv_card)

        pc_card, pc_lay = _make_card("Window Perching", "How often Lailla hops onto the top edge of active windows.")
        cur_freq = g.get("perch_freq", "instant")
        if not g.get("window_perch", True):
            cur_freq = "off"
        pills = SegmentedPills(
            [("Off", "off"), ("Rarely", "rarely"), ("Sometimes", "sometimes"),
             ("Often", "often"), ("Very often", "very"), ("Instant", "instant")],
            value=cur_freq,
        )
        pills.changed.connect(lambda k: self.mgr.set_perch_freq(k))
        pc_lay.addWidget(pills)
        lay.addWidget(pc_card)

        au_card, au_lay = _make_card("Audio and Music")
        r1, _ = _make_toggle_row(
            "Headphones on sound", "Wear headphones whenever system audio is playing.",
            bool(g.get("dance_music", True)), lambda _v: self.mgr.toggle_dance_music(),
        )
        r2, _ = _make_toggle_row(
            "Dance to music", "Bounce gently with floating notes while music plays.",
            bool(g.get("dance_on_sound", False)), lambda _v: self.mgr.toggle_dance_on_sound(),
        )
        au_lay.addWidget(r1)
        au_lay.addWidget(r2)

        vrow = QHBoxLayout()
        vrow.setContentsMargins(0, 6, 0, 2)
        vrow.setSpacing(12)
        vl = QLabel("Volume")
        vl.setStyleSheet(f"font-size:13px; font-weight:500; color:{TEXT};")
        vnum = QLabel(f"{round(g.get('sound_volume', 1.0) * 100)}%")
        vnum.setObjectName("muted")
        vnum.setFixedWidth(40)
        sl = QSlider(Qt.Horizontal)
        sl.setRange(0, 100)
        sl.setValue(round(g.get("sound_volume", 1.0) * 100))

        def _vol(v):
            vnum.setText("Muted" if v == 0 else f"{v}%")
            self.mgr.set_sound_volume(v / 100.0)

        sl.valueChanged.connect(_vol)
        vrow.addWidget(vl)
        vrow.addWidget(sl, 1)
        vrow.addWidget(vnum)
        au_lay.addLayout(vrow)
        lay.addWidget(au_card)

        cb_card, cb_lay = _make_card(
            "Behaviors",
            "Context-aware reactions saved to ~/.lailla.json. Never steals focus.",
        )
        mm_lbl = QLabel("Music Mode")
        mm_lbl.setStyleSheet(f"font-size:13px; font-weight:500; color:{TEXT};")
        cb_lay.addWidget(mm_lbl)
        mm_desc = QLabel("Equips Studio Obsidian-Sage headphones (or your selected pair), subtle head-bob rhythm, and floating pixel notes.")
        mm_desc.setObjectName("muted")
        mm_desc.setWordWrap(True)
        cb_lay.addWidget(mm_desc)
        mm_pills = SegmentedPills(
            [
                ("Auto (Any Audio)", "auto"),
                ("Headphones Only", "headphones"),
                ("Always On", "always"),
                ("Off", "off"),
            ],
            value=str(g.get("music_mode_setting", "auto")),
        )
        mm_pills.changed.connect(lambda v: self.mgr.set_music_mode_setting(v))
        cb_lay.addWidget(mm_pills)

        r_code, _ = _make_toggle_row(
            "Coding / Typing Mode",
            "Adds a subtle paw-tap rhythm while you type.",
            bool(g.get("coding_mode", True)),
            lambda _v: self.mgr.toggle_coding_mode(),
        )
        import accessories
        tg_lbl = QLabel("Typing Glasses")
        tg_lbl.setStyleSheet(f"font-size:13px; font-weight:500; color:{TEXT}; margin-top:4px;")
        cb_lay.addWidget(tg_lbl)
        tg_pills = SegmentedPills(
            [("Auto on Typing", "auto"), ("Always On", "always"), ("Off", "off")],
            value=str(g.get("typing_glasses_mode", "auto")),
        )
        tg_pills.changed.connect(lambda v: self.mgr.set_typing_glasses_mode(v))
        cb_lay.addWidget(tg_pills)

        tgs_row = QHBoxLayout()
        tgs_row.setContentsMargins(0, 2, 0, 2)
        tgs_row.setSpacing(12)
        tgs_lbl = QLabel("Typing glasses style")
        tgs_lbl.setStyleSheet(f"font-size:12px; font-weight:500; color:{TEXT};")
        self._tg_style_cb = QComboBox()
        for vid, vlabel in accessories.EYEWEAR:
            if vid != "none":
                self._tg_style_cb.addItem(vlabel, vid)
        self._tg_style_cb.setStyleSheet(
            f"background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; "
            f"border-radius:8px; padding:4px 10px; font-size:12px;"
        )
        cur_tgs = str(g.get("typing_glasses_style", "round_glasses"))
        self._tg_style_cb.setCurrentIndex(max(0, self._tg_style_cb.findData(cur_tgs)))
        self._tg_style_cb.currentIndexChanged.connect(self._on_typing_glasses_style_changed)
        tgs_row.addWidget(tgs_lbl)
        tgs_row.addWidget(self._tg_style_cb, 1)

        r_ln, _ = _make_toggle_row(
            "Late-Night Mode",
            "Increases yawn frequency and enables scheduled Sleep Cap hours.",
            bool(g.get("late_night_mode", True)),
            lambda _v: self.mgr.toggle_late_night(),
        )
        nc_row = QHBoxLayout()
        nc_row.setContentsMargins(0, 4, 0, 2)
        nc_row.setSpacing(12)
        nc_lbl = QLabel("Nightcap start time (ends 6:00 AM)")
        nc_lbl.setStyleSheet(f"font-size:12px; font-weight:500; color:{TEXT};")
        self._nc_start_cb = QComboBox()
        for hr in (21, 22, 23, 0, 1, 2):
            ampm = "AM" if hr < 12 else "PM"
            h12 = 12 if (hr % 12 == 0) else (hr % 12)
            self._nc_start_cb.addItem(f"{hr:02d}:00 ({h12}:00 {ampm})", hr)
        self._nc_start_cb.setStyleSheet(
            f"background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; "
            f"border-radius:8px; padding:4px 10px; font-size:12px;"
        )
        cur_nc_h = int(g.get("nightcap_start_hour", 23))
        self._nc_start_cb.setCurrentIndex(max(0, self._nc_start_cb.findData(cur_nc_h)))
        self._nc_start_cb.currentIndexChanged.connect(self._on_nightcap_start_changed)
        nc_row.addWidget(nc_lbl)
        nc_row.addWidget(self._nc_start_cb, 1)

        ncs_row = QHBoxLayout()
        ncs_row.setContentsMargins(0, 2, 0, 2)
        ncs_row.setSpacing(12)
        ncs_lbl = QLabel("Sleep cap style")
        ncs_lbl.setStyleSheet(f"font-size:12px; font-weight:500; color:{TEXT};")
        self._nc_style_cb = QComboBox()
        for vid, vlabel in accessories.SLEEP_CAPS:
            self._nc_style_cb.addItem(vlabel, vid)
        self._nc_style_cb.setStyleSheet(
            f"background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; "
            f"border-radius:8px; padding:4px 10px; font-size:12px;"
        )
        cur_ncs = str(g.get("nightcap_style", "nightcap"))
        self._nc_style_cb.setCurrentIndex(max(0, self._nc_style_cb.findData(cur_ncs)))
        self._nc_style_cb.currentIndexChanged.connect(self._on_nightcap_style_changed)
        ncs_row.addWidget(ncs_lbl)
        ncs_row.addWidget(self._nc_style_cb, 1)

        r_nc_sleep, _ = _make_toggle_row(
            "Wear nightcap when sleeping",
            "Only wear the selected Sleep Cap during night hours while actually sleeping.",
            bool(g.get("nightcap_sleep_only", True)),
            lambda _v: self.mgr.toggle_nightcap_sleep_only(),
        )
        r_bt, _ = _make_toggle_row(
            "Battery Awareness",
            "One-time sleepy reminder bubble below 20% when unplugged.",
            bool(g.get("low_battery_nudge", True)),
            lambda _v: self.mgr.toggle_low_battery(),
        )
        cb_lay.addWidget(r_code)
        cb_lay.addLayout(tgs_row)
        cb_lay.addWidget(r_ln)
        cb_lay.addLayout(nc_row)
        cb_lay.addLayout(ncs_row)
        cb_lay.addWidget(r_nc_sleep)
        cb_lay.addWidget(r_bt)
        lay.addWidget(cb_card)

        int_card, int_lay = _make_card(
            "Interactive Desktop",
            "Toggle petting hearts, edge peeking, and custom quotes.",
        )
        r_pet, _ = _make_toggle_row(
            "Petting & Hearts",
            "Show floating pixel hearts and happy squints when you pet Lailla.",
            bool(g.get("petting_enabled", True)),
            lambda _v: self.mgr.toggle_petting(),
        )
        r_peek, _ = _make_toggle_row(
            "Edge Peeking",
            "Occasionally tuck behind the screen edge while idle until hovered.",
            bool(g.get("edge_peek", True)),
            lambda _v: self.mgr.toggle_edge_peek(),
        )
        int_lay.addWidget(r_pet)
        int_lay.addWidget(r_peek)

        cq_lbl = QLabel("Custom Quotes (one per line)")
        cq_lbl.setStyleSheet(f"font-size:12px; font-weight:600; color:{TEXT}; margin-top:6px;")
        int_lay.addWidget(cq_lbl)
        self._quotes_edit = QPlainTextEdit()
        self._quotes_edit.setPlaceholderText("e.g.\nDrink some water!\nNice work today.\nTime for a quick stretch.")
        self._quotes_edit.setPlainText("\n".join(str(x) for x in g.get("custom_quotes", [])))
        self._quotes_edit.setFixedHeight(88)
        self._quotes_edit.setStyleSheet(
            f"background:{BG}; color:{TEXT}; border:1px solid {BORDER}; "
            f"border-radius:8px; padding:8px; font-size:12px;"
        )
        int_lay.addWidget(self._quotes_edit)
        cq_row = QHBoxLayout()
        cq_save = QPushButton("Save Quotes")
        cq_save.setObjectName("primary")
        cq_save.clicked.connect(self._on_save_quotes)
        cq_row.addWidget(cq_save)
        cq_row.addStretch(1)
        int_lay.addLayout(cq_row)
        lay.addWidget(int_card)

        fc_card, fc_lay = _make_card(
            "Focus / Pomodoro Buddy",
            "Study Glasses during focus; stretch & water reminder bubble on break.",
        )
        prow = QHBoxLayout()
        for lbl, f_m, b_m in (("25 / 5 min", 25, 5), ("50 / 10 min", 50, 10)):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _=False, fm=f_m, bm=b_m: self.mgr.start_pomodoro_preset(fm, bm))
            prow.addWidget(b)
        cus_b = QPushButton("Custom...")
        cus_b.clicked.connect(lambda: self.mgr.prompt_custom_pomodoro())
        prow.addWidget(cus_b)
        stop_b = QPushButton("Stop Timer")
        stop_b.clicked.connect(lambda: self.mgr.stop_pomodoro())
        prow.addWidget(stop_b)
        prow.addStretch(1)
        fc_lay.addLayout(prow)

        st_lbl = QLabel("Stretch reminder")
        st_lbl.setObjectName("muted")
        fc_lay.addWidget(st_lbl)
        st_pills = SegmentedPills(
            [("30 min", 30), ("50 min", 50), ("90 min", 90), ("Off", 0)],
            value=int(g.get("stretch_minutes", 50)),
        )
        st_pills.changed.connect(lambda m: self.mgr.set_stretch(m))
        fc_lay.addWidget(st_pills)
        lay.addWidget(fc_card)

        freq_card, freq_lay = _make_card("Animation Frequency", "Tune how sleepy, playful, or snack-motivated Lailla feels.")
        for label, key in (
            ("Sleepiness", "sleep_freq"),
            ("Playfulness", "play_freq"),
            ("Grooming and Idle Quirks", "groom_freq"),
            ("Snack Cravings", "snack_freq"),
        ):
            fl = QLabel(label)
            fl.setStyleSheet(f"font-size:12px; font-weight:500; color:{TEXT};")
            freq_lay.addWidget(fl)
            fp = SegmentedPills(
                [("Low", "low"), ("Normal", "normal"), ("High", "high")],
                value=g.get(key, "normal"),
            )
            fp.changed.connect(lambda v, k=key: self.mgr.set_freq(k, v))
            freq_lay.addWidget(fp)
        lay.addWidget(freq_card)

        lay.addStretch(1)
        return _wrap_scroll(page)

    # ---------------------------------------------------------- Playground ----
    def _build_playground_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(16)

        t = QLabel("Playground")
        t.setObjectName("page_title")
        s = QLabel("Test animations and review Lailla's desk interactions.")
        s.setObjectName("page_sub")
        lay.addWidget(t)
        lay.addWidget(s)

        pg_card, pg_lay = _make_card("Animation Playground", "Trigger any animation once; Lailla returns cleanly to idle.")
        toy_row = QHBoxLayout()
        wb_btn = QPushButton("Give Wool Ball")
        wb_btn.setObjectName("primary")
        wb_btn.clicked.connect(lambda: self.mgr.give_wool_ball())
        tr_btn = QPushButton("Give Treat")
        tr_btn.setObjectName("primary")
        tr_btn.clicked.connect(lambda: self.mgr.give_treat())
        lz_btn = QPushButton("Laser Pointer (15s)")
        lz_btn.setObjectName("primary")
        lz_btn.clicked.connect(lambda: self.mgr.start_laser_pointer(15.0))
        tp_btn = QPushButton("Test Perch Now")
        tp_btn.clicked.connect(lambda: self.mgr.test_perch_now())
        toy_row.addWidget(wb_btn)
        toy_row.addWidget(tr_btn)
        toy_row.addWidget(lz_btn)
        toy_row.addWidget(tp_btn)
        toy_row.addStretch(1)
        pg_lay.addLayout(toy_row)
        pg_grid = QGridLayout()
        pg_grid.setSpacing(8)
        tests = [
            ("Blink", "blink"), ("Typing", "knead"), ("Overheat", "overheat"),
            ("Paper Scroll", "paper"), ("Groom", "groom"), ("Sleep", "sleep"),
            ("Run", "run"), ("Stretch", "stretch"), ("Dangle", "dangle"),
            ("Peek", "peek"), ("Dance", "dance"),
        ]
        for i, (lbl, kind) in enumerate(tests):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _=False, k=kind: self.mgr.start_anim_test(k))
            pg_grid.addWidget(b, i // 4, i % 4)
        pg_lay.addLayout(pg_grid)
        lay.addWidget(pg_card)

        kb_card, kb_lay = _make_card("Shortcuts and Interactions")
        for key, desc in (
            ("Click or rub head", "Pet Lailla for happy eyes, ear twitches, and floating hearts"),
            ("Click and drag", "Pick up and stretch Lailla with spring-back mochi physics"),
            ("Right-click cat or tray", "Quick menu for Skins, Deep Sleep, Hide, and Settings"),
            ("Ctrl + Shift + Alt + R", "Restart Lailla cleanly"),
        ):
            kr = QHBoxLayout()
            kl = QLabel(key)
            kl.setStyleSheet(f"font-size:12px; font-weight:600; color:{ACCENT};")
            kl.setFixedWidth(180)
            dl = QLabel(desc)
            dl.setObjectName("muted")
            kr.addWidget(kl)
            kr.addWidget(dl, 1)
            kb_lay.addLayout(kr)
        lay.addWidget(kb_card)

        lay.addStretch(1)
        return _wrap_scroll(page)

    # -------------------------------------------------------------- System ----
    def _build_system_page(self) -> QWidget:
        import lailla_system
        g = self.mgr.cfg["global"]
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(16)

        t = QLabel("System")
        t.setObjectName("page_title")
        s = QLabel("Lightweight background helpers designed for near-zero overhead.")
        s.setObjectName("page_sub")
        lay.addWidget(t)
        lay.addWidget(s)

        gm_card, gm_lay = _make_card("Game Mode", "Pause or exit Lailla automatically when a fullscreen game runs.")
        gm_status = ("Suspended (" + self.mgr._game_proc + ")") if getattr(self.mgr, "_game_suspended", False) else ("Monitoring" if g.get("game_mode", False) else "Off")
        r_gm, _ = _make_toggle_row(
            "Enable Game Mode",
            "Detects fullscreen games and popular game executables.",
            bool(g.get("game_mode", False)),
            lambda _v: self.mgr.toggle_game_mode(),
            badge=gm_status,
        )
        gm_lay.addWidget(r_gm)

        gm_act_lbl = QLabel("When a game is detected")
        gm_act_lbl.setObjectName("muted")
        gm_lay.addWidget(gm_act_lbl)
        gm_pills = SegmentedPills(
            [("Auto-Suspend (0% CPU)", "suspend"), ("Auto-Quit", "quit")],
            value=g.get("game_mode_action", "suspend"),
        )
        gm_pills.changed.connect(lambda v: self.mgr.set_game_mode_action(v))
        gm_lay.addWidget(gm_pills)

        r_ign, _ = _make_toggle_row(
            "Ignore fullscreen browsers and videos",
            "Keep Lailla visible during Chrome, Edge, Firefox, VLC, or Spotify.",
            bool(g.get("game_ignore_browsers", True)),
            lambda _v: self.mgr.toggle_game_ignore_browsers(),
        )
        gm_lay.addWidget(r_ign)
        lay.addWidget(gm_card)

        cpu_card, cpu_lay = _make_card("CPU Monitor", "Samples system load every 3 seconds with a 5-minute alert cooldown.")
        cur_cpu = f"{getattr(self.mgr, '_cpu_pct', 0.0):.0f}%"
        r_cpu, _ = _make_toggle_row(
            "Subtle High CPU warning",
            "Show a quiet warm expression and thought bubble after 12s of high load.",
            bool(g.get("cpu_monitor", False)),
            lambda _v: self.mgr.toggle_cpu_monitor(),
            badge=f"Now {cur_cpu}",
        )
        cpu_lay.addWidget(r_cpu)

        crow = QHBoxLayout()
        crow.setContentsMargins(0, 4, 0, 2)
        crow.setSpacing(12)
        cl = QLabel("Alert threshold")
        cl.setStyleSheet(f"font-size:13px; font-weight:500; color:{TEXT};")
        cval = QLabel(f"{int(g.get('cpu_threshold', 85))}%")
        cval.setObjectName("muted")
        cval.setFixedWidth(40)
        csl = QSlider(Qt.Horizontal)
        csl.setRange(60, 98)
        csl.setValue(int(g.get("cpu_threshold", 85)))

        def _cthresh(v):
            cval.setText(f"{v}%")
            self.mgr.set_cpu_threshold(v)

        csl.valueChanged.connect(_cthresh)
        crow.addWidget(cl)
        crow.addWidget(csl, 1)
        crow.addWidget(cval)
        cpu_lay.addLayout(crow)
        lay.addWidget(cpu_card)

        ex_card, ex_lay = _make_card("Cozy Extras and Startup")
        r_bat, _ = _make_toggle_row(
            "Low Battery nudge",
            "Gently yawn and remind you once per discharge cycle below 20%.",
            bool(g.get("low_battery_nudge", True)),
            lambda _v: self.mgr.toggle_low_battery(),
        )
        r_night, _ = _make_toggle_row(
            "Late-Night Mode",
            "Get sleepier after 1:00 AM and drop an occasional wind-down line.",
            bool(g.get("late_night_mode", True)),
            lambda _v: self.mgr.toggle_late_night(),
        )
        r_start, _ = _make_toggle_row(
            "Start with Windows",
            "Launch Lailla quietly in the background when you sign in.",
            lailla_system.is_startup_enabled(),
            lambda v: self.mgr.set_start_with_windows(v),
        )
        ex_lay.addWidget(r_bat)
        ex_lay.addWidget(r_night)
        ex_lay.addWidget(r_start)
        lay.addWidget(ex_card)

        live_card, live_lay = _make_card("Quick Controls")
        r_fs, _ = _make_toggle_row(
            "Auto-hide during fullscreen video",
            "Tuck Lailla out of the way when watching videos or presentations.",
            bool(g.get("auto_peek", False)),
            lambda _v: self.mgr.toggle_auto_peek(),
        )
        r_slp, _ = _make_toggle_row(
            "Deep sleep",
            "Keep Lailla curled up and resting until you switch this off.",
            bool(g.get("force_sleep", False)),
            lambda _v: self.mgr.toggle_force_sleep(),
        )
        r_shorts, self._shorts_switch = _make_toggle_row(
            "Anti-Shorts Guard",
            "Optional YouTube Shorts detector (never triggers during sleep or Game Mode).",
            bool(g.get("no_shorts", False)) and g.get("no_shorts_mode", "off") != "off",
            lambda _v: self._on_toggle_no_shorts(),
        )
        live_lay.addWidget(r_fs)
        live_lay.addWidget(r_slp)
        live_lay.addWidget(r_shorts)

        sm_row = QHBoxLayout()
        sm_row.setContentsMargins(0, 4, 0, 2)
        sm_row.setSpacing(12)
        sm_lbl = QLabel("Mode")
        sm_lbl.setStyleSheet(f"font-size:13px; font-weight:500; color:{TEXT};")
        self._shorts_mode_cb = QComboBox()
        self._shorts_mode_cb.addItem("Off", "off")
        self._shorts_mode_cb.addItem("Gentle Glare (speech bubble only)", "glare")
        self._shorts_mode_cb.addItem("Strict (blocks Shorts)", "strict")
        self._shorts_mode_cb.setStyleSheet(
            f"background:{CARD}; color:{TEXT}; border:1px solid {BORDER}; "
            f"border-radius:8px; padding:5px 10px; font-size:12px;"
        )
        cur_sm = str(g.get("no_shorts_mode", "off"))
        if not g.get("no_shorts", False):
            cur_sm = "off"
        sm_idx = max(0, self._shorts_mode_cb.findData(cur_sm))
        self._shorts_mode_cb.setCurrentIndex(sm_idx)
        self._shorts_mode_cb.currentIndexChanged.connect(self._on_shorts_mode_changed)
        sm_row.addWidget(sm_lbl)
        sm_row.addWidget(self._shorts_mode_cb, 1)
        live_lay.addLayout(sm_row)
        lay.addWidget(live_card)

        lay.addStretch(1)
        return _wrap_scroll(page)

    def _on_toggle_no_shorts(self):
        self.mgr.toggle_no_shorts()
        g = self.mgr.cfg["global"]
        cb = getattr(self, "_shorts_mode_cb", None)
        if cb is not None:
            mode = str(g.get("no_shorts_mode", "off")) if g.get("no_shorts", False) else "off"
            idx = max(0, cb.findData(mode))
            cb.blockSignals(True)
            cb.setCurrentIndex(idx)
            cb.blockSignals(False)

    def _on_shorts_mode_changed(self, _idx: int):
        cb = getattr(self, "_shorts_mode_cb", None)
        if cb is None:
            return
        mode = str(cb.currentData() or "off")
        self.mgr.set_no_shorts_mode(mode)
        sw = getattr(self, "_shorts_switch", None)
        if sw is not None:
            sw.blockSignals(True)
            sw.setChecked(mode != "off")
            sw.blockSignals(False)

    # --------------------------------------------------------------- About ----
    def _build_about_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(16)

        hero_card, hero_lay = _make_card()
        hrow = QHBoxLayout()
        hrow.setSpacing(22)

        pfp_lbl = QLabel()
        pfp_lbl.setFixedSize(108, 108)
        pfp_lbl.setAlignment(Qt.AlignCenter)
        pfp_lbl.setStyleSheet(
            f"background:{BG}; border:1px solid {BORDER}; border-radius:20px;")
        pfp_pm = _load_rounded_pfp(self._pfp_path, size=104, radius=18)
        if pfp_pm is not None:
            pfp_lbl.setPixmap(pfp_pm)
        hrow.addWidget(pfp_lbl)

        info = QVBoxLayout()
        info.setSpacing(4)
        nm = QLabel("Lailla")
        nm.setStyleSheet(f"font-size:28px; font-weight:700; color:{TEXT};")
        vr = QLabel("Version 1.0.0")
        vr.setStyleSheet(f"font-size:13px; color:{ACCENT}; font-weight:600;")
        ds = QLabel("A calm, pixel-art desktop companion built with PySide6 and layered cat rigs.")
        ds.setObjectName("muted")
        ds.setWordWrap(True)
        info.addStretch(1)
        info.addWidget(nm)
        info.addWidget(vr)
        info.addWidget(ds)
        info.addStretch(1)
        hrow.addLayout(info, 1)
        hero_lay.addLayout(hrow)
        lay.addWidget(hero_card)

        cred_card, cred_lay = _make_card("About Lailla")
        body = QLabel(
            "I am Suryansh Pandey. Lailla was my pet cat, and I made this to have her with me "
            "all the time. I built this as a side project for fun, and added many playful "
            "features you can explore—including naming and building your own cat too. "
            "I hope you enjoy it and have a great experience."
        )
        body.setObjectName("muted")
        body.setStyleSheet(f"font-size:13px; color:{TEXT}; line-height:1.5;")
        body.setWordWrap(True)
        cred_lay.addWidget(body)
        lay.addWidget(cred_card)

        # Connect row with clickable pill buttons
        conn_card, conn_lay = _make_card("Connect")
        crow = QHBoxLayout()
        crow.setSpacing(8)
        for label, url in (
            ("GitHub", "https://github.com/silverfang7x"),
            ("Instagram (@suryanshpandey_76)", "https://instagram.com/suryanshpandey_76"),
            ("Email", "mailto:your-email@gmail.com"),
        ):
            b = QPushButton(label)
            b.setObjectName("pill")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, u=url: QDesktopServices.openUrl(QUrl(u)))
            crow.addWidget(b)
        crow.addStretch(1)
        conn_lay.addLayout(crow)
        lay.addWidget(conn_card)

        # Leave a Review card
        rev_card, rev_lay = _make_card(
            "Leave a Review",
            "Enjoying Lailla or have an idea? Share your thoughts on GitHub.",
        )
        rrow = QHBoxLayout()
        rrow.setSpacing(10)
        wr_btn = QPushButton("Write a Review")
        wr_btn.setObjectName("primary")
        wr_btn.setCursor(Qt.PointingHandCursor)
        wr_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(
                QUrl("https://github.com/silverfang7x/lailla/issues/new?title=Review:+&labels=review")
            )
        )
        st_btn = QPushButton("Star on GitHub")
        st_btn.setCursor(Qt.PointingHandCursor)
        st_btn.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl("https://github.com/silverfang7x/lailla"))
        )
        rrow.addWidget(wr_btn)
        rrow.addWidget(st_btn)
        rrow.addStretch(1)
        rev_lay.addLayout(rrow)
        lay.addWidget(rev_card)

        lay.addStretch(1)
        return _wrap_scroll(page)
