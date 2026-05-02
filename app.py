"""
app.py
------
Real Estate Video Generator — Streamlit frontend.
Run with: streamlit run app.py
"""

import streamlit as st
from PIL import Image
import tempfile
import os

from core.video_builder import build_video, RESOLUTIONS
from core.effects import EFFECT_CYCLE

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="PropReel — Real Estate Video Generator",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS — dark luxury theme ────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300;400;600;700&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Root variables ── */
:root {
    --gold: #c9a84c;
    --gold-light: #e8c96a;
    --dark: #0a0a0a;
    --dark-card: #141414;
    --dark-border: #2a2a2a;
    --text: #e8e8e8;
    --muted: #888;
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--dark) !important;
    color: var(--text) !important;
}

.stApp {
    background-color: var(--dark) !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: var(--dark-card) !important;
    border-right: 1px solid var(--dark-border) !important;
}

[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Cormorant Garamond', serif;
    color: var(--gold) !important;
    font-size: 1rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    border-bottom: 1px solid var(--dark-border);
    padding-bottom: 0.5rem;
    margin-top: 1.5rem;
}

/* ── Main header ── */
.main-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid var(--dark-border);
    margin-bottom: 2rem;
}

.main-header h1 {
    font-family: 'Cormorant Garamond', serif;
    font-size: 3.2rem;
    font-weight: 300;
    letter-spacing: 0.08em;
    color: #ffffff;
    margin: 0;
    line-height: 1.1;
}

.main-header h1 span {
    color: var(--gold);
}

.main-header p {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    color: var(--muted);
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-top: 0.5rem;
}

/* ── Section labels ── */
.section-label {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.2rem;
    font-weight: 600;
    color: var(--gold);
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 1.5rem 0 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--dark-border);
    margin-left: 0.5rem;
}

/* ── Cards ── */
.info-card {
    background: var(--dark-card);
    border: 1px solid var(--dark-border);
    border-radius: 4px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
}

/* ── Image grid ── */
.image-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    gap: 8px;
    margin: 1rem 0;
}

.image-thumb {
    border-radius: 3px;
    overflow: hidden;
    border: 1px solid var(--dark-border);
}

/* ── Effect badge ── */
.effect-badge {
    display: inline-block;
    background: rgba(201, 168, 76, 0.12);
    border: 1px solid rgba(201, 168, 76, 0.3);
    color: var(--gold);
    font-size: 0.7rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 2px;
    margin: 2px;
}

/* ── Inputs ── */
.stTextInput input, .stTextArea textarea, .stSelectbox select {
    background: #1a1a1a !important;
    border: 1px solid var(--dark-border) !important;
    color: var(--text) !important;
    border-radius: 3px !important;
}

.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--gold) !important;
    box-shadow: 0 0 0 1px rgba(201, 168, 76, 0.2) !important;
}

/* ── Sliders ── */
.stSlider [data-baseweb="slider"] [data-testid="stThumbValue"] {
    background: var(--gold) !important;
    color: var(--dark) !important;
}

.stSlider [data-baseweb="slider"] div[role="slider"] {
    background: var(--gold) !important;
}

/* ── Buttons ── */
.stButton > button {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    background: transparent !important;
    border: 1px solid var(--dark-border) !important;
    color: var(--text) !important;
    border-radius: 2px !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    border-color: var(--gold) !important;
    color: var(--gold) !important;
    background: rgba(201, 168, 76, 0.05) !important;
}

/* ── Generate button (primary) ── */
div[data-testid="stButton"].generate-btn > button,
.generate-btn button {
    background: var(--gold) !important;
    color: #000 !important;
    border-color: var(--gold) !important;
    font-weight: 600 !important;
    padding: 0.75rem 2rem !important;
    font-size: 0.9rem !important;
    width: 100%;
}

/* ── Progress bar ── */
.stProgress > div > div {
    background: var(--gold) !important;
}

/* ── Success / info banners ── */
.stSuccess {
    background: rgba(201, 168, 76, 0.08) !important;
    border: 1px solid rgba(201, 168, 76, 0.3) !important;
    color: var(--gold) !important;
    border-radius: 3px !important;
}

/* ── Checkboxes ── */
.stCheckbox label {
    color: var(--text) !important;
    font-size: 0.9rem !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 1px dashed var(--dark-border) !important;
    border-radius: 4px !important;
    background: var(--dark-card) !important;
    padding: 1rem !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--gold) !important;
}

/* ── Tab labels ── */
.stTabs [data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.82rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted) !important;
}

.stTabs [aria-selected="true"] {
    color: var(--gold) !important;
    border-bottom-color: var(--gold) !important;
}

/* ── Divider ── */
hr {
    border-color: var(--dark-border) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--dark); }
::-webkit-scrollbar-thumb { background: var(--dark-border); }

