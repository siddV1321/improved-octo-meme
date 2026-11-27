import io
import math
import os
import tempfile
import textwrap
from datetime import date
from pathlib import Path

import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode

st.set_page_config(page_title="Silver Jubilee Invitation Studio", page_icon="✨", layout="wide")

# ---------- Theme and drawing helpers ----------
W, H = 540, 960
BG = (5, 35, 29)
BG2 = (8, 49, 40)
GOLD = (214, 184, 120)
PALE_GOLD = (239, 221, 179)
CREAM = (246, 240, 225)
MUTED = (191, 190, 169)

def load_font(size, bold=False, serif=True):
    candidates = []
    if os.name == "nt":
        candidates += [
            r"C:\Windows\Fonts\georgiab.ttf" if bold and serif else
            r"C:\Windows\Fonts\georgia.ttf" if serif else
            r"C:\Windows\Fonts\arialbd.ttf" if bold else
            r"C:\Windows\Fonts\arial.ttf"
        ]
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold and serif else
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf" if serif else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf" if bold and serif else
        "/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf" if serif else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    ]
    for path in candidates:
        if path and Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()

def ease(x):
    x = max(0.0, min(1.0, x))
    return x*x*(3-2*x)

def alpha_color(color, alpha):
    return tuple(color) + (int(max(0, min(255, alpha))),)

def centered(draw, y, text, font, fill, anchor="mm", spacing=4):
    draw.text((W/2, y), text, font=font, fill=fill, anchor=anchor, align="center", spacing=spacing)

_gradient_cache = None

def draw_background(t=0):
    global _gradient_cache
    if _gradient_cache is None:
        # Build the emerald gradient once; reuse it for every animation frame.
        _gradient_cache = Image.new("RGB", (W, H))
        gd = ImageDraw.Draw(_gradient_cache)
        for y in range(H):
            f = y / H
            c = tuple(int(BG[i]*(1-f) + BG2[i]*f) for i in range(3))
            gd.line((0, y, W, y), fill=c)
    im = _gradient_cache.copy()
    # Very restrained moving light haze.
    haze = Image.new("RGBA", (W, H), (0,0,0,0))
    hd = ImageDraw.Draw(haze)
    cx = W * (0.25 + 0.5 * ((math.sin(t*0.35)+1)/2))
    hd.ellipse((cx-170, 150, cx+170, 490), fill=(205, 177, 112, 13))
    haze = haze.filter(ImageFilter.GaussianBlur(95))
    im = Image.alpha_composite(im.convert("RGBA"), haze)
    return im

