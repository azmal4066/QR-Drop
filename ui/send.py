import base64, io, json, re, zipfile
from urllib.parse import quote, urlencode
import streamlit as st
from core.qr import EYES, FILLS, SHAPES, THEMES, make_qr, read_qr
from core.store import save, secret, store

MAX_MB = 500


def design():
    with st.expander("QR design", icon="🎨"):
        look, colour, centre = st.tabs(["Shape", "Colour", "Logo & frame"])
        with look:
            shape = st.pills("Dots", list(SHAPES), default="Rounded") or "Rounded"
            eyes = st.pills("Corner eyes", list(EYES), default="Rounded") or "Rounded"
            size = st.slider("Size (print-ku perusa vainga)", 6, 24, 12)
            border = st.slider("Border", 2, 8, 4)
        with colour:
            theme = st.pills("Theme", list(THEMES), default="🟩 Teal") or "🟩 Teal"
            c1, c2, eye = THEMES[theme]
            if st.toggle("En sontha colours"):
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


def show_qr(text, d, caption):
    png = make_qr(text, d)
    b64 = base64.b64encode(png).decode()
    st.markdown(f'<div class="ticket"><img alt="QR" src="data:image/png;base64,{b64}">'
                f'<div class="cut"></div><b>{caption}</b></div>', unsafe_allow_html=True)
    if read_qr(io.BytesIO(png)) != text:
        st.warning("Indha design sila scanner-la padikkaama pogalaam. Phone-la test pannunga, "
                   "illa Classic shape, dark color try pannunga.")
    st.download_button("QR image download", png, "qrdrop.png", "image/png")


TYPES = {"📷 Photo": ("Photo upload pannunga", ["png", "jpg", "jpeg", "gif", "webp", "heic"]),
         "🎬 Video": ("Video upload pannunga", ["mp4", "mov", "webm", "mkv", "avi"]),
         "📁 Files": ("Endha file venaalum upload pannunga (music, PDF, document)", None)}


def drop_files(kind):
    title, types = TYPES[kind]
    st.subheader(f"1. {title}")
    files = st.file_uploader(title, type=types, accept_multiple_files=True,
                             key=f"up_{kind}", label_visibility="collapsed", max_upload_size=MAX_MB)
    st.subheader("2. Password, time (optional)")
    a, b = st.columns(2)
    password = a.text_input("Password", type="password")
    hours = b.selectbox("Valid time", [1, 6, 24, 72, 168], 2,
                        format_func=lambda h: f"{h} hr" if h < 24 else f"{h // 24} day")
    d = design()
    st.subheader("3. Unga QR")
    if not files:
        st.info("Mela upload pannina udane QR inga varum.")
        return
    if sum(f.size for f in files) > MAX_MB * 1024 * 1024:
        st.error(f"Total {MAX_MB} MB-ku keezha irukanum.")
        return
    sig = ([f.file_id for f in files], password, hours)
    made = st.session_state.get("made")
    if not made or made[0] != sig:
        with st.spinner("QR ready aagudhu..."):
            if len(files) == 1:
                name, data = files[0].name, files[0].getvalue()
            else:
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    for i, f in enumerate(files, 1):
                        z.writestr(f"{i}_{f.name}", f.getvalue())
                name, data = "qrdrop-files.zip", buf.getvalue()
            drop_id = save(name, data, password, hours)
            if made:  # remove the replaced upload
                old, parts = made[1], made[3]
                store.delete(*[f"{old}.{i}.bin" for i in range(parts)], f"{old}.json")
            parts = json.loads(store.get(f"{drop_id}.json"))["parts"]
            base = secret("APP_URL").rstrip("/")
            link = f"{base}/?id={drop_id}" if base else drop_id
            made = st.session_state.made = (sig, drop_id, link, parts)
    show_qr(made[2], d, "Scan panni file edunga")
    st.code(made[2], language=None)


def esc(v):
    return re.sub(r'([\\;,:"])', r"\\\1", v)


def send_tab():
    kind = st.pills("Enna anuppanum?", [*TYPES, "Text / Link", "WiFi", "Contact", "UPI payment"],
                    default="📷 Photo") or "📷 Photo"
    if kind in TYPES:
        drop_files(kind)
        return
    d = design()
    text = ""
    if kind == "Text / Link":
        text = st.text_area("Text illa link", max_chars=800)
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
        amount = st.number_input("Amount (0 = payer type pannuvaanga)", 0.0, step=10.0)
        if upi and name:
            q = {"pa": upi, "pn": name, "cu": "INR"}
            if amount:
                q["am"] = f"{amount:.2f}"
            text = "upi://pay?" + urlencode(q, quote_via=quote, safe="@")
    if text:
        show_qr(text, d, kind)
