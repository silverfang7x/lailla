"""Crisp pixel-art interactive toys for Lailla: Red Wool Ball & Fish Treat."""

from __future__ import annotations

import random
import time

from PySide6.QtCore import QPointF, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QWidget

# 12x12 pixel-art red yarn/wool ball
YARN_GRID = [
    "....KKKK....",
    "..KKrrrrKK..",
    ".KrRRrRrRrK.",
    ".KrrRrrrrrK.",
    "KrRrRrRRRrrK",
    "KrrrrRRrrrrK",
    "KrRRrrrRRrrK",
    "KrrRrrrRrddK",
    ".KrrRRrrddK.",
    ".KrrrrddKK..",
    "..KKdddKK...",
    "....KKKK....",
]

YARN_COLORS = {
    "K": "#241212",
    "r": "#D44242",
    "R": "#F07A7A",
    "d": "#962424",
}

# 12x7 pixel-art salmon fish treat
FISH_GRID = [
    "....KKKKK...",
    ".KKKsssSSK..",
    "KssKsssssSK.",
    "KssKsKsssSOK",
    "KssKsssssSK.",
    ".KKKsssSSK..",
    "....KKKKK...",
]

FISH_COLORS = {
    "K": "#2B1E18",
    "s": "#E09A6E",
    "S": "#F2C096",
    "O": "#241914",
}


class WoolBallWindow(QWidget):
    """Floating pixel-art red yarn ball with gravity, bounce, friction, and yarn tail."""

    def __init__(self, x: float, y: float, duration: float = 20.0):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
            | Qt.Tool | Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)

        self.px = 3
        self.w_sz = 12 * self.px + 18
        self.h_sz = 12 * self.px + 12
        self.setFixedSize(self.w_sz, self.h_sz)

        self.fx = float(x)
        self.fy = float(y)
        self.vx = random.choice([-240.0, 240.0])
        self.vy = -280.0
        self.trail: list[tuple[float, float]] = []
        self.expires_at = time.time() + duration
        self.last_bat = 0.0
        self.alive = True

        self.move(int(self.fx), int(self.fy))
        self.show()

        self._prev_t = time.time()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._timer.start(16)

    def center_x(self) -> float:
        return self.fx + self.w_sz / 2.0

    def center_y(self) -> float:
        return self.fy + self.h_sz / 2.0

    def bat(self, dir_x: float):
        """Kick the ball across the screen with a lively bounce."""
        now = time.time()
        if now - self.last_bat < 0.6:
            return
        self.last_bat = now
        self.vx = dir_x * random.uniform(260.0, 420.0)
        self.vy = -random.uniform(220.0, 340.0)

    def _step(self):
        now = time.time()
        if now >= self.expires_at:
            self.close_ball()
            return
        dt = min(0.05, max(0.004, now - self._prev_t))
        self._prev_t = now

        scr = (QGuiApplication.primaryScreen()).availableGeometry()
        floor_y = scr.bottom() - self.h_sz + 4
        left_x = scr.left() + 4
        right_x = scr.right() - self.w_sz - 4

        # Gravity & velocity integration
        self.vy += 920.0 * dt
        self.fx += self.vx * dt
        self.fy += self.vy * dt

        if self.fy >= floor_y:
            self.fy = floor_y
            if abs(self.vy) > 65.0:
                self.vy = -self.vy * 0.56
            else:
                self.vy = 0.0
            # Rolling friction along floor
            self.vx *= 0.965
            if abs(self.vx) < 8.0:
                self.vx = 0.0

        if self.fx < left_x:
            self.fx = left_x
            self.vx = abs(self.vx) * 0.72
        elif self.fx > right_x:
            self.fx = right_x
            self.vx = -abs(self.vx) * 0.72

        self.trail.append((self.fx + 18, self.fy + self.h_sz - 8))
        if len(self.trail) > 5:
            self.trail.pop(0)

        self.move(int(self.fx), int(self.fy))
        self.update()

    def close_ball(self):
        if not self.alive:
            return
        self.alive = False
        self._timer.stop()
        self.hide()
        self.deleteLater()

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, False)
        now = time.time()
        left = self.expires_at - now
        if left < 1.2:
            p.setOpacity(max(0.0, left / 1.2))

        # Trailing yarn pixels
        yaw = QColor("#C93A3A")
        ox, oy = 9, 6
        px = self.px
        trail_dx = -3 if self.vx >= 0 else 12 * px + 2
        p.fillRect(ox + trail_dx, oy + 9 * px, px, px, yaw)
        p.fillRect(ox + trail_dx + (-px if self.vx >= 0 else px), oy + 10 * px, px, px, yaw)

        # Crisp pixel-art red wool ball
        for gy, row in enumerate(YARN_GRID):
            for gx, ch in enumerate(row):
                col = YARN_COLORS.get(ch)
                if col:
                    p.fillRect(ox + gx * px, oy + gy * px, px, px, QColor(col))
        p.end()


