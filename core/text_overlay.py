"""
text_overlay.py
---------------
Renders text (property info, agent branding, intro/outro cards)
directly onto numpy frames using PIL ImageDraw.
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import platform


# ── Font loader ──────────────────────────────────────────────────────────────

def _load_font(size: int, bold: bool = False):
    """
    Try to find a decent system font. Falls back to PIL default if nothing found.
    Works on Windows, Mac, and Linux.
    """
    candidates = []

    system = platform.system()
    if system == "Windows":
        candidates = [
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
        ]
    elif system == "Darwin":  # macOS
        candidates = [
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
        ]
    else:  # Linux
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf" if bold else "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
        ]

    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue

    # Last resort — PIL built-in bitmap font (small but always works)
    return ImageFont.load_default()


# ── Shadow helper ─────────────────────────────────────────────────────────────

def _draw_text_with_shadow(draw, pos, text, font, fill, shadow_color=(0, 0, 0, 180), offset=2):
    """Draw text with a drop shadow so it's readable on any background."""
    x, y = pos
    draw.text((x + offset, y + offset), text, font=font, fill=shadow_color)
    draw.text((x, y), text, font=font, fill=fill)


# ── Intro card ────────────────────────────────────────────────────────────────

def make_intro_card(width: int, height: int, fps: int, duration_sec: int, prop_info: dict) -> list:
    """
    Generate frames for a dark intro card showing property details.

    prop_info keys: title, price, location, bedrooms, bathrooms, area
    Returns list of numpy frames.
    """
    total_frames = fps * duration_sec
    frames = []

    # Dark luxury background
    bg = Image.new("RGB", (width, height), color=(10, 10, 10))
    draw = ImageDraw.Draw(bg)

    # Gold horizontal rule lines
    gold = (201, 168, 76)
    line_y1 = int(height * 0.35)
    line_y2 = int(height * 0.65)
    draw.rectangle([int(width * 0.1), line_y1, int(width * 0.9), line_y1 + 2], fill=gold)
    draw.rectangle([int(width * 0.1), line_y2, int(width * 0.9), line_y2 + 2], fill=gold)

    # Fonts
    f_title = _load_font(int(height * 0.07), bold=True)
    f_sub   = _load_font(int(height * 0.04), bold=False)
    f_small = _load_font(int(height * 0.03), bold=False)

    # Title
    title_text = prop_info.get("title", "Property Showcase")
    _draw_text_with_shadow(draw, (int(width * 0.1), int(height * 0.38)), title_text, f_title, fill=(255, 255, 255))

    # Price
    price = prop_info.get("price", "")
    if price:
        _draw_text_with_shadow(draw, (int(width * 0.1), int(height * 0.48)), f"PKR {price}", f_sub, fill=gold)

    # Details row
    details = []
    if prop_info.get("bedrooms"):  details.append(f"🛏  {prop_info['bedrooms']} Beds")
    if prop_info.get("bathrooms"): details.append(f"🚿  {prop_info['bathrooms']} Baths")
    if prop_info.get("area"):      details.append(f"📐  {prop_info['area']}")
    detail_str = "    |    ".join(details)
    if detail_str:
        _draw_text_with_shadow(draw, (int(width * 0.1), int(height * 0.55)), detail_str, f_small, fill=(200, 200, 200))

    # Location
    location = prop_info.get("location", "")
    if location:
        _draw_text_with_shadow(draw, (int(width * 0.1), int(height * 0.68)), f"📍  {location}", f_small, fill=(180, 180, 180))

    bg_arr = np.array(bg)

    # Fade in over first 0.5s, hold, fade out over last 0.5s
    fade_frames = int(fps * 0.5)
    for i in range(total_frames):
        if i < fade_frames:
            alpha = i / fade_frames
        elif i > total_frames - fade_frames:
            alpha = (total_frames - i) / fade_frames
        else:
            alpha = 1.0
        frame = (bg_arr * alpha).astype(np.uint8)
        frames.append(frame)

    return frames


# ── Outro card ────────────────────────────────────────────────────────────────

