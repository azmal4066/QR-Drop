import base64, html, io, json, re, zipfile
from urllib.parse import quote, urlencode
import streamlit as st
from core.qr import EYES, FILLS, SHAPES, THEMES, make_qr, read_qr
from core.store import remove_drop, save, secret, store

from ui import extras as x

MAX_MB = 500


def design():
    with st.expander("QR design", icon="🎨"):
        look, colour, centre = st.tabs(["Shape", "Colour", "Logo & frame"])
        with look:
            shape = st.pills("Dots", list(SHAPES), default="Rounded") or "Rounded"
            eyes = st.pills("Corner eyes", list(EYES), default="Rounded") or "Rounded"
            size = st.slider("Size (go bigger for printing)", 6, 24, 12)
            border = st.slider("Border", 2, 8, 4)
        with colour:
            theme = st.pills("Theme", list(THEMES), default="🟩 Teal") or "🟩 Teal"
            c1, c2, eye = THEMES[theme]
            if st.toggle("Custom colours"):
                a, b, c = st.columns(3)
                c1, c2 = a.color_picker("Color 1", c1), b.color_picker("Color 2", c2)
                eye = c.color_picker("Eyes", eye)
            fill = st.selectbox("Fill", list(FILLS), index=1)
            bg = st.color_picker("Background", "#FFFFFF")
        with centre:
            label = st.text_input("Center text (optional)", max_chars=8)
            logo = st.file_uploader("Center logo (optional)", type=["png", "jpg", "jpeg"], key="logo")
            frame = st.text_input("Frame caption (optional, English)", max_chars=24, placeholder="SCAN ME")
    return dict(shape=shape, eyes=eyes, c1=c1, c2=c2, eye=eye, fill=fill, bg=bg, size=size,
                border=border, label=label, logo=logo, frame=frame)


def show_qr(text, d, caption, revoke=None):
    png = make_qr(text, d)
    b64 = base64.b64encode(png).decode()
    st.markdown(f'<div class="ticket"><img alt="QR" src="data:image/png;base64,{b64}">'
                f'<div class="cut"></div><b>{caption}</b></div>', unsafe_allow_html=True)
    if read_qr(io.BytesIO(png)) != text:
        st.warning("Some scanners may not read this design. Test it on your phone, "
                   "or try the Classic shape with a dark colour.")
    if revoke:
        a, b = st.columns(2)
        a.download_button("⬇ Download QR", png, "qrdrop.png", "image/png", width="stretch")
        b.button("🚫 Revoke", on_click=cancel, args=revoke, key=f"del_{revoke[2]}", width="stretch")
    else:
        st.download_button("QR image download", png, "qrdrop.png", "image/png")
    with st.popover("Poster"):
        x.poster(png)
    return png


TYPES = {"📷 Photo": ("Upload photos", ["png", "jpg", "jpeg", "gif", "webp", "heic"]),
         "🎬 Video": ("Upload videos", ["mp4", "mov", "webm", "mkv", "avi"]),
         "📁 Files": ("Upload any file (music, PDF, document)", None)}


def make_link(drop_id):
    base = secret("APP_URL").rstrip("/")
    return f"{base}/?id={drop_id}" if base else drop_id


def cancel(drop_id, parts, key):
    remove_drop(drop_id, parts)
    sig = st.session_state[key][0]
    st.session_state[key] = (sig, None, None, 0)


def share_row(link, png):
    st.subheader("Share with")
    url, msg = quote(link, safe=""), quote(f"Get your file here: {link}", safe="")
    apps = [("🟢 WhatsApp", f"https://wa.me/?text={msg}"),
            ("✈️ Telegram", f"https://t.me/share/url?url={url}"),
            ("📸 Instagram", "https://www.instagram.com/direct/inbox/"),
            ("✉️ Email", f"mailto:?subject=A%20file%20for%20you&body={msg}"),
            ("💬 SMS", f"sms:?body={msg}"),
            ("✖ X", f"https://twitter.com/intent/tweet?text={msg}")]
    cols = st.columns(3)
    for i, (label, target) in enumerate(apps):
        cols[i % 3].link_button(label, target, width="stretch")
    st.caption("Instagram: copy the link above, then paste it in the chat.")
    native_share(link, png)


def native_share(link, png):
    """Phone share sheet with the QR image (any installed app)."""
    st.iframe("""<button id="b" style="width:100%;padding:13px;border:0;border-radius:30px;
font:800 15px sans-serif;background:#C6FF3D;color:#0A0B24">📲 Share QR image to any app</button>
<script>
const b = document.getElementById("b"), link = LINK;
const raw = Uint8Array.from(atob("PNG"), c => c.charCodeAt(0));
const file = new File([raw], "qrdrop.png", {type: "image/png"});
b.onclick = async () => {
  try { await navigator.share({files: [file], text: link}); }
  catch (e) { if (e.name !== "AbortError") b.textContent = "Not supported here: use the buttons above"; }
};
</script>""".replace("LINK", json.dumps(link)).replace('"PNG"', json.dumps(base64.b64encode(png).decode())),
              height=60)


def share(key, d, caption="Scan to get it"):
    _, drop_id, link, parts = st.session_state[key]
    if not drop_id:
        st.info("QR revoked. The file has been deleted from the server.")
        return
    png = show_qr(link, d, caption, (drop_id, parts, key))
    st.code(link, language=None)
    if link.startswith("http"):
        share_row(link, png)


def parts_of(drop_id):
    return json.loads(store.get(f"{drop_id}.json"))["parts"]


