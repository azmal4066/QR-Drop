import base64, io, json, os, re, secrets, time, zipfile
from pathlib import Path
from urllib.parse import parse_qs, quote, urlencode, urlparse

import cv2
import numpy as np
import qrcode
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles import colormasks as cm
from qrcode.image.styles import moduledrawers as md
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAX_MB = 500
PART = 40 * 1024 * 1024  # Supabase free: 50 MB per object
ID_RE = re.compile(r"^[A-Za-z0-9_-]{22}$")

st.set_page_config(page_title="QR Drop", page_icon="🎟️", layout="centered")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;600;800&display=swap');
.stApp{background:radial-gradient(circle at 90% 0%,#4b2a86 0,transparent 45%),#141845;}
html,body,.stApp,button,input{font-family:'Bricolage Grotesque',sans-serif;}
.hero{display:flex;gap:18px;align-items:center;margin-bottom:8px}
.hero h1{font-size:clamp(2.2rem,8vw,3.6rem);font-weight:800;line-height:1;margin:0;color:#FFFDF5}
.hero p{color:#c9ccf5;margin:6px 0 0}
.stButton button,.stDownloadButton button{width:100%;border:0;border-radius:40px;font-weight:800;
 background:linear-gradient(90deg,#FFB627,#FF4F81);color:#141845;padding:.7rem}
[data-testid="stFileUploaderDropzone"]{border:2px dashed #FFB627;border-radius:18px}
.ticket{background:#FFFDF5;color:#141845;border-radius:22px;padding:22px;text-align:center;
 max-width:340px;margin:18px auto;border-top:10px solid #FF4F81}
.ticket img{width:100%}
.ticket .cut{border-top:3px dashed #141845;margin:10px 0;opacity:.35}
[data-baseweb="tab-list"]{background:#22275f;border-radius:40px;padding:5px}
[data-baseweb="tab"]{flex:1;justify-content:center;border-radius:40px}
[data-baseweb="tab"][aria-selected="true"]{background:#FFFDF5;color:#141845}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none}
[data-testid="stExpander"]{background:#22275f99;border-radius:18px}
</style>
<div class="hero">
<svg width="72" height="72" viewBox="0 0 72 72" aria-hidden="true">
<rect width="72" height="72" rx="18" fill="#FFB627"/>
<path d="M14 14h18v18H14zM40 14h18v18H40zM14 40h18v18H14z" fill="none" stroke="#141845" stroke-width="6"/>
<path d="M40 40h8v8h-8zM50 50h8v8h-8z" fill="#FF4F81"/></svg>
<div><h1>QR Drop</h1><p>File podunga, QR eduthu friend-ku anuppunga.</p></div></div>
""", unsafe_allow_html=True)


def secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


class Store:
    """Supabase Storage if configured, else local folder (testing only)."""
    def __init__(self):
        self.bucket = None
        url, key = secret("SUPABASE_URL"), secret("SUPABASE_KEY")
        if url and key:
            from supabase import create_client
            self.bucket = create_client(url, key).storage.from_("qrdrop")
        else:
            self.dir = Path("drops")
            self.dir.mkdir(exist_ok=True)

    def put(self, name, data):
        if self.bucket:
            self.bucket.upload(name, data, {"content-type": "application/octet-stream"})
        else:
            (self.dir / name).write_bytes(data)

    def get(self, name):
        return self.bucket.download(name) if self.bucket else (self.dir / name).read_bytes()

    def delete(self, *names):
        if self.bucket:
            self.bucket.remove(list(names))
        else:
            for n in names:
                (self.dir / n).unlink(missing_ok=True)


@st.cache_resource
def get_store():
    return Store()


store = get_store()


def derive(password, salt):
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600_000)
    return AESGCM(kdf.derive(password.encode()))


def save(name, data, password, hours):
    drop_id = secrets.token_urlsafe(16)
    head = json.dumps({"name": name}).encode()
    blob = len(head).to_bytes(4, "big") + head + data
    meta = {"expires": time.time() + hours * 3600, "locked": bool(password)}
    if password:
        salt, nonce = os.urandom(16), os.urandom(12)
        blob = derive(password, salt).encrypt(nonce, blob, None)
        meta.update(salt=base64.b64encode(salt).decode(), nonce=base64.b64encode(nonce).decode())
    meta["parts"] = (len(blob) + PART - 1) // PART
    for i in range(meta["parts"]):
        store.put(f"{drop_id}.{i}.bin", blob[i * PART:(i + 1) * PART])
    store.put(f"{drop_id}.json", json.dumps(meta).encode())
    return drop_id


def open_drop(meta, blob, password):
    if meta["locked"]:
        key = derive(password, base64.b64decode(meta["salt"]))
        blob = key.decrypt(base64.b64decode(meta["nonce"]), blob, None)
    n = int.from_bytes(blob[:4], "big")
    return json.loads(blob[4:4 + n])["name"], blob[4 + n:]


SHAPES = {"Rounded": md.RoundedModuleDrawer, "Classic": md.SquareModuleDrawer,
          "Dots": md.CircleModuleDrawer, "Gapped": md.GappedSquareModuleDrawer,
          "Vertical bars": md.VerticalBarsDrawer, "Horizontal bars": md.HorizontalBarsDrawer}
THEMES = {"Indigo": ("#141845", "#4B2A86"), "Black": ("#000000", "#000000"),
          "Sunset": ("#8A1C5C", "#B23A00"), "Ocean": ("#003B73", "#006D6F"),
          "Forest": ("#0B3D20", "#3F5F00"), "Custom": None}
FILLS = ["Solid", "Radial", "Left-right", "Top-bottom"]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def design():
    with st.expander("QR design settings"):
        a, b = st.columns(2)
        shape = a.selectbox("Shape", list(SHAPES))
        theme = b.selectbox("Color theme", list(THEMES))
        if theme == "Custom":
            c1, c2 = a.color_picker("Color 1", "#141845"), b.color_picker("Color 2", "#FF4F81")
        else:
            c1, c2 = THEMES[theme]
        fill = a.selectbox("Fill", FILLS, index=1)
        bg = b.color_picker("Background", "#FFFFFF")
        size = a.slider("Size", 6, 20, 10)
        border = b.slider("Border", 2, 8, 4)
        label = st.text_input("Center text (optional)", max_chars=8)
        logo = st.file_uploader("Center logo (optional)", type=["png", "jpg", "jpeg"], key="logo")
    return dict(shape=shape, c1=c1, c2=c2, fill=fill, bg=bg, size=size, border=border, label=label, logo=logo)


def make_qr(text, d):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,
                       box_size=d["size"], border=d["border"])
    qr.add_data(text)
    qr.make(fit=True)
    bg, c1, c2 = rgb(d["bg"]), rgb(d["c1"]), rgb(d["c2"])
    mask = {"Solid": lambda: cm.SolidFillColorMask(bg, c1),
            "Radial": lambda: cm.RadialGradiantColorMask(bg, c1, c2),
            "Left-right": lambda: cm.HorizontalGradiantColorMask(bg, c1, c2),
            "Top-bottom": lambda: cm.VerticalGradiantColorMask(bg, c1, c2)}[d["fill"]]()
    img = qr.make_image(image_factory=StyledPilImage, module_drawer=SHAPES[d["shape"]](),
                        color_mask=mask).get_image().convert("RGB")
    box = img.width // 5
    badge = None
    if d["logo"]:
        badge = Image.open(io.BytesIO(d["logo"].getvalue())).convert("RGBA")
        badge.thumbnail((box, box))
    elif d["label"]:
        font = ImageFont.load_default(size=box // 3)
        l, t, r, bt = font.getbbox(d["label"])
        badge = Image.new("RGBA", (min(r - l + 16, img.width // 3), bt - t + 16), bg + (255,))
        ImageDraw.Draw(badge).text((8 - l, 8 - t), d["label"], font=font, fill=c1)
    if badge:
        img.paste(badge, ((img.width - badge.width) // 2, (img.height - badge.height) // 2), badge)
    out = io.BytesIO()
    img.save(out, format="PNG")
    return out.getvalue()


def read_qr(file):
    img = cv2.imdecode(np.frombuffer(file.getvalue(), np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return ""
    img = cv2.copyMakeBorder(img, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    return cv2.QRCodeDetector().detectAndDecode(img)[0]


def extract_id(text):
    text = text.strip()
    found = parse_qs(urlparse(text).query).get("id", [text])[0]
    return found if ID_RE.match(found) else None


def show_qr(text, d, caption):
    png = make_qr(text, d)
    b64 = base64.b64encode(png).decode()
    st.markdown(f'<div class="ticket"><img alt="QR" src="data:image/png;base64,{b64}">'
                f'<div class="cut"></div><b>{caption}</b></div>', unsafe_allow_html=True)
    if read_qr(io.BytesIO(png)) != text:
        st.warning("Indha design sila scanner-la padikkaama pogalaam. Phone-la test pannunga, "
                   "illa Classic shape, dark color try pannunga.")
    st.download_button("QR image download", png, "qrdrop.png", "image/png")


def drop_files(d):
    a, b = st.columns(2)
    password = a.text_input("Password (optional)", type="password")
    hours = b.selectbox("Valid time", [1, 6, 24, 72, 168], 2,
                        format_func=lambda h: f"{h} hr" if h < 24 else f"{h // 24} day")
    st.caption("Password venum na file podurathuku munnadi type pannunga.")
    files = st.file_uploader("Photo, video, music, document", accept_multiple_files=True)
    if not files:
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
    kind = st.selectbox("QR type", ["Files", "Text / Link", "WiFi", "Contact", "UPI payment"])
    d = design()
    if kind == "Files":
        drop_files(d)
        return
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


def burn(drop_id, parts, name, data):
    store.delete(*[f"{drop_id}.{i}.bin" for i in range(parts)], f"{drop_id}.json")
    st.session_state.done = (drop_id, name, data)
    st.session_state.pop("got", None)


def receive(drop_id):
    done = st.session_state.get("done")
    if done and done[0] == drop_id:
        st.success("Download aayiduchu. File server-la irundhu delete panniyachu.")
        st.download_button("Thirumba download", done[2], done[1])
        return
    try:
        meta = json.loads(store.get(f"{drop_id}.json"))
        if time.time() > meta["expires"]:
            store.delete(*[f"{drop_id}.{i}.bin" for i in range(meta["parts"])], f"{drop_id}.json")
            st.error("Indha QR expire aayiduchu. Friend kitta pudhusa kelunga.")
            return
    except Exception:
        st.error("File kedaikkala. QR sariya nu check pannunga.")
        return
    password = ""
    if meta["locked"]:
        password = st.text_input("Password", type="password", key=f"pw_{drop_id}")
        if not password:
            st.info("Indha file lock-la irukku. Password type panni Enter pannunga.")
            return
    cache = st.session_state.get("got")
    if not cache or cache[0] != (drop_id, password):
        try:
            with st.spinner("File varudhu..."):
                cache = ((drop_id, password), open_drop(meta, b"".join(store.get(f"{drop_id}.{i}.bin") for i in range(meta["parts"])), password))
            st.session_state.got = cache
        except InvalidTag:
            st.error("Password thappu. Thirumba try pannunga.")
            return
    name, data = cache[1]
    st.success("File ready!")
    st.text(f"{name} ({len(data) / 1048576:.2f} MB)")
    ext = Path(name).suffix.lower()
    if ext in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
        st.image(data)
    elif ext in (".mp4", ".webm", ".mov"):
        st.video(data)
    elif ext in (".mp3", ".wav", ".ogg", ".m4a"):
        st.audio(data, format={".mp3": "audio/mpeg", ".m4a": "audio/mp4"}.get(ext, f"audio/{ext[1:]}"))
    st.caption("Download pannina udane indha file server-la irundhu delete aagum.")
    st.download_button("Download", data, name, on_click=burn, args=(drop_id, meta["parts"], name, data))


def receive_tab():
    how = st.radio("QR epdi kudupeenga?", ["Upload", "Camera scan", "Link / code"], horizontal=True)
    text = ""
    if how == "Link / code":
        text = st.text_input("Link or code")
    else:
        img = (st.camera_input("QR-a camera-la kaatunga") if how == "Camera scan"
               else st.file_uploader("QR image", type=["png", "jpg", "jpeg"], key="qrimg"))
        if img:
            text = read_qr(img)
            if not text:
                st.warning("QR padikka mudiyala. Clear-a, pakkathula vachu try pannunga.")
    if text:
        drop_id = extract_id(text)
        if drop_id:
            receive(drop_id)
        else:
            st.code(text, language=None)


if not store.bucket:
    st.warning("Test mode: Supabase set pannala, so app restart aana files poyidum.")

linked = st.query_params.get("id")
if linked:
    drop_id = extract_id(linked)
    if drop_id:
        receive(drop_id)
    else:
        st.error("Link sariya illa.")
    if st.button("Naanum file anuppanum"):
        st.query_params.clear()
        st.rerun()
else:
    send, get = st.tabs(["Anuppu", "Vaangu"])
    with send:
        send_tab()
    with get:
        receive_tab()