def draw_frame(data, t, duration=12, scale=1):
    im = draw_background(t)
    d = ImageDraw.Draw(im, "RGBA")
    # Minimal double-line frame and corner accents.
    margin = 27
    a = int(180 * ease(t/1.3))
    d.rounded_rectangle((margin, margin, W-margin, H-margin), radius=12,
                        outline=alpha_color(GOLD, a), width=1)
    d.rounded_rectangle((margin+8, margin+8, W-margin-8, H-margin-8), radius=9,
                        outline=alpha_color(GOLD, int(a*0.42)), width=1)
    # Small geometric corner marks.
    for x in (margin+18, W-margin-18):
        for y in (margin+18, H-margin-18):
            d.ellipse((x-2, y-2, x+2, y+2), fill=alpha_color(PALE_GOLD, a))

    # Fine gold divider lines.
    def line(y, alpha=180, half=74):
        d.line((W/2-half, y, W/2+half, y), fill=alpha_color(GOLD, alpha), width=1)
        d.ellipse((W/2-2, y-2, W/2+2, y+2), fill=alpha_color(PALE_GOLD, alpha))

    # Sequence timing. Text enters with a small upward drift.
    def reveal(start, end):
        return ease((t-start)/(end-start))
    def yshift(start, end):
        return int(18*(1-reveal(start,end)))

    # Opening label
    r = reveal(0.3, 1.5)
    centered(d, 175+yshift(0.3,1.5), "A MILESTONE OF LOVE", load_font(12, True, False),
             alpha_color(PALE_GOLD, int(255*r)))
    line(207, int(180*r), 48)

    # Main title
    r = reveal(1.2, 2.7)
    centered(d, 270+yshift(1.2,2.7), "SILVER", load_font(43, False, True),
             alpha_color(CREAM, int(255*r)))
    centered(d, 322+yshift(1.2,2.7), "JUBILEE", load_font(43, False, True),
             alpha_color(CREAM, int(255*r)))
    line(369, int(190*r), 94)

    # Years
    r = reveal(2.5, 3.6)
    centered(d, 410+yshift(2.5,3.6), "25 YEARS OF LOVE & TOGETHERNESS",
             load_font(10, False, False), alpha_color(PALE_GOLD, int(255*r)))

    # Names
    r = reveal(3.4, 5.0)
    centered(d, 510+yshift(3.4,5.0), data["name1"], load_font(26, False, True),
             alpha_color(CREAM, int(255*r)))
    centered(d, 557+yshift(3.4,5.0), "&", load_font(19, False, True),
             alpha_color(GOLD, int(255*r)))
    centered(d, 604+yshift(3.4,5.0), data["name2"], load_font(26, False, True),
             alpha_color(CREAM, int(255*r)))

    # Invitation line
    r = reveal(5.0, 6.1)
    centered(d, 680+yshift(5.0,6.1), "REQUEST THE PLEASURE OF YOUR COMPANY",
             load_font(10, False, False), alpha_color(MUTED, int(255*r)))

    # Details
    r = reveal(6.0, 7.3)
    centered(d, 738+yshift(6.0,7.3), data["date"].upper(),
             load_font(17, True, False), alpha_color(PALE_GOLD, int(255*r)))
    centered(d, 772+yshift(6.0,7.3), data["time"],
             load_font(13, False, False), alpha_color(CREAM, int(255*r)))
    centered(d, 815+yshift(6.0,7.3), data["venue"].upper(),
             load_font(12, True, False), alpha_color(PALE_GOLD, int(255*r)))

    # Final contact / QR callout appears in final phase.
    r = reveal(7.5, 8.8)
    centered(d, 867+yshift(7.5,8.8), "RSVP  ·  " + data["rsvp"],
             load_font(11, False, False), alpha_color(CREAM, int(255*r)))

    # Gentle moving glint along the top border during the final hold.
    if t > 8.5:
        gx = int(margin + 10 + ((t-8.5)/(duration-8.5))*(W-2*margin-20))
        d.ellipse((gx-3, margin-3, gx+3, margin+3), fill=(255, 235, 185, 190))

    return im.convert("RGB")

