<<<<<<< HEAD
# 🏠 PropReel — Real Estate Video Generator

Turn 5–30 property photos into a professional showcase video in minutes.
Zoom effects, pan effects, intro/outro cards, agent branding, watermark, background music — all free.

---

## ⚡ Quick Start (3 steps)

### Step 1 — Install Python packages

Open a terminal inside the project folder and run:

```bash
pip install -r requirements.txt
```

This installs: streamlit, Pillow, numpy, imageio, moviepy.
All 100% free and open source.

---

### Step 2 — Install ffmpeg (one time only)

ffmpeg handles the final video encoding. Install it once for your OS:

**Windows:**
1. Download from https://ffmpeg.org/download.html  (get the "Windows builds" zip)
2. Extract it to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your System PATH
4. Verify: open CMD and type `ffmpeg -version`

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
# real_estate_video

Real estate video generator built with Streamlit.

## Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Install ffmpeg if it is not already available on your system.

3. Run the app:

```bash
streamlit run app.py
```

## Project Structure

- `app.py` - Streamlit app entry point
- `core/` - audio, effects, overlays, transitions, and video building helpers
- `assets/music/` - background music assets
- `requirements.txt` - Python dependencies

## Notes

- The app expects ffmpeg to be installed for final video export.
- Add your own property photos and branding assets through the UI.
## 🔧 Troubleshooting

**"No module named moviepy"**
→ Run `pip install moviepy`

**"ffmpeg not found" or video has no audio**
→ Install ffmpeg (see Step 2 above)

**App is slow on first run**
→ Normal — imageio downloads the ffmpeg binary on first use.

**Images look stretched**
→ Choose the format that matches your photos. Landscape photos → 16:9. Portrait → 9:16.

---

## 🚀 Deploy to Streamlit Cloud (Share Publicly, Free)

1. Push this folder to a GitHub repo
2. Go to https://share.streamlit.io
3. Connect your GitHub repo, set main file to `app.py`
4. Click Deploy — done. You get a public URL to share with agents.

---

Built with ❤️ using Streamlit · Pillow · MoviePy · imageio · NumPy
=======
# real_estate_video
>>>>>>> origin/main
