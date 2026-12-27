"""Lailla's dialogue module.

Warm, dryly witty, observant, and cozy — short 4-8 word lines with zero
emoji spam and built-in per-category cooldowns so Lailla speaks just enough
to feel alive without ever getting annoying.
"""

from __future__ import annotations

import datetime
import random
import time

LINES: dict[str, list[str]] = {
    "startup": [
        "oh, hi.",
        "ready when you are.",
        "back on desk duty.",
        "cozy spot secured.",
        "missed this monitor.",
    ],
    "morning": [
        "coffee first, then tabs.",
        "easy morning.",
        "sunlight on the pixels.",
        "slow start. i approve.",
        "fresh day, same desk.",
    ],
    "afternoon": [
        "steady pace.",
        "hydrate a little.",
        "halfway through.",
        "shoulders down. jaw relaxed.",
        "good focus energy.",
    ],
    "evening": [
        "lights getting softer.",
        "wrapping up soon?",
        "nice quiet evening.",
        "almost loaf o'clock.",
    ],
    "late_night": [
        "still up? same.",
        "one more tab, sure.",
        "past one. brave choice.",
        "night owls stick together.",
        "save your work, maybe.",
        "the desk is quiet now.",
    ],
    "overheat": [
        "easy on the keys.",
        "shipping to prod?",
        "aggressive typing detected.",
        "you're scaring the spacebar.",
        "that keyboard owes you money.",
        "deep breath. then enter.",
    ],
    "pet": [
        "acceptable.",
        "don't stop.",
        "purr-haps.",
        "right behind the ears.",
        "adequate human.",
        "approved.",
        "that hits the spot.",
    ],
    "drag": [
        "unhand me.",
        "stretchy.",
        "airborne.",
        "no warning?",
        "mildly offended.",
        "put me down gently.",
    ],
    "cpu_high": [
        "fans are taking off.",
        "cpu is running warm.",
        "something's working hard.",
        "desk feels toasty.",
        "brace for liftoff.",
    ],
    "low_battery": [
        "feed the laptop. {pct}%.",
        "charger time. {pct}%.",
        "running on fumes. {pct}%.",
        "find an outlet. {pct}%.",
    ],
    "wake": [
        "five more minutes.",
        "i was awake, promise.",
        "just resting my eyes.",
        "already morning?",
        "who moved the sun.",
    ],
    "ask_ball": [
        "ball?",
        "bored...",
        "wool ball, maybe?",
        "i could chase something.",
    ],
    "ask_snack": [
        "snack time.",
        "fish?",
        "a treat would help.",
        "thinking about snacks.",
    ],
    "happy_reward": [
        "good human.",
        "finally.",
        "best day ever.",
        "right on time.",
    ],
    "eat_done": [
        "delicious.",
        "nap time now.",
        "satisfied.",
        "more later.",
    ],
}

# Sensible minimum seconds between spontaneous lines in the same category
DEFAULT_COOLDOWNS: dict[str, float] = {
    "startup": 0.0,
    "morning": 900.0,
    "afternoon": 900.0,
    "evening": 900.0,
    "late_night": 900.0,
    "overheat": 18.0,
    "pet": 9.0,
    "drag": 10.0,
    "cpu_high": 300.0,
    "low_battery": 120.0,
    "wake": 8.0,
    "ask_ball": 180.0,
    "ask_snack": 240.0,
    "happy_reward": 5.0,
    "eat_done": 5.0,
}

_last_used: dict[str, float] = {}
_last_line: dict[str, str] = {}


def time_of_day_category() -> str:
    h = datetime.datetime.now().hour
    if 1 <= h < 5:
        return "late_night"
    if 5 <= h < 12:
        return "morning"
    if 12 <= h < 18:
        return "afternoon"
    return "evening"


def pick(category: str, cooldown: float | None = None,
         force: bool = False, **fmt) -> str | None:
    """Return a short line for `category`, or None if still on cooldown."""
    pool = LINES.get(category)
    if not pool:
        return None
    now = time.time()
    cd = DEFAULT_COOLDOWNS.get(category, 20.0) if cooldown is None else cooldown
    if not force and (now - _last_used.get(category, 0.0) < cd):
        return None
    prev = _last_line.get(category)
    choices = [s for s in pool if s != prev] or pool
    line = random.choice(choices)
    _last_used[category] = now
    _last_line[category] = line
    if fmt:
        try:
            return line.format(**fmt)
        except Exception:
            return line
    return line


def reset_cooldowns():
    _last_used.clear()
    _last_line.clear()
