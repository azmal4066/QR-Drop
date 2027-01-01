import io, json, time, zipfile
from pathlib import Path
import streamlit as st
from PIL import Image, ImageFilter, ImageOps
from cryptography.exceptions import InvalidTag
from core.qr import extract_id, read_qr
from core.store import open_drop, remove_drop, store, use_once


from ui.extras import LINKS

SECRET = "secret-message.qrs"


def to_4k(name, data):
    """Resize a smaller photo so its long side is 3840 px. Other files pass through."""
    fmt = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}.get(Path(name).suffix.lower())
    if not fmt:
        return data
    try:
        img = Image.open(io.BytesIO(data))
        if max(img.size) >= 3840 or getattr(img, "is_animated", False):
            return data
        icc = img.info.get("icc_profile")
        img = ImageOps.exif_transpose(img)
        if img.mode == "P":
            img = img.convert("RGBA")
        scale = 3840 / max(img.size)
        img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
        img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))
        out = io.BytesIO()
        img.save(out, format=fmt, quality=100, subsampling=0, icc_profile=icc)
        return out.getvalue()
    except Exception:
        return data  # unreadable image: give the original


def photos_to_4k(name, data):
    if not (name.startswith("qrdrop-") and name.endswith(".zip")):
        return to_4k(name, data)
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as src, zipfile.ZipFile(out, "w") as dst:
        for item in src.namelist():
            dst.writestr(item, to_4k(item, src.read(item)))
    return out.getvalue()


def downloads(name, data, action="ignore", args=None):
    st.download_button("Download", data, name, on_click=action, args=args, key="all")
    if name.startswith("qrdrop-") and name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for i, item in enumerate(z.namelist()):
                st.download_button(f"⬇ {item}", z.read(item), item, on_click=action,
                                   args=args, key=f"f{i}")


def burn(drop_id, name, data):
    use_once(drop_id)
    st.session_state.done = (drop_id, name, data)
    st.session_state.pop("got", None)


def receive(drop_id):
    done = st.session_state.get("done")
    if done and done[0] == drop_id:
        st.success("Got it! It stays here until you close this page.")
        note = st.session_state.get("note")
        if note and note[0] == drop_id and note[1]:
            st.info(note[1])
        if done[1] == SECRET:
            st.code(done[2].decode(), language=None, wrap_lines=True)
        else:
            name, data = done[1], done[2]
            ext = Path(name).suffix.lower()
            photo = ext in (".png", ".jpg", ".jpeg", ".webp") or name.startswith("qrdrop-")
            if photo and st.toggle("Upscale photos to 4K"):
                data = photos_to_4k(name, data)
            preview(name, data)
            downloads(name, data)
        return
    try:
        meta = json.loads(store.get(f"{drop_id}.json"))
        if time.time() > meta["expires"]:
            remove_drop(drop_id, meta["parts"])
            st.error("This QR has expired. Ask your friend for a new one.")
            return
    except Exception:
        st.error("File not found. Check that the QR is correct.")
        return
    password = ""
    if meta["locked"]:
        password = st.text_input("Password", type="password", key=f"pw_{drop_id}")
        if not password:
            st.info("This file is locked. Type the password and press Enter.")
            return
    cache = st.session_state.get("got")
    if not cache or cache[0] != (drop_id, password):
        try:
            with st.spinner("Fetching your file..."):
                cache = ((drop_id, password), open_drop(meta, b"".join(store.get(f"{drop_id}.{i}.bin") for i in range(meta["parts"])), password))
            st.session_state.got = cache
            st.balloons()
        except InvalidTag:
            st.error("Wrong password. Please try again.")
            return
    name, data, note = cache[1]
    st.session_state.note = (drop_id, note)
    if note:
        st.info(note)
    if name == LINKS:
        page = json.loads(data)
        st.subheader(page["title"] or "Links")
        for label, url in page["links"]:
            st.link_button(label, url, width="stretch")
        return
    if name == SECRET:
        st.info("This can be read only once.")
        st.button("Show message", on_click=burn, args=(drop_id, name, data))
        return
    st.success("File ready!")
    st.text(f"{name} ({len(data) / 1048576:.2f} MB)")
    st.caption(f"Downloads left: {meta.get('left', 1)}. Opening uses one.")
    st.button("Open file", on_click=burn, args=(drop_id, name, data))


def preview(name, data):
    ext = Path(name).suffix.lower()
    if ext in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
        st.image(data)
    elif ext in (".mp4", ".webm", ".mov"):
        st.video(data)
    elif ext in (".mp3", ".wav", ".ogg", ".m4a"):
        st.audio(data, format={".mp3": "audio/mpeg", ".m4a": "audio/mp4"}.get(ext, f"audio/{ext[1:]}"))
    elif ext == ".pdf":
        st.pdf(data)
    elif ext in (".txt", ".md", ".csv", ".py", ".js", ".java", ".c", ".cpp", ".html", ".css", ".json"):
        st.code(data[:20000].decode("utf-8", "replace"), language=None)


def receive_tab():
    how = st.radio("How will you provide the QR?", ["Upload", "Camera scan", "Link / code"], horizontal=True)
    text = ""
    if how == "Link / code":
        text = st.text_input("Link or code")
    else:
        img = (st.camera_input("Show the QR to your camera") if how == "Camera scan"
               else st.file_uploader("QR image", type=["png", "jpg", "jpeg"], key="qrimg"))
        if img:
            text = read_qr(img)
            if not text:
                st.warning("Could not read the QR. Hold it closer and keep it clear.")
    if text:
        drop_id = extract_id(text)
        if drop_id:
            receive(drop_id)
        else:
            st.code(text, language=None)