def make_qr(url, size=240):
    qr = qrcode.QRCode(box_size=8, border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#062f27", back_color="#f6f0e1").convert("RGB")
    return img.resize((size, size), Image.Resampling.LANCZOS)

def build_maps_url(venue):
    from urllib.parse import quote
    return "https://www.google.com/maps/search/?api=1&query=" + quote(venue + ", Etawah, Uttar Pradesh, India")

def make_static_card(data, qr_img):
    # Static invitation keeps the full typography uncluttered; QR is a separate asset
    # and appears on the final beat of the animated MP4.
    return draw_frame(data, 10.8)

def render_video(data, qr_img, progress=None):
    try:
        import imageio.v2 as imageio
        import imageio_ffmpeg
    except Exception as e:
        raise RuntimeError("Video dependencies are missing. Install imageio and imageio-ffmpeg.") from e

    fps = 15
    duration = 12
    frames = fps * duration
    out = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    out.close()
    writer = imageio.get_writer(out.name, fps=fps, codec="libx264", quality=8,
                                macro_block_size=1, ffmpeg_params=["-pix_fmt", "yuv420p"])
    try:
        for i in range(frames):
            t = i / fps
            fr = draw_frame(data, t, duration)
            # Final beat: switch to a clean directions/RSVP end card with the QR.
            if t >= 9.0:
                overlay = Image.new("RGBA", (W, H), (4, 28, 23, 224))
                od = ImageDraw.Draw(overlay, "RGBA")
                od.rounded_rectangle((72, 635, W-72, 920), radius=14,
                                     outline=alpha_color(GOLD, 210), width=1)
                fr = Image.alpha_composite(fr.convert("RGBA"), overlay)
                fd = ImageDraw.Draw(fr, "RGBA")
                centered(fd, 675, "FIND THE VENUE", load_font(11, True, False),
                         alpha_color(PALE_GOLD, 255))
                q = qr_img.resize((116,116), Image.Resampling.LANCZOS).convert("RGBA")
                fr.alpha_composite(q, (W//2-58, 700))
                centered(fd, 836, "SCAN FOR GOOGLE MAPS DIRECTIONS",
                         load_font(8, False, False), alpha_color(CREAM, 255))
                centered(fd, 875, "RSVP  ·  " + data["rsvp"],
                         load_font(11, False, False), alpha_color(PALE_GOLD, 255))
                fr = fr.convert("RGB")
            fr = fr.resize((1080,1920), Image.Resampling.LANCZOS)
            writer.append_data(__import__("numpy").asarray(fr))
            if progress:
                progress((i+1)/frames)
    finally:
        writer.close()
    return Path(out.name).read_bytes()

# ---------- UI ----------
st.markdown("""
<style>
.stApp { background: #071f1b; color: #f6f0e1; }
h1,h2,h3 { color: #ead6a5 !important; }
div[data-testid="stDownloadButton"] button, div[data-testid="stButton"] button {
  border: 1px solid #cdb47a; background: #0b3b31; color: #f6f0e1; border-radius: 8px;
}
div[data-testid="stDownloadButton"] button:hover, div[data-testid="stButton"] button:hover {
  border-color: #f0dba9; color: white;
}
.small-note { color: #c7c0a9; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

st.title("Silver Jubilee · Invitation Studio")
st.caption("Minimal Emerald Luxury  |  1080 × 1920 · Instagram Story / WhatsApp")

with st.sidebar:
    st.header("Invitation details")
    name1 = st.text_input("First name", "Mr. Sharad Prabhat")
    name2 = st.text_input("Second name", "Mrs. Shilpi Arya")
    event_date = st.text_input("Date", "01 December 2026")
    event_time = st.text_input("Time", "7:00 PM onwards")
    venue = st.text_input("Venue", "Hotel Jagvi Banquets & Restaurant")
    rsvp = st.text_input("Family RSVP", "9410851292")
    st.divider()
    st.caption("The QR code opens a Google Maps search for the venue. Verify the destination pin before sharing.")

data = {"name1": name1.strip(), "name2": name2.strip(), "date": event_date.strip(),
        "time": event_time.strip(), "venue": venue.strip(), "rsvp": rsvp.strip()}
maps_url = build_maps_url(data["venue"])
qr_img = make_qr(maps_url)

left, right = st.columns([1.05, 0.95], gap="large")
with left:
    st.subheader("Live design preview")
    preview = draw_frame(data, 10.8)
    st.image(preview.resize((432,768)), use_container_width=True)
    st.markdown('<p class="small-note">Minimal layout: deep emerald, champagne-gold rules, restrained motion and serif typography.</p>', unsafe_allow_html=True)

with right:
    st.subheader("Venue QR code")
    st.image(qr_img, width=190)
    st.link_button("Test Google Maps destination", maps_url)
    qr_buffer = io.BytesIO()
    qr_img.save(qr_buffer, format="PNG")
    st.download_button("Download venue QR code", qr_buffer.getvalue(),
                       file_name="hotel_jagvi_google_maps_qr.png", mime="image/png")
    st.write("**RSVP:**", data["rsvp"])
    st.write("**Canvas:** 1080 × 1920")
    st.write("**Video duration:** 12 seconds")
    st.write("**Motion:** Fade + upward reveal + subtle moving glint")

st.divider()
st.subheader("Generate invitation files")
st.write("Create the MP4 animation and matching PNG. Rendering may take a little time on a low-memory computer.")

if "video_bytes" not in st.session_state:
    st.session_state.video_bytes = None
if "png_bytes" not in st.session_state:
    st.session_state.png_bytes = None

if st.button("Generate animated invitation", type="primary", use_container_width=True):
    if not all([data["name1"], data["name2"], data["date"], data["time"], data["venue"], data["rsvp"]]):
        st.error("Complete every field before generating.")
    else:
        bar = st.progress(0)
        status = st.empty()
        try:
            status.info("Rendering 12-second MP4…")
            st.session_state.video_bytes = render_video(data, qr_img, progress=bar.progress)
            status.success("Animation rendered.")
            png = make_static_card(data, qr_img)
            buf = io.BytesIO()
            png.resize((1080,1920), Image.Resampling.LANCZOS).save(buf, format="PNG", optimize=True)
            st.session_state.png_bytes = buf.getvalue()
        except Exception as e:
            status.error(str(e))
            st.info("You can still download the static preview below. Check the requirements installation if MP4 rendering fails.")

if st.session_state.png_bytes:
    st.download_button("Download invitation PNG", st.session_state.png_bytes,
                       file_name="silver_jubilee_invitation.png", mime="image/png",
                       use_container_width=True)
if st.session_state.video_bytes:
    st.download_button("Download animated MP4", st.session_state.video_bytes,
                       file_name="silver_jubilee_animated_invitation.mp4", mime="video/mp4",
                       use_container_width=True)

st.divider()
st.caption("Before sending: verify the date, venue spelling, family RSVP number, and the exact Google Maps pin.")
