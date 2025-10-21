# TO RUN
- Run this in the terminal
```bash
cd python
python .\hand-tracking.py
```
### Here
<div>
    <img src="image/terminal access camera.png" alt="Terminal access camera" width="400">
    <img src="image/image.png" alt="Image" width="280" height="240">
</div>

## Thing added
- **Run  this directory in termial thing are.
- Install Python 3.12: if not installed (option)
```bash
- winget install -e --id Python.Python.3.12
```
- Create and activate a venv in your project:
```bash
- py -3.12 -m venv .venv312
  .\.venv312\Scripts\Activate.ps1
  python -m pip install --upgrade pip
  ```
- Install dependencies (inside the venv):
```bash
- pip install mediapipe opencv-python numpy
```

- run the script:
```bash
- python .\hand-tracking.py
```
## If PowerShell blocks activation, either:
- Run this once in the same shell:
```bash
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```
- Or activate via CMD:
```bash
.\.venv312\Scripts\activate.bat
```
# Shortcuts
- N: add one block at the first hand’s pointer (or center if no hand)
- G: add a centered grid of blocks (3 rows × 4 columns)
- M: add 10 random blocks inside the frame
- C: clear all blocks
- R: reset to the default 3 blocks
- Q: quit