<div align="center">
  <img src="assets/lailla_pfp.jpg" alt="Lailla" width="128" height="128" style="border-radius: 24px;" />

  # Lailla

  **A calm, pixel-art desktop companion built with PySide6 and layered cat rigs.**

  <p>
    <img alt="Platform" src="https://img.shields.io/badge/platform-Windows-7EB08D?style=flat-square&logo=windows&logoColor=111312" />
    <img alt="Python" src="https://img.shields.io/badge/python-3.11+-191C1A?style=flat-square&logo=python&logoColor=7EB08D" />
    <img alt="PySide6" src="https://img.shields.io/badge/UI-PySide6-191C1A?style=flat-square&logo=qt&logoColor=7EB08D" />
    <img alt="License" src="https://img.shields.io/badge/license-MIT-191C1A?style=flat-square" />
    <img alt="Latest Release" src="https://img.shields.io/github/v/release/silverfang7x/lailla?style=flat-square&color=7EB08D&label=release" />
  </p>

  <p>
    <a href="https://github.com/silverfang7x/lailla/releases/latest">
      <img alt="Download Lailla.exe (Windows)" src="https://img.shields.io/badge/Download-Lailla.exe%20(Windows)-7EB08D?style=for-the-badge&logo=windows&logoColor=111312" />
    </a>
  </p>
</div>

---

## The Story

> I am **Suryansh Pandey**. Lailla was my pet cat, and I made this to have her with me all the time. I built this as a side project for fun, and added many playful features you can explore—including naming and building your own cat too. I hope you enjoy it and have a great experience.

---

## Screenshots & Demo

<div align="center">
  <img src="docs/screenshots/demo.gif" alt="Lailla live demo" width="760" />
</div>

<br />

| Wardrobe | Behavior |
| :---: | :---: |
| <img src="docs/screenshots/wardrobe.png" alt="Wardrobe tab" width="380" /> | <img src="docs/screenshots/behavior.png" alt="Behavior tab" width="380" /> |

| System | About |
| :---: | :---: |
| <img src="docs/screenshots/system.png" alt="System tab" width="380" /> | <img src="docs/screenshots/about.png" alt="About tab" width="380" /> |

---

## Quick Start

### For Windows Users (Recommended)

