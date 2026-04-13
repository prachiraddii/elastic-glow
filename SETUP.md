# Setup Guide — Elastic Glow

## Step 1 — Install dependencies inside TouchDesigner's Python

Open TouchDesigner, then open the Textport:  
**Help → Open Palette → Textport** (or press `Alt + T`)

Paste and run:

```python
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "mediapipe", "opencv-python"])
```

Restart TouchDesigner after install.

---

## Step 2 — Add the Script CHOP

1. In your network, press `Tab` → type `Script` → select **Script CHOP**
2. In the Script CHOP parameters, set **Cook Type** to `Every Frame`
3. Click the **Script** parameter → browse to `scripts/mediapipe_input.py`  
   (or copy-paste the file contents directly into the editor)
4. Change `VIDEO_TOP_PATH` at the top of the script to match your **Video Device In TOP** path

---

## Step 3 — Connect the network

Wire the Script CHOP output into the **In CHOP** inside the Base COMP (Generate GUI).  
The CHOP outputs 126 channels in this pattern:

```
h1:0:x  h1:0:y  h1:0:z
h1:1:x  h1:1:y  h1:1:z
...
h1:20:x h1:20:y h1:20:z
h2:0:x  h2:0:y  h2:0:z
...
h2:20:z
```

The **Select CHOPs** in the network use the pattern `h1:*:x` etc. to slice these automatically.

---

## Step 4 — Verify tracking

Enable the Script CHOP viewer. You should see channels jumping around as you move your hands.  
If channels stay at `0.0`, check:

- The `VIDEO_TOP_PATH` variable points to a live TOP with a camera signal
- MediaPipe installed without errors (re-run pip install in Textport to confirm)
- Your webcam is selected in the **Video Device In** TOP

---

## MediaPipe landmark map

```
Wrist         0
Thumb         1  2  3  4
Index         5  6  7  8
Middle        9 10 11 12
Ring         13 14 15 16
Pinky        17 18 19 20
```

You can use individual landmark channels (e.g. `h1:8:x` = index fingertip x) to drive
specific effects independently of the full cloud.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: mediapipe` | Run pip install in TD Textport, restart TD |
| Channels all zero, no error | Check VIDEO_TOP_PATH — op() returned None |
| Laggy / dropped frames | Lower webcam resolution in Video Device In TOP (640×480 is plenty) |
| Only one hand tracked | Check `MAX_HANDS = 2` in the script |
| TD crash on load | mediapipe version conflict — try `pip install mediapipe==0.10.9` |
