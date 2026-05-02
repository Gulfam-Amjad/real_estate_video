"""
effects.py
----------
Per-image zoom/pan effect generators.
Each function takes a PIL Image + config and returns a list of numpy frames.
"""

import numpy as np
from PIL import Image


def ease_in_out(t: float) -> float:
    """Cubic ease-in-out so motion feels smooth, not robotic."""
    return t * t * (3.0 - 2.0 * t)


def crop_resize(img, x1, y1, cw, ch, out_w, out_h):
    """Crop a region and scale it back up to output size."""
    frame = img.crop((x1, y1, x1 + cw, y1 + ch))
    frame = frame.resize((out_w, out_h), Image.LANCZOS)
    return np.array(frame)


def apply_effect(img: Image.Image, effect: str, total_frames: int, zoom_strength: float) -> list:
    """
    Dispatch to the right effect and return list of numpy frames.

    Supported effects:
        zoom_in, zoom_out, pan_right, pan_left,
        pan_up, pan_down, zoom_in_pan_right, zoom_out_pan_left, pulse
    """
    W, H = img.size
    frames = []

    for i in range(total_frames):
        t = ease_in_out(i / max(total_frames - 1, 1))

        if effect == "zoom_in":
            scale = 1.0 - zoom_strength + zoom_strength * t
            cw, ch = int(W * scale), int(H * scale)
            x1, y1 = (W - cw) // 2, (H - ch) // 2

        elif effect == "zoom_out":
            scale = 1.0 - zoom_strength * t
            cw, ch = int(W * scale), int(H * scale)
            x1, y1 = (W - cw) // 2, (H - ch) // 2

        elif effect == "pan_right":
            cw, ch = int(W * (1 - zoom_strength)), int(H * (1 - zoom_strength))
            x1 = int((W - cw) * t)
            y1 = (H - ch) // 2

        elif effect == "pan_left":
            cw, ch = int(W * (1 - zoom_strength)), int(H * (1 - zoom_strength))
            x1 = int((W - cw) * (1 - t))
            y1 = (H - ch) // 2

        elif effect == "pan_up":
            cw, ch = int(W * (1 - zoom_strength)), int(H * (1 - zoom_strength))
            x1 = (W - cw) // 2
            y1 = int((H - ch) * (1 - t))

        elif effect == "pan_down":
            cw, ch = int(W * (1 - zoom_strength)), int(H * (1 - zoom_strength))
            x1 = (W - cw) // 2
            y1 = int((H - ch) * t)

        elif effect == "zoom_in_pan_right":
            scale = 1.0 - zoom_strength + zoom_strength * t
            cw, ch = int(W * scale), int(H * scale)
            x1 = int((W - cw) * t * 0.5)
            y1 = (H - ch) // 2

        elif effect == "zoom_out_pan_left":
            scale = 1.0 - zoom_strength * t
            cw, ch = int(W * scale), int(H * scale)
            x1 = int((W - cw) * (1 - t) * 0.5)
            y1 = (H - ch) // 2

        elif effect == "pulse":
            # gentle breathe: zoom in then zoom back out
            pulse_t = abs(np.sin(t * np.pi))
            scale = 1.0 - zoom_strength * 0.5 * pulse_t
            cw, ch = int(W * scale), int(H * scale)
            x1, y1 = (W - cw) // 2, (H - ch) // 2

        else:
            # fallback: static
            cw, ch = W, H
            x1, y1 = 0, 0

        # safety clamp so crop never goes out of bounds
        x1 = max(0, min(x1, W - cw))
        y1 = max(0, min(y1, H - ch))

        frames.append(crop_resize(img, x1, y1, cw, ch, W, H))

    return frames


# Cycle of effects to auto-assign across many images
EFFECT_CYCLE = [
    "zoom_in",
    "pan_right",
    "zoom_out",
    "pan_left",
    "zoom_in_pan_right",
    "pan_up",
    "zoom_out_pan_left",
    "pan_down",
    "pulse",
]


def auto_assign_effects(num_images: int) -> list:
    """Round-robin assign different effects so no two consecutive images look the same."""
    return [EFFECT_CYCLE[i % len(EFFECT_CYCLE)] for i in range(num_images)]