1. Download **`Lailla.exe`** from the [latest release](https://github.com/silverfang7x/lailla/releases/latest).
2. Double-click **`Lailla.exe`** to launch—no Python install and no console window.
   > **SmartScreen note:** Because Lailla is an unsigned indie app, Windows Defender SmartScreen may show a warning on first launch. Click **More info → Run anyway** to start it.
3. **Right-click the cat** (or its system-tray icon) and choose **Open Settings** to pick a skin, rename your cat, or adjust behavior.

<details>
<summary><strong>Run from Source / Build <code>.exe</code> Yourself</strong></summary>

```bash
git clone https://github.com/silverfang7x/lailla.git
cd lailla
pip install -r requirements.txt
pip install pyinstaller pillow
```

Run directly from Python:

```bash
python sondercat.py
```

Build your own standalone `dist/Lailla.exe`:

```bash
python build_exe.py
```

</details>

---

## Features at a Glance

| Feature | What It Does |
| :--- | :--- |
| **60 FPS Layered Cat Rigs** | Independently animates ears, head, body, tail, and all four paws with smooth sine easing, breathing, tail wags, blinking, and cursor-tracking eyes. |
| **Unified Side-Facing Walk** | Crisp 4-frame chibi trotting animation that automatically samples each cat's exact colors (both custom JSON and built-in skins). |
| **Red Wool Ball Toy** | Pixel-art yarn ball with gravity, bouncing, rolling friction, and a trailing yarn tail. Drop it manually or let Lailla ask to play—she chases and bats it for 15–20 seconds. |
| **Treats & Eat-to-Nap Cycle** | Drop a pixel fish treat near Lailla. She trots over, munches with crumb particles and happy `^ ^` eyes, purrs, and naturally yawns into a nap afterward. |
| **Mochi Drag Physics** | Click and drag Lailla with velocity-based vertical stretch, horizontal skew, and a damped spring-back wobble on release. |
| **Game Mode** | Automatically detects fullscreen games via native Windows APIs (ignoring browsers/videos by default). Choose **Auto-Suspend (0% CPU)** or **Auto-Quit**. |
| **Subtle High CPU Warning** | Samples CPU every 3 seconds (~0.004% overhead). After 12s above your threshold, Lailla shows a quiet warm expression and dry thought bubble with a 5-minute cooldown. |
| **Late-Night & Battery Care** | Gets sleepier with quiet wind-down lines after 1:00 AM, and gently nudges you once per discharge cycle when laptop battery drops below 20%. |
| **Custom Cat Naming & PFP** | Rename your desktop cat and upload a custom profile picture right in **Wardrobe**—while **About** stays permanently dedicated to Lailla. |

---

## Drop Your Own `.json` Cat Skins

Lailla supports 9-layer Comnyang-compatible `.json` cat rigs out of the box:

1. Open the **`comnyang_skins/`** folder right next to **`Lailla.exe`** (created automatically on first launch).
2. Drop any compatible `.json` skin file inside.
3. Open **Settings → Wardrobe** and click the new card to switch live—no restart required.

<details>
<summary><strong>Expected JSON Structure (9-Layer Rig Format)</strong></summary>

Each file defines `name` (or `cat_name`) and `preset.pattern` (or `pattern_json`) containing:

- **9 pixel layer arrays** (each entry is `{ "x": int, "y": int, "color": "#HEX" }`):
  - `head`, `body`, `earL`, `earR`, `tail`, `legFl`, `legFr`, `legRl`, `legRr`
- **Base & eye colors:**
  - `baseColor` — fills any unpainted base silhouette pixels
  - `eyeBgColor` — eye socket / iris ring color
  - `eyeColorLeft`, `eyeColorRight` — pupil colors (supports `oddEye: true`)
  - `eyePupilScale` — relative pupil size percentage (e.g., `100`)

```json
{
  "name": "My Cat",
  "preset": {
    "pattern": {
      "baseColor": "#fffbf5",
      "eyeBgColor": "#72834e",
      "eyeColorLeft": "#1a1a1a",
      "eyeColorRight": "#1a1a1a",
      "oddEye": false,
      "eyePupilScale": 100,
      "head": [{ "x": 10, "y": 5, "color": "#3b302a" }],
      "body": [],
      "earL": [],
      "earR": [],
      "tail": [],
      "legFl": [],
      "legFr": [],
      "legRl": [],
      "legRr": []
    }
  }
}
```

</details>

---

## Shortcuts & Interactions

<details>
<summary><strong>View Keyboard Shortcuts & Mouse Interactions</strong></summary>

| Action | Result |
| :--- | :--- |
| **Click or rub head** | Pet Lailla for happy `^ ^` eyes, ear twitches, and a gentle purr bounce |
| **Click and drag** | Pick up and stretch Lailla with velocity-based mochi physics |
| **Right-click cat or tray** | Quick menu: Open Settings, Give Wool Ball, Give Treat, Skins, Hide, Deep Sleep, Restart, Quit |
| **`Ctrl + Shift + Alt + R`** | Restart Lailla cleanly |

</details>

---

## Leave a Review

Enjoying Lailla or have an idea for a new feature or toy?

- **[Write a Review on GitHub](https://github.com/silverfang7x/lailla/issues/new?title=Review:+&labels=review)**
- **[Star the Repository](https://github.com/silverfang7x/lailla)** to help others discover Lailla

---

## Credits & Connect

Lailla builds on the open-source **SondeR Cat** base—its original [LICENSE](LICENSE) is preserved in this repository.

<p>
  <a href="https://github.com/silverfang7x">GitHub</a> &nbsp;·&nbsp;
  <a href="https://instagram.com/suryanshpandey_76">Instagram (@suryanshpandey_76)</a> &nbsp;·&nbsp;
  <a href="mailto:your-email@gmail.com">Email</a>
</p>
