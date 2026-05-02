"""
video_builder.py
----------------
Master pipeline. Takes all inputs and assembles the final MP4.

Flow:
  1. Resize all images to target resolution
  2. Build intro card frames
  3. For each image: apply effect → apply caption → crossfade to next
  4. Build outro card frames
  5. Write silent video with imageio
  6. Mix in background music if provided
  7. Return path to final video
"""

import numpy as np
from PIL import Image
import imageio
import tempfile
import os

from core.effects import apply_effect, auto_assign_effects
from core.transitions import crossfade
from core.text_overlay import (
    make_intro_card,
    make_outro_card,
    apply_watermark,
    apply_caption,
)
from core.audio import mix_audio_into_video


# ── Aspect ratio presets ──────────────────────────────────────────────────────

RESOLUTIONS = {
    "16:9  — YouTube / Landscape (1280×720)": (1280, 720),
    "9:16  — Instagram Reels / TikTok (720×1280)": (720, 1280),
    "1:1   — Instagram Post (720×720)": (720, 720),
    "4:3   — Classic (960×720)": (960, 720),
}


def _resize_image(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """
    Resize image to fill the target dimensions (cover mode — no black bars).
    Crops to center if aspect ratio differs.
    """
    src_w, src_h = img.size
    src_ratio = src_w / src_h
    tgt_ratio = target_w / target_h

    if src_ratio > tgt_ratio:
        # image is wider — fit height, crop sides
        new_h = target_h
        new_w = int(src_ratio * new_h)
    else:
        # image is taller — fit width, crop top/bottom
        new_w = target_w
        new_h = int(new_w / src_ratio)

    img = img.resize((new_w, new_h), Image.LANCZOS)

    # center crop
    left = (new_w - target_w) // 2
    top  = (new_h - target_h) // 2
    img = img.crop((left, top, left + target_w, top + target_h))

    return img


def build_video(
    images: list,                  # list of PIL Images
    prop_info: dict,               # title, price, location, bedrooms, bathrooms, area
    agent_info: dict,              # name, phone, agency, logo, tagline, watermark_text
    settings: dict,                # fps, duration_per_image, transition_frames, zoom_strength
    resolution: str,               # key from RESOLUTIONS dict
    captions: list = None,         # optional per-image caption strings
    effects: list = None,          # optional per-image effect names (auto if None)
    audio_path: str = None,        # optional path to music file
    show_intro: bool = True,
    show_outro: bool = True,
    progress_callback=None,        # callable(step: str, pct: float)
) -> str:
    """
    Full pipeline. Returns path to the final MP4 file.
    """
    W, H = RESOLUTIONS[resolution]
    fps = settings.get("fps", 30)
    dur = settings.get("duration_per_image", 4)
    trans_frames = settings.get("transition_frames", int(fps * 0.6))
    zoom_strength = settings.get("zoom_strength", 0.2)
    frames_per_image = fps * dur

    if effects is None:
        effects = auto_assign_effects(len(images))

    if captions is None:
        captions = [""] * len(images)

    all_frames = []
    total_steps = len(images) + 4   # intro + images + outro + write + audio
    step = 0

    def _progress(label, frac=None):
        nonlocal step
        if frac is None:
            step += 1
            frac = step / total_steps
        if progress_callback:
            progress_callback(label, min(frac, 0.99))

    # ── 1. Intro card ─────────────────────────────────────────────────────────
    if show_intro:
        _progress("Building intro card...")
        intro_frames = make_intro_card(W, H, fps, duration_sec=3, prop_info=prop_info)
        all_frames.extend(intro_frames)

    # ── 2. Image sequence ─────────────────────────────────────────────────────
    prev_last_frame = None

    for idx, (img, eff, cap) in enumerate(zip(images, effects, captions)):
        _progress(f"Processing image {idx + 1} / {len(images)}...")

        # Resize to target resolution
        img_resized = _resize_image(img.convert("RGB"), W, H)

        # Apply zoom/pan effect
        img_frames = apply_effect(img_resized, eff, frames_per_image, zoom_strength)

        # Apply caption bar if provided
        if cap:
            img_frames = apply_caption(img_frames, cap)

        # Crossfade from previous image
        if prev_last_frame is not None and trans_frames > 0:
            trans = crossfade(prev_last_frame, img_frames[0], trans_frames)
            all_frames.extend(trans)

        all_frames.extend(img_frames)
        prev_last_frame = img_frames[-1]

    # ── 3. Outro card ─────────────────────────────────────────────────────────
    if show_outro:
        _progress("Building outro card...")
        if prev_last_frame is not None:
            outro_frames = make_outro_card(W, H, fps, duration_sec=4, agent_info=agent_info)
            trans = crossfade(prev_last_frame, outro_frames[0], trans_frames)
            all_frames.extend(trans)
            all_frames.extend(outro_frames)

    # ── 4. Watermark ──────────────────────────────────────────────────────────
    wm_text = agent_info.get("watermark_text", "")
    wm_logo = agent_info.get("logo")
    if wm_text or wm_logo:
        _progress("Applying watermark...")
        all_frames = apply_watermark(all_frames, wm_text, logo=wm_logo, position="bottom-right")

    # ── 5. Write silent video ─────────────────────────────────────────────────
    _progress("Writing video file...")
    silent_tmp = tempfile.mktemp(suffix="_silent.mp4")
    imageio.mimwrite(silent_tmp, all_frames, fps=fps, codec="libx264", quality=8)

    # ── 6. Mix audio ──────────────────────────────────────────────────────────
    output_path = tempfile.mktemp(suffix="_final.mp4")
    video_duration = len(all_frames) / fps

    if audio_path and os.path.exists(audio_path):
        _progress("Mixing background music...")
        success = mix_audio_into_video(silent_tmp, audio_path, output_path, video_duration)
        if not success:
            import shutil
            shutil.copy(silent_tmp, output_path)
    else:
        import shutil
        shutil.copy(silent_tmp, output_path)

    # cleanup
    if os.path.exists(silent_tmp):
        os.unlink(silent_tmp)

    if progress_callback:
        progress_callback("Done!", 1.0)

    return output_path
