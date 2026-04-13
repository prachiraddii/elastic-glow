"""
elastic-glow / mediapipe_input.py
MediaPipe hand tracking script for TouchDesigner.

Setup:
  1. Add a Script CHOP to your network.
  2. Paste this file path into the Script CHOP's "Script" parameter,
     OR copy-paste the contents directly into the Script CHOP editor.
  3. Connect a Video Device In TOP (your webcam) and reference it below.
  4. The CHOP outputs channels: h1:0:x h1:0:y h1:0:z ... h2:20:x h2:20:y h2:20:z
     (21 landmarks × 2 hands × 3 axes = 126 channels max)

Dependencies:
  pip install mediapipe opencv-python
  (run inside TD's Python: Help > Open Palette > textport)
"""

import mediapipe as mp
import numpy as np
import cv2

# ── Configuration ─────────────────────────────────────────────────────────────
VIDEO_TOP_PATH = '/project1/videodevicein1'   # change to your Video In TOP path
MAX_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE  = 0.6
# ──────────────────────────────────────────────────────────────────────────────

_hands = None
_mp_drawing = mp.solutions.drawing_utils

def _init_mediapipe():
    global _hands
    _hands = mp.solutions.hands.Hands(
        static_image_mode=False,
        max_num_hands=MAX_HANDS,
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
    )

def _get_frame():
    """Pull the latest frame from a TouchDesigner TOP as a numpy array."""
    top = op(VIDEO_TOP_PATH)
    if top is None:
        return None
    mem = top.numpyArray(delayed=False)
    if mem is None:
        return None
    # TD gives RGBA float32 0..1 — convert to BGR uint8 for MediaPipe
    bgr = cv2.cvtColor((mem[:, :, :3] * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    return bgr

def _build_channels(results, num_channels):
    """
    Returns a dict: channel_name -> float value
    Landmarks are normalised 0..1 (x: right, y: down, z: depth estimate).
    Missing hands default to 0.0.
    """
    data = {}
    for hand_idx in range(MAX_HANDS):
        prefix = f'h{hand_idx + 1}'
        for lm_idx in range(21):
            for axis in ('x', 'y', 'z'):
                data[f'{prefix}:{lm_idx}:{axis}'] = 0.0

    if results and results.multi_hand_landmarks:
        for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            if hand_idx >= MAX_HANDS:
                break
            prefix = f'h{hand_idx + 1}'
            for lm_idx, lm in enumerate(hand_landmarks.landmark):
                data[f'{prefix}:{lm_idx}:x'] = lm.x
                data[f'{prefix}:{lm_idx}:y'] = lm.y
                data[f'{prefix}:{lm_idx}:z'] = lm.z

    return data

# ── TouchDesigner Script CHOP callbacks ───────────────────────────────────────

def onSetupParameters(scriptOp):
    """Called once when the Script CHOP is created."""
    _init_mediapipe()

def cook(scriptOp):
    """Called every frame."""
    global _hands

    if _hands is None:
        _init_mediapipe()

    frame = _get_frame()
    results = None

    if frame is not None:
        frame.flags.writeable = False
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = _hands.process(rgb)

    channel_data = _build_channels(results, scriptOp.numChans)

    # Create or update channels
    scriptOp.clear()
    for name, value in channel_data.items():
        chan = scriptOp.appendChan(name)
        chan[0] = value