def make_outro_card(width: int, height: int, fps: int, duration_sec: int, agent_info: dict) -> list:
    """
    Generate frames for the outro card with agent branding.

    agent_info keys: name, phone, agency, logo (PIL Image or None)
    """
    total_frames = fps * duration_sec
    bg = Image.new("RGB", (width, height), color=(10, 10, 10))
    draw = ImageDraw.Draw(bg)

    gold = (201, 168, 76)

    # Logo if provided
    logo = agent_info.get("logo")
    logo_h = int(height * 0.15)
    logo_offset_y = int(height * 0.25)
    if logo:
        try:
            logo_resized = logo.copy()
            logo_resized.thumbnail((int(width * 0.2), logo_h), Image.LANCZOS)
            lw, lh = logo_resized.size
            logo_x = (width - lw) // 2
            if logo_resized.mode == "RGBA":
                bg.paste(logo_resized, (logo_x, logo_offset_y), logo_resized)
            else:
                bg.paste(logo_resized, (logo_x, logo_offset_y))
        except Exception:
            pass

    f_agency = _load_font(int(height * 0.06), bold=True)
    f_name   = _load_font(int(height * 0.045), bold=False)
    f_phone  = _load_font(int(height * 0.05), bold=True)
    f_tag    = _load_font(int(height * 0.03), bold=False)

    cy = int(height * 0.45)
    agency = agent_info.get("agency", "")
    if agency:
        _draw_text_with_shadow(draw, (int(width * 0.1), cy), agency, f_agency, fill=gold)
        cy += int(height * 0.1)

    name = agent_info.get("name", "")
    if name:
        _draw_text_with_shadow(draw, (int(width * 0.1), cy), name, f_name, fill=(220, 220, 220))
        cy += int(height * 0.08)

    phone = agent_info.get("phone", "")
    if phone:
        _draw_text_with_shadow(draw, (int(width * 0.1), cy), f"📞  {phone}", f_phone, fill=(255, 255, 255))

    # Tagline bottom
    tag = agent_info.get("tagline", "Your Dream Property Awaits")
    _draw_text_with_shadow(draw, (int(width * 0.1), int(height * 0.85)), tag, f_tag, fill=(120, 120, 120))

    # Gold rule
    draw.rectangle([int(width * 0.1), int(height * 0.42), int(width * 0.9), int(height * 0.42) + 2], fill=gold)

    bg_arr = np.array(bg)
    fade_frames = int(fps * 0.5)
    frames = []
    for i in range(total_frames):
        if i < fade_frames:
            alpha = i / fade_frames
        elif i > total_frames - fade_frames:
            alpha = (total_frames - i) / fade_frames
        else:
            alpha = 1.0
        frames.append((bg_arr * alpha).astype(np.uint8))

    return frames


# ── Watermark ─────────────────────────────────────────────────────────────────

def apply_watermark(frames: list, watermark_text: str, logo: Image.Image = None, position: str = "bottom-right") -> list:
    """
    Burn a subtle watermark (text or logo) into every frame.
    Position: top-left, top-right, bottom-left, bottom-right
    """
    if not frames:
        return frames

    H, W = frames[0].shape[:2]
    font = _load_font(max(16, int(H * 0.025)))
    result = []

    for frame_arr in frames:
        img = Image.fromarray(frame_arr)
        draw = ImageDraw.Draw(img, "RGBA")

        pad = int(W * 0.02)

        if logo:
            wm = logo.copy()
            wm_h = int(H * 0.06)
            wm.thumbnail((int(W * 0.12), wm_h), Image.LANCZOS)
            lw, lh = wm.size
            if position == "bottom-right":
                lx, ly = W - lw - pad, H - lh - pad
            elif position == "bottom-left":
                lx, ly = pad, H - lh - pad
            elif position == "top-right":
                lx, ly = W - lw - pad, pad
            else:
                lx, ly = pad, pad

            if wm.mode == "RGBA":
                img.paste(wm, (lx, ly), wm)
            else:
                img.paste(wm, (lx, ly))
        elif watermark_text:
            try:
                bbox = draw.textbbox((0, 0), watermark_text, font=font)
                tw = bbox[2] - bbox[0]
                th = bbox[3] - bbox[1]
            except Exception:
                tw, th = len(watermark_text) * 8, 16

            if position == "bottom-right":
                tx, ty = W - tw - pad, H - th - pad
            elif position == "bottom-left":
                tx, ty = pad, H - th - pad
            elif position == "top-right":
                tx, ty = W - tw - pad, pad
            else:
                tx, ty = pad, pad

            draw.text((tx + 1, ty + 1), watermark_text, font=font, fill=(0, 0, 0, 140))
            draw.text((tx, ty), watermark_text, font=font, fill=(255, 255, 255, 160))

        result.append(np.array(img.convert("RGB")))

    return result


# ── Caption overlay ───────────────────────────────────────────────────────────

def apply_caption(frames: list, caption: str, fade_frames: int = 15) -> list:
    """
    Overlay a bottom caption bar on a list of frames.
    Fades in over first `fade_frames` frames.
    """
    if not caption or not frames:
        return frames

    H, W = frames[0].shape[:2]
    font = _load_font(max(18, int(H * 0.035)), bold=True)
    bar_h = int(H * 0.12)
    result = []

    for i, frame_arr in enumerate(frames):
        img = Image.fromarray(frame_arr).convert("RGBA")

        # semi-transparent black bar at bottom
        alpha = min(1.0, i / max(fade_frames, 1))
        bar_alpha = int(200 * alpha)
        overlay = Image.new("RGBA", (W, bar_h), (0, 0, 0, bar_alpha))
        img.paste(overlay, (0, H - bar_h), overlay)

        draw = ImageDraw.Draw(img)
        try:
            bbox = draw.textbbox((0, 0), caption, font=font)
            tw = bbox[2] - bbox[0]
        except Exception:
            tw = len(caption) * 10

        tx = (W - tw) // 2
        ty = H - bar_h + int(bar_h * 0.25)

        text_alpha = int(255 * alpha)
        draw.text((tx + 1, ty + 1), caption, font=font, fill=(0, 0, 0, text_alpha))
        draw.text((tx, ty), caption, font=font, fill=(255, 255, 255, text_alpha))

        result.append(np.array(img.convert("RGB")))

    return result