def secret_message():
    text = st.text_area("Secret message", max_chars=5000)
    password = st.text_input("Password (optional)", type="password")
    d = design()
    if st.button("Create secret QR") and text:
        drop_id = save("secret-message.qrs", text.encode(), password, 24)
        st.session_state.msg = (None, drop_id, make_link(drop_id), parts_of(drop_id))
        x.remember("Secret message", make_link(drop_id))
    if "msg" in st.session_state:
        share("msg", d)


def steps(ph, now):
    ph.markdown('<div class="steps">' + "".join(
        f'<span class="{"on" if i <= now else ""}">{t}</span>'
        for i, t in enumerate(["Upload", "Protect", "Share"])) + "</div>", unsafe_allow_html=True)


def expiry(h):
    return "10 min" if h < 1 else f"{h} hr" if h < 24 else f"{h // 24} day"


def drop_files(kind):
    title, types = TYPES[kind]
    bar = st.empty()
    steps(bar, 0)
    st.subheader(f"1. {x.T(title, 'கோப்பைத் தேர்ந்தெடுக்கவும்')}")
    files = st.file_uploader(title, type=types, accept_multiple_files=True,
                             key=f"up_{kind}", label_visibility="collapsed", max_upload_size=MAX_MB)
    st.subheader(x.T("2. Password and expiry (optional)", "2. கடவுச்சொல், காலாவதி (விருப்பம்)"))
    a, b = st.columns(2)
    password = a.text_input("Password", type="password")
    when, until, hours = x.expiry_input(b, expiry)
    limit = st.select_slider("How many downloads allowed?", [1, 2, 5, 10, 25, 50], 1)
    note = st.text_input("Message to your friend (optional)", max_chars=200)
    zip_name = st.text_input("ZIP name (optional, for several files)", max_chars=40)
    strip = st.toggle("Remove photo location data (GPS)", True)
    compress = st.toggle("Compress photos")
    d = design()
    st.subheader(x.T("3. Your QR", "3. உங்கள் QR"))
    if not files:
        st.info("Your QR appears here as soon as you upload.")
        return
    if sum(f.size for f in files) > MAX_MB * 1024 * 1024:
        st.error(f"Total {MAX_MB} MB or less in total.")
        return
    if hours <= 0:
        st.error("Pick an expiry time in the future.")
        return
    steps(bar, 2)
    sig = ([f.file_id for f in files], password, when, limit, note, zip_name, strip, compress)
    made = st.session_state.get("made")
    if not made or made[0] != sig:
        with st.spinner("Creating your QR..."):
            if len(files) == 1:
                name, data = files[0].name, x.prepare(files[0].name, files[0].getvalue(), strip, compress)
            else:
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    for i, f in enumerate(files, 1):
                        z.writestr(f"{i}_{f.name}", x.prepare(f.name, f.getvalue(), strip, compress))
                clean = "".join(c for c in zip_name if c.isalnum() or c in " -_").strip()
                name, data = f"{clean or 'qrdrop-files'}.zip", buf.getvalue()
                name = "qrdrop-" + name if clean else name
            drop_id = save(name, data, password, hours, limit, note)
            if made and made[1]:  # remove the replaced upload
                old, parts = made[1], made[3]
                store.delete(*[f"{old}.{i}.bin" for i in range(parts)], f"{old}.json")
            st.session_state.made = (sig, drop_id, make_link(drop_id), parts_of(drop_id))
            x.remember(name, make_link(drop_id))
    name = files[0].name if len(files) == 1 else f"{len(files)} files"
    info = (f"{html.escape(name)}<br>{sum(x.size for x in files) / 1048576:.2f} MB · "
            f"{'🔒 locked' if password else '🔓 open'} · {limit} download(s) · valid {until}")
    share("made", d, info)


def esc(v):
    return re.sub(r'([\\;,:"])', r"\\\1", v)


def send_tab():
    kind = st.pills("What do you want to send?", [*TYPES, "🤫 Secret", "Text / Link", "WiFi", "Contact", "UPI payment", "Location", "Event", "Link page", "Bulk QR"],
                    default="📷 Photo") or "📷 Photo"
    if kind in TYPES:
        drop_files(kind)
        return
    if kind == "🤫 Secret":
        secret_message()
        return
    d = design()
    if kind == "Link page":
        x.link_page(d, make_link, show_qr)
        return
    if kind == "Bulk QR":
        x.bulk(d)
        return
    text = ""
    if kind == "Text / Link":
        text = st.text_area("Text or link", max_chars=800)
    elif kind == "Location":
        text = x.location_text()
    elif kind == "Event":
        text = x.event_text()
    elif kind == "WiFi":
        name = st.text_input("WiFi name")
        pw = st.text_input("WiFi password", type="password")
        if name:
            text = f"WIFI:T:{'WPA' if pw else 'nopass'};S:{esc(name)};P:{esc(pw)};;"
    elif kind == "Contact":
        name, phone, mail = st.text_input("Name"), st.text_input("Phone"), st.text_input("Email")
        if name:
            text = f"BEGIN:VCARD\nVERSION:3.0\nFN:{name}\nTEL:{phone}\nEMAIL:{mail}\nEND:VCARD"
    else:
        upi, name = st.text_input("UPI ID"), st.text_input("Payee name")
        amount = st.number_input("Amount (0 = payer enters it)", 0.0, step=10.0)
        if upi and name:
            q = {"pa": upi, "pn": name, "cu": "INR"}
            if amount:
                q["am"] = f"{amount:.2f}"
            text = "upi://pay?" + urlencode(q, quote_via=quote, safe="@")
    if text:
        show_qr(text, d, kind)
