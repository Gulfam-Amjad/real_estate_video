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
sudo apt install ffmpeg
```

---

### Step 3 — Run the app

```bash
streamlit run app.py
```

Your browser will open automatically at:
```
http://localhost:8501
```

---

## 📁 Project Structure

```
real_estate_video/
│
├── app.py                    ← Main Streamlit UI (run this)
├── requirements.txt          ← All dependencies
├── README.md                 ← This file
│
└── core/
    ├── effects.py            ← Zoom/pan effect generators
    ├── transitions.py        ← Crossfade between images
    ├── text_overlay.py       ← Intro card, outro card, watermark, captions
    ├── audio.py              ← Background music mixing
    └── video_builder.py      ← Master pipeline (assembles everything)
```

---

## 🎬 Features

| Feature | Details |
|---|---|
| Multi-image upload | Up to 30 images, drag & drop |
| 9 cinematic effects | zoom_in, zoom_out, pan_right, pan_left, pan_up, pan_down, zoom_in_pan_right, zoom_out_pan_left, pulse |
| Auto effect assignment | Different effect on each image automatically |
| Manual effect picker | Choose exactly which effect for which image |
| Smooth crossfades | Ease-in-out transitions between every image |
| Intro card | Property title, price, bedrooms, bathrooms, area, location |
| Outro card | Agent name, agency, phone, tagline, logo |
| Watermark | Agent/agency name burned into every frame |
| Per-image captions | "Living Room", "Master Bedroom" etc. |
| Background music | Upload any MP3/WAV/OGG — auto loops/trims |
| 4 export formats | YouTube (16:9), Instagram Reels (9:16), Post (1:1), Classic (4:3) |
| Adjustable FPS | 15 / 24 / 30 / 60 |
| Download button | One click to save the final MP4 |

---

## 🎵 Where to Get Free Music

- **Pixabay Music** — https://pixabay.com/music (no attribution required)
- **YouTube Audio Library** — https://studio.youtube.com/channel/UC/music (free to use)
- **Mixkit** — https://mixkit.co/free-stock-music

Download any track as MP3, then upload it in the sidebar.

---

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
