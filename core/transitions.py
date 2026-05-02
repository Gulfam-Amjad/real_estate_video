"""
transitions.py
--------------
Crossfade transition between the last frame of one image
and the first frame of the next image.
"""

import numpy as np


def crossfade(frame_a: np.ndarray, frame_b: np.ndarray, num_frames: int) -> list:
    """
    Blend frame_a into frame_b over num_frames steps.

    Alpha goes from 0 (pure A) to 1 (pure B).
    Uses ease-in-out so the blend feels smooth.

    Returns:
        list of np.ndarray blended frames
    """
    frames = []
    for i in range(num_frames):
        t = i / max(num_frames - 1, 1)
        alpha = t * t * (3.0 - 2.0 * t)          # ease-in-out
        blended = (frame_a * (1 - alpha) + frame_b * alpha).astype(np.uint8)
        frames.append(blended)
    return frames
