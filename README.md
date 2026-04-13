# ELASTIC GLOW — TouchDesigner Hand-Tracking Particle System
you can see it here: https://prachiraddii.github.io/elastic-glow/

A real-time generative particle system built in TouchDesigner that uses MediaPipe hand tracking to drive elastic spring-physics particles, proximity-based edge connections, and a multi-pass glow composite. Two hands generate independent point clouds; particles spring toward joint positions, connect dynamically by proximity, and emit noise-driven RGB color. The final render stacks blur, additive compositing, and hue-shifted color correction over a live video feed.

---

## Demo

> Move your hands in front of a camera. Each of the 21 MediaPipe landmarks becomes a particle. Particles near each other connect with glowing edges. Springs keep the web elastic.

A browser-based simulation (no camera required) is included in `elastic-glow.html` — open it locally or drop it on any static host.

---

## Requirements

- TouchDesigner 2023.11 or later (free non-commercial license works)
- Python 3.9+ (bundled with TouchDesigner)
- MediaPipe via `pip install mediapipe` inside TD's Python environment
- Webcam or video input source

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/elastic-glow.git
cd elastic-glow
```

Open `elastic_glow.toe` in TouchDesigner. On first launch TD will attempt to import `mediapipe` — if it errors, run:

```bash
# Inside TouchDesigner's Python environment
# Help > Open Palette > textport
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "mediapipe"])
```

Restart the `.toe` file after installing.

---

## Network Architecture

```
MediaPipe → Generate GUI (Base COMP + In CHOP)
               │
    ┌──────────┴──────────┐
    │ Hand 1              │ Hand 2 (duplicate)
    │                     │
    Select h1:*:x/y/z     Select h2:*:x/y/z
    Shuffle → tx ty tz    Shuffle → tx ty tz
    Merge CHOP            Merge CHOP
    Math 1  Post-Add -0.5
    Math 2  Scope ty  × -0.5625
    Math 3  Scope ty  ×  1.0
    Merge + Noise CHOP (r=0.9 g=0.3 b=0.6)
    └── output: tx ty tz r g b
               │
    CHOP To SOP ×2 (Scope r g b → Attr Cd0-2)
    Merge SOP
    SOP To POP
    Proximity POP  (Radius 0.15, Connect ON, Max 42)
    Spring POP     (Constant 65, Damping 15, Rest 0)
    POP To SOP
               │
    ┌──────────┴──────────┐
    geo_lines              geo_dots
    Lines, Width 3         Point SOP 0.02
    Constant MAT           Sprites 15px
    Point Color × 2.5      Color (1, 0.85, 0.6) × 3.0
               │
    Render TOP (Orthographic Camera)
    Blur 6 → Blur 20
    Level  Brightness 1.8
    Composite Add × 2
    Color Correct  Hue 340°  Sat 1.4
               │
    Video In ──► Composite (Screen)
                 └── Final Output
```

---

## Key Parameters

| Node | Parameter | Value | Notes |
|---|---|---|---|
| Math 1 | Post-Add | `-0.5` | Centers coordinates around origin |
| Math 2 | Scope `ty`, Multiply | `-0.5625` | Corrects MediaPipe y-axis flip |
| Noise CHOP | Amplitude R/G/B | `0.9 / 0.3 / 0.6` | Per-channel color noise |
| Proximity POP | Radius | `0.15` | Connection distance threshold |
| Proximity POP | Max Connections | `42` | Cap per-particle edge count |
| Spring POP | Constant | `65` | Spring stiffness |
| Spring POP | Damping | `15` | Oscillation damping |
| Spring POP | Rest Length | `0` | Particles always pull toward anchor |
| geo_lines | Width | `3` | Line render width |
| geo_lines | Multiply | `2.5` | Color brightness multiplier |
| geo_dots | Sprite Size | `15px` | Dot render size |
| geo_dots | Multiply | `3.0` | Dot brightness multiplier |
| Blur 1 | Size | `6` | Tight glow pass |
| Blur 2 | Size | `20` | Wide halo pass |
| Level | Brightness | `1.8` | Post-blur amplification |
| Color Correct | Hue | `340°` | Shifts palette toward magenta/pink |
| Color Correct | Saturation | `1.4` | Pushes color intensity |

---

## How the Physics Works

**Spring POP with Rest = 0** means every particle has a zero rest-length spring to its hand anchor. Without damping it would oscillate forever — Damping 15 bleeds energy so the web settles while still feeling elastic. Raising the Constant makes it snappier; raising Damping makes it sluggish. The sweet spot for fluid motion is roughly K 50–80, Damping 12–20.

**Proximity POP** scans all particle pairs each frame and connects any within Radius 0.15 (in normalized SOP space). Max Connections 42 prevents combinatorial explosion when hands overlap. The connections are the edges that get rendered as `geo_lines`.

**Color pipeline** — the Noise CHOP outputs three channels (r, g, b) that are merged with position channels (tx, ty, tz). When CHOP To SOP maps these to the `Cd` point attribute, each particle carries its own animated color into the render. The differential amplitudes (0.9, 0.3, 0.6) create the warm-red / muted-green / mid-blue look before hue rotation.

---

## Browser Demo

`elastic-glow.html` is a standalone self-contained file — no build step, no dependencies. Open it directly in any modern browser.

- **Mouse** controls Hand 1; Hand 2 mirrors automatically
- **DUAL mode** — two-finger touch gives independent control of both hands
- All physics parameters (Spring K, Damping, Proximity Radius, Glow, Hue) are live sliders

---

## File Structure

```
elastic-glow/
├── elastic_glow.toe       # Main TouchDesigner project
├── elastic-glow.html      # Standalone browser demo
├── scripts/
│   └── mediapipe_input.py # MediaPipe hand detection script (runs inside TD)
├── assets/
│   └── preview.gif        # Optional: add your own capture here
└── README.md
```

---

## Customization Ideas

- **More hands** — duplicate the H2 chain a third time and route a third `In CHOP` from the MediaPipe script
- **Audio reactivity** — pipe an Audio Analysis CHOP into Spring Constant or Proximity Radius for beat-driven morphing
- **Feedback loop** — add a Feedback TOP before the Composite to leave trails
- **Export** — use Movie File Out TOP to record; set to HAP codec for real-time playback in VJ software

---

## License

MIT — do whatever you want, attribution appreciated.

---

## Credits

Built with [TouchDesigner](https://derivative.ca) by Derivative and [MediaPipe](https://mediapipe.dev) by Google.