class TreatWindow(QWidget):
    """Floating pixel-art fish treat with gravity drop and nibble crumbs."""

    def __init__(self, x: float, y: float):
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
            | Qt.Tool | Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)

        self.px = 3
        self.w_sz = 12 * self.px + 12
        self.h_sz = 7 * self.px + 16
        self.setFixedSize(self.w_sz, self.h_sz)

        self.fx = float(x)
        self.fy = float(y)
        self.vy = -120.0
        self.on_floor = False
        self.eating = False
        self.eat_progress = 0.0
        self.alive = True
        self.crumbs: list[list[float]] = []

        self.move(int(self.fx), int(self.fy))
        self.show()

        self._prev_t = time.time()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._timer.start(16)

    def center_x(self) -> float:
        return self.fx + self.w_sz / 2.0

    def start_eating(self):
        self.eating = True

    def _step(self):
        now = time.time()
        dt = min(0.05, max(0.004, now - self._prev_t))
        self._prev_t = now

        scr = QGuiApplication.primaryScreen().availableGeometry()
        floor_y = scr.bottom() - self.h_sz + 2
        if not self.on_floor:
            self.vy += 880.0 * dt
            self.fy += self.vy * dt
            if self.fy >= floor_y:
                self.fy = floor_y
                self.vy = 0.0
                self.on_floor = True
            self.move(int(self.fx), int(self.fy))

        if self.eating:
            self.eat_progress += dt / 2.4
            if random.random() < 0.35:
                self.crumbs.append([
                    self.w_sz / 2.0 + random.uniform(-8, 8),
                    self.h_sz - 12.0,
                    random.uniform(-35, 35),
                    random.uniform(-85, -35),
                    0.5,
                ])
            if self.eat_progress >= 1.0:
                self.close_treat()
                return

        alive_crumbs = []
        for c in self.crumbs:
            c[0] += c[2] * dt
            c[1] += c[3] * dt
            c[3] += 320.0 * dt
            c[4] -= dt
            if c[4] > 0:
                alive_crumbs.append(c)
        self.crumbs = alive_crumbs
        self.update()

    def close_treat(self):
        if not self.alive:
            return
        self.alive = False
        self._timer.stop()
        self.hide()
        self.deleteLater()

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, False)
        ox, oy = 6, 10
        px = self.px
        skip_cols = int(self.eat_progress * 12)
        for gy, row in enumerate(FISH_GRID):
            for gx, ch in enumerate(row):
                if gx < skip_cols:
                    continue
                col = FISH_COLORS.get(ch)
                if col:
                    p.fillRect(ox + gx * px, oy + gy * px, px, px, QColor(col))
        # Tiny golden crumbs while munching
        crumb_col = QColor("#E09A6E")
        for c in self.crumbs:
            p.fillRect(int(c[0]), int(c[1]), 3, 3, crumb_col)
        p.end()
