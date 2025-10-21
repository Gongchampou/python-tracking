# Hand Tracking Blocks (Windows)

Detect and control multiple on‑screen blocks with your hands using your webcam. Pinch (thumb + index) to grab a block and move it. Supports multiple hands at the same time.

## Features
- **Multi‑hand tracking** (up to 4 hands) via MediaPipe Hands
- **Pinch to grab** with hysteresis to reduce flicker
- **Multiple blocks**: add, move, reset, clear
- **Hotkeys** for fast block spawning
- On‑screen HUD: FPS, hands, blocks, active grabs

## Requirements
- Windows 10/11
- Webcam
- Python **3.12 (x64)**

> MediaPipe currently provides wheels for Python 3.12 on Windows. Use 3.12 for best compatibility.

## Setup

### 1) Install Python 3.12 (if needed)
- Winget (recommended):
```powershell
winget install -e --id Python.Python.3.12
```
- Or download installer (64‑bit):
https://www.python.org/downloads/release/python-3127/

### 2) Create and activate a virtual environment
Run these in the project folder `c:\Users\gongc\OneDrive\Documents\git.com\python`:
```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python -m pip install --upgrade pip
```
If activation is blocked, run in the same shell:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

### 3) Install dependencies
```powershell
pip install mediapipe opencv-python numpy
```

## Run
From the same folder with the venv active:
```powershell
python .\hand-tracking.py
```
If you are not in the folder, use the full path:
```powershell
python C:\Users\gongc\OneDrive\Documents\git.com\python\hand-tracking.py
```

Alternative (run without activating the venv):
```powershell
.\.venv312\Scripts\python.exe .\hand-tracking.py
```

## Controls and gestures
- Pinch (thumb + index) to grab the block under your pointer and move it
- Keys inside the app window:
  - **N**: add one block at the first hand’s pointer (or screen center)
  - **G**: add a centered grid of blocks
  - **M**: add 10 random blocks
  - **C**: clear all blocks
  - **R**: reset to default 3 blocks
  - **Q**: quit

## How it works
- The script `hand-tracking.py` uses MediaPipe Hands to find landmarks per hand.
- It computes a pinch ratio (thumb tip to index tip distance / hand size).
- With hysteresis thresholds, it toggles a per‑hand grab state.
- When grabbing, the hand moves the block it picked; otherwise, the index tip acts as a pointer.

## Troubleshooting
- ModuleNotFoundError: cv2 or mediapipe (wrong interpreter)
  - Activate the venv, then run:
    ```powershell
    .\.venv312\Scripts\Activate.ps1
    python .\hand-tracking.py
    ```
  - Or run the venv’s Python directly (no activation needed):
    ```powershell
    .\.venv312\Scripts\python.exe .\hand-tracking.py
    ```
  - Verify you’re using the venv and Python 3.12:
    ```powershell
    where python
    python -V
    $env:VIRTUAL_ENV
    ```
  - Ensure packages are installed into the venv:
    ```powershell
    .\.venv312\Scripts\pip.exe install --upgrade pip
    .\.venv312\Scripts\pip.exe install mediapipe opencv-python numpy
    ```
- "Could not find mediapipe" when installing
  - Ensure you are using Python 3.12 (x64) and your venv is activated.
- Camera black or busy
  - Try different backends: in code, change `cv2.VideoCapture(0, cv2.CAP_DSHOW)` to `cv2.CAP_MSMF`.
  - Ensure no other app is using the camera.
- Window shows warnings like `Using NORM_RECT without IMAGE_DIMENSIONS`
  - These are from MediaPipe and can usually be ignored.
- Jittery grabbing
  - Improve lighting; keep entire hand in frame.
  - Tweak thresholds in `hand-tracking.py`: `pinch_on` (start), `pinch_off` (release).

## Project files
- `hand-tracking.py` – main application
- `readme.md` – this guide

## License
Personal/educational use. Replace with your license if needed.
