# Virtual Drum Set — "Music Band"

> A small, fun computer-vision + audio app that turns your hands into a virtual drum kit using a webcam.

---

## Overview

This project provides a lightweight virtual drum set implemented in Python. It detects hands from a webcam feed and maps simple gestures (hand proximity / a hit motion) to different drum sounds. It uses a hand-tracking module, OpenCV for video input and drawing, NumPy for numeric operations, and Pygame to play audio samples.

The main program is `main.py` and the expected folder layout (relevant files) is:

- `main.py` — primary script that runs the camera, detects hands and draws the drum set.
- `handtrackmodule.py` — hand detection/tracking module (expected to expose `handDetector`).
- `sounds/` — directory with audio files used by each drum (e.g. `snare drum.mp3`, `base drum.mp3`, etc.).

## Features

- Real-time hand detection via `handtrackmodule.handDetector`.
- Five drum targets are drawn to the camera view with glowing/pulse animation when hit.
- Plays percussive sounds (snare, crash, ride, floor tom, bass drum) via `pygame.mixer`.
- Simple distance-based hit detection calibrated to convert pixel distances to approximate centimeters.
- Per-hand cooldown to avoid repeated triggers (default 0.5s).

## Requirements

This project was developed with Python 3.10+ and requires the following packages (installable via pip):

- numpy
- opencv-python
- pygame

If you use a virtual environment, activate it before installing dependencies.

Example (PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Or install packages manually:

```powershell
pip install numpy opencv-python pygame
```

## Quick start

1. Make sure your webcam is connected and free for use.
2. Ensure the file `handtrackmodule.py` is present in the same folder and exposes the `handDetector` class with methods `findHands(img, draw=True)` and `findPosition(img, draw=True)` returning landmarks and bounding boxes compatible with `main.py`.
3. Make sure the `sounds/` directory contains the mp3 files referenced by `main.py`:
   - `base drum.mp3`
   - `snare drum.mp3`
   - `floor tom drum.mp3`
   - `crash cymbal.mp3`
   - `ride cymbal.mp3`
4. Run the script:

```powershell
python "d:\projects\music band\main.py"
```

Press `Esc` to exit the program.

## How it works (technical)

- The camera feed is captured using OpenCV (`cv2.VideoCapture(0)`) and flipped horizontally for a mirror view.
- `handDetector.findHands` processes the frame and (optionally) draws landmarks. `findPosition` returns a list of landmark sets and a list of bounding boxes per detected hand.
- The script computes the Euclidean distance between two hand landmarks (landmarks 5 and 17) for each detected hand and converts pixel distance into an estimated centimeters value using a second-order polynomial calibration (coefficients are precomputed in `main.py`). If the distance falls under a threshold (40 cm by default) and the per-hand cooldown has expired, a drum hit is triggered.
- Drum hit detection maps the center point of each drawn drum to a check whether that point lies within the hand's bounding box. When hit:
  - The corresponding sound is played with `pygame.mixer.Sound.play()`.
  - A timestamp is stored to animate a short glowing/pulse effect for that drum.

## Configuration

- Cooldown: change the `cooldown` variable (seconds) to control minimum time between hits per hand.
- Drum positions and sizes are computed in `create_drum_set_figure`. You can adjust offsets and radius values to change the layout or scale.
- Distance calibration: the polynomial `coeff` at the top maps measured pixel distance to centimeters. If your camera or setup differs, re-calibrate by measuring a known distance vs pixel distance.

## Troubleshooting

- No sound: ensure your system audio is not muted and that `pygame.mixer.init()` completes successfully. If you see errors about audio drivers on Windows, try installing/using the default Windows audio drivers or run as an elevated user.
- No hands detected: confirm `handtrackmodule.py` exists and is compatible, and that the camera feed is valid. Test camera separately with `cv2.VideoCapture`.
- Poor hit detection: increase/decrease the `40` cm threshold or adjust cooldown. Lighting and background heavily affect hand-tracking accuracy.
- Script crashes on import: check you have the required packages and correct Python version.

## Suggested improvements (next steps)

- Add command-line arguments (argparse) for changing camera index, cooldown, thresholds, and sound filenames.
- Add per-drum volume control and support for WAV to lower latency.
- Replace the crude bounding-box hit test with a faster pixel/contour intersection or per-finger landmark checks to improve accuracy.
- Package into a simple GUI with PySimpleGUI or Tkinter to toggle drawings, calibrate distances, test sounds, and capture screenshots.
- Add unit tests for helper functions (e.g., distance-to-cm mapping) and a CI pipeline for dependency checks.

## Files changed / created by this README

- `README.md` — this document (added)

---

If you'd like, I can also:

- add a `requirements.txt` with pinned versions,
- add a short configuration script to calibrate the distance-to-cm polynomial,
- or update `main.py` to accept command-line flags and show on-screen controls.

Tell me which follow-up you'd prefer and I'll implement it.