/* ── Image caption text ── */
.stImage > div > div > p {
    color: var(--muted) !important;
    font-size: 0.75rem !important;
}
</style>
""", unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="main-header">
    <h1>Prop<span>Reel</span></h1>
    <p>Professional Real Estate Video Generator</p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — Settings
# ═══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("### 🎬 Video Settings")

    resolution = st.selectbox("Format / Aspect Ratio", list(RESOLUTIONS.keys()), index=0)

    fps = st.select_slider("Frame Rate (FPS)", options=[15, 24, 30, 60], value=30)

    duration_per_image = st.slider("Seconds per Image", min_value=2, max_value=10, value=4)

    transition_sec = st.slider("Transition Duration (sec)", min_value=0.2, max_value=1.5, value=0.6, step=0.1)

    zoom_strength = st.slider(
        "Zoom / Pan Intensity",
        min_value=0.05, max_value=0.45, value=0.20, step=0.05,
        help="How far the camera moves. 0.05 = subtle, 0.45 = dramatic"
    )

    st.markdown("### 🎵 Background Music")
    music_file = st.file_uploader(
        "Upload Music (MP3 / WAV / OGG)",
        type=["mp3", "wav", "ogg"],
        help="Free music: https://pixabay.com/music  or  YouTube Audio Library"
    )
    music_volume_note = st.caption("💡 Get free music at pixabay.com/music")

    st.markdown("### 🎞️ Cards")
    show_intro = st.checkbox("Show Intro Card", value=True)
    show_outro = st.checkbox("Show Outro Card", value=True)

    st.markdown("### ⚙️ Effects Mode")
    effects_mode = st.radio(
        "Effect Assignment",
        ["Auto (cycle through all)", "Manual (pick per image)"],
        index=0
    )


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN AREA — Three tabs
# ═══════════════════════════════════════════════════════════════════════════════

tab1, tab2, tab3 = st.tabs(["📸  Images", "🏠  Property Info", "👤  Agent Branding"])


# ── Tab 1: Images ─────────────────────────────────────────────────────────────

with tab1:
    st.markdown('<div class="section-label">Upload Property Images</div>', unsafe_allow_html=True)

    uploaded_images = st.file_uploader(
        "Drag & drop up to 30 images",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        help="Upload 5–30 photos of the property. They'll appear in this order in the video."
    )

    if uploaded_images:
        st.success(f"✓  {len(uploaded_images)} image(s) uploaded")

        # Show grid preview
        cols = st.columns(min(len(uploaded_images), 5))
        pil_images = []
        for idx, uf in enumerate(uploaded_images):
            img = Image.open(uf).convert("RGB")
            pil_images.append(img)
            with cols[idx % 5]:
                st.image(img, use_column_width=True, caption=f"#{idx+1}")

        # Manual effect assignment
        manual_effects = []
        if effects_mode == "Manual (pick per image)":
            st.markdown('<div class="section-label">Effect per Image</div>', unsafe_allow_html=True)
            eff_cols = st.columns(3)
            for idx in range(len(uploaded_images)):
                with eff_cols[idx % 3]:
                    eff = st.selectbox(
                        f"Image #{idx+1}",
                        EFFECT_CYCLE,
                        index=idx % len(EFFECT_CYCLE),
                        key=f"eff_{idx}"
                    )
                    manual_effects.append(eff)

        # Per-image captions
        st.markdown('<div class="section-label">Image Captions (Optional)</div>', unsafe_allow_html=True)
        st.caption("Add a label shown at the bottom of each image (e.g. 'Living Room', 'Master Bedroom')")
        captions = []
        cap_cols = st.columns(3)
        for idx in range(len(uploaded_images)):
            with cap_cols[idx % 3]:
                cap = st.text_input(f"Caption #{idx+1}", placeholder=f"e.g. Kitchen", key=f"cap_{idx}")
                captions.append(cap)
    else:
        st.info("⬆️  Upload property images above to get started.")
        pil_images = []
        manual_effects = []
        captions = []


# ── Tab 2: Property Info ──────────────────────────────────────────────────────

with tab2:
    st.markdown('<div class="section-label">Property Details</div>', unsafe_allow_html=True)
    st.caption("This info appears on the intro card at the start of the video.")

    c1, c2 = st.columns(2)
    with c1:
        prop_title    = st.text_input("Property Title", placeholder="e.g. Luxury 5 Marla House")
        prop_location = st.text_input("Location", placeholder="e.g. DHA Phase 6, Lahore")
        prop_area     = st.text_input("Area", placeholder="e.g. 5 Marla / 2000 sqft")
    with c2:
        prop_price     = st.text_input("Price", placeholder="e.g. 2.5 Crore")
        prop_bedrooms  = st.text_input("Bedrooms", placeholder="e.g. 4")
        prop_bathrooms = st.text_input("Bathrooms", placeholder="e.g. 3")


# ── Tab 3: Agent Branding ──────────────────────────────────────────────────────

with tab3:
    st.markdown('<div class="section-label">Agent / Agency Details</div>', unsafe_allow_html=True)
    st.caption("This appears on the outro card and as a watermark on every frame.")

    c1, c2 = st.columns(2)
    with c1:
        agent_name    = st.text_input("Agent Name", placeholder="e.g. Ahmed Khan")
        agent_agency  = st.text_input("Agency Name", placeholder="e.g. Premium Properties")
        agent_tagline = st.text_input("Tagline", placeholder="e.g. Your Dream Home Awaits")
    with c2:
        agent_phone    = st.text_input("Phone / WhatsApp", placeholder="e.g. 0300-1234567")
        watermark_text = st.text_input("Watermark Text", placeholder="e.g. PremiumProperties.pk")
        wm_position    = st.selectbox("Watermark Position", ["bottom-right", "bottom-left", "top-right", "top-left"])

    st.markdown('<div class="section-label">Agency Logo (Optional)</div>', unsafe_allow_html=True)
    logo_file = st.file_uploader("Upload Logo (PNG with transparent background works best)", type=["png", "jpg", "jpeg"])
    agent_logo = Image.open(logo_file).convert("RGBA") if logo_file else None


# ═══════════════════════════════════════════════════════════════════════════════
# GENERATE SECTION
# ═══════════════════════════════════════════════════════════════════════════════

st.markdown("---")
st.markdown('<div class="section-label">Generate Video</div>', unsafe_allow_html=True)

if not pil_images:
    st.warning("Upload at least 1 image in the **Images** tab to generate a video.")
else:
    # Show a summary before generating
    W, H = RESOLUTIONS[resolution]
    total_dur = (len(pil_images) * duration_per_image) + (3 if show_intro else 0) + (4 if show_outro else 0)

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("Images", len(pil_images))
    col_b.metric("Resolution", f"{W}×{H}")
    col_c.metric("Est. Duration", f"~{total_dur}s")
    col_d.metric("FPS", fps)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🎬  Generate Video", use_container_width=True):

        # ── Assemble inputs ────────────────────────────────────────────────
        prop_info = {
            "title":     prop_title,
            "price":     prop_price,
            "location":  prop_location,
            "bedrooms":  prop_bedrooms,
            "bathrooms": prop_bathrooms,
            "area":      prop_area,
        }

        agent_info = {
            "name":           agent_name,
            "agency":         agent_agency,
            "phone":          agent_phone,
            "tagline":        agent_tagline,
            "watermark_text": watermark_text,
            "logo":           agent_logo,
        }

        settings = {
            "fps":                fps,
            "duration_per_image": duration_per_image,
            "transition_frames":  int(fps * transition_sec),
            "zoom_strength":      zoom_strength,
        }

        effects = manual_effects if (effects_mode == "Manual (pick per image)" and manual_effects) else None

        # Save music to temp file if uploaded
        audio_path = None
        if music_file:
            suffix = "." + music_file.name.split(".")[-1]
            tmp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp_audio.write(music_file.read())
            tmp_audio.close()
            audio_path = tmp_audio.name

        # ── Progress UI ────────────────────────────────────────────────────
        status_text = st.empty()
        progress_bar = st.progress(0)

        def on_progress(label: str, pct: float):
            status_text.markdown(f"**{label}**")
            progress_bar.progress(int(pct * 100))

        # ── Build ──────────────────────────────────────────────────────────
        try:
            with st.spinner(""):
                output_path = build_video(
                    images=pil_images,
                    prop_info=prop_info,
                    agent_info=agent_info,
                    settings=settings,
                    resolution=resolution,
                    captions=captions if any(captions) else None,
                    effects=effects,
                    audio_path=audio_path,
                    show_intro=show_intro,
                    show_outro=show_outro,
                    progress_callback=on_progress,
                )

            progress_bar.progress(100)
            status_text.markdown("✅  **Video ready!**")

            # Read output
            with open(output_path, "rb") as f:
                video_bytes = f.read()

            st.success("🎉  Your PropReel video is ready!")
            st.video(video_bytes)

            # Download buttons
            dl_col1, dl_col2 = st.columns(2)
            with dl_col1:
                st.download_button(
                    label="⬇️  Download MP4",
                    data=video_bytes,
                    file_name=f"propreel_{prop_title.replace(' ','_') or 'video'}.mp4",
                    mime="video/mp4",
                    use_container_width=True,
                )
            with dl_col2:
                st.info(f"📦  File size: {len(video_bytes) / 1_000_000:.1f} MB")

            # Cleanup
            os.unlink(output_path)
            if audio_path and os.path.exists(audio_path):
                os.unlink(audio_path)

        except Exception as e:
            st.error(f"❌  Something went wrong: {e}")
            st.exception(e)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#444; font-size:0.78rem; letter-spacing:0.1em;'>"
    "PROPREEL &nbsp;·&nbsp; FREE MUSIC: PIXABAY.COM/MUSIC &nbsp;·&nbsp; BUILT WITH STREAMLIT + PILLOW + MOVIEPY"
    "</p>",
    unsafe_allow_html=True
)
