import csv, hmac, io, json, time, zipfile
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote
import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageOps
from core.qr import make_qr
from core.store import remove_drop, save, secret, store

IST = timezone(timedelta(hours=5, minutes=30))
LINKS = "links-page.qrl"


def T(en, ta):
    return ta if st.session_state.get("lang") == "தமிழ்" else en


def remember(label, link):
    items = st.session_state.setdefault("recent", [])
    if link not in [x[1] for x in items]:
        items.insert(0, (label, link))


def recent():
    if st.session_state.get("recent"):
        with st.expander(T("Recent QRs", "சமீபத்திய QR-கள்")):
            for label, link in st.session_state.recent[:10]:
                st.caption(label)
                st.code(link, language=None)


def prepare(name, data, strip, compress):
    """Re-save a photo without EXIF/GPS, optionally smaller."""
    fmt = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "webp": "WEBP"}.get(name.rsplit(".", 1)[-1].lower())
    if not fmt or not (strip or compress):
        return data
    try:
        img = Image.open(io.BytesIO(data))
        if getattr(img, "is_animated", False):
            return data
        icc = img.info.get("icc_profile")
        img = ImageOps.exif_transpose(img)
        if compress:
            img.thumbnail((1920, 1920))
        img.info.pop("exif", None)
        img.info.pop("xmp", None)
        out = io.BytesIO()
        img.save(out, format=fmt, quality=80 if compress else 95, icc_profile=icc, exif=b"")
        return out.getvalue()
    except Exception:
        st.warning(f"{name}: could not process, sending the original (location data kept).")
        return data


def expiry_input(box, fmt):
    """Returns (signature key, label, hours)."""
    choice = box.selectbox("Valid time", [1 / 6, 1, 6, 24, 72, 168, "custom"], 3,
                           format_func=lambda h: "Custom" if h == "custom" else fmt(h))
    if choice != "custom":
        return choice, fmt(choice), choice
    a, b = st.columns(2)
    day = a.date_input("Expiry date", date.today() + timedelta(1), min_value=date.today(),
                       max_value=date.today() + timedelta(30))
    clock = b.time_input("Expiry time (IST)", datetime.strptime("18:00", "%H:%M").time())
    end = datetime.combine(day, clock, IST)
    hours = (end - datetime.now(IST)).total_seconds() / 3600
    return end.isoformat(), f"till {end:%d %b %H:%M}", hours


def poster(png):
    title = st.text_input("Poster title (English)", "SCAN ME", max_chars=30)
    page = Image.new("RGB", (1240, 1754), "white")
    draw = ImageDraw.Draw(page)
    draw.text((620, 220), title, font=ImageFont.load_default(size=70), fill="black", anchor="mm")
    qr = Image.open(io.BytesIO(png)).convert("RGB")
    scale = 1000 / max(qr.size)
    qr = qr.resize((round(qr.width * scale), round(qr.height * scale)), Image.Resampling.NEAREST)
    page.paste(qr, ((1240 - qr.width) // 2, 400))
    out = io.BytesIO()
    page.save(out, format="PDF", resolution=150)
    st.download_button("Poster PDF (A4)", out.getvalue(), "qr-poster.pdf", "application/pdf")


def location_text():
    place = st.text_input("Place name, address or lat,long")
    return f"https://www.google.com/maps/search/?api=1&query={quote(place)}" if place else ""


def event_text():
    title, place = st.text_input("Event name"), st.text_input("Venue")
    a, b = st.columns(2)
    day = a.date_input("Date")
    start = b.time_input("Start time")
    mins = st.number_input("Duration (minutes)", 15, 1440, 60, step=15)
    if not title:
        return ""
    s = datetime.combine(day, start)
    e = s + timedelta(minutes=int(mins))
    esc = lambda v: v.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
    return ("BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VEVENT\n"
            f"SUMMARY:{esc(title)}\nLOCATION:{esc(place)}\n"
            f"DTSTART:{s:%Y%m%dT%H%M%S}\nDTEND:{e:%Y%m%dT%H%M%S}\nEND:VEVENT\nEND:VCALENDAR")


def link_page(d, make_link, show_qr):
    title = st.text_input("Page title", max_chars=40)
    raw = st.text_area("One link per line:  Name | https://...", max_chars=2000)
    days = st.selectbox("Valid for (days)", [7, 30, 365], 1)
    links = []
    for line in raw.splitlines():
        name, _, url = line.rpartition("|")
        if url.strip().startswith(("http://", "https://", "mailto:")):
            links.append((name.strip() or url.strip(), url.strip()))
    if st.button("Create link page") and links:
        body = json.dumps({"title": title, "links": links}).encode()
        st.session_state.page = make_link(save(LINKS, body, "", days * 24, 1))
        remember(title or "Link page", st.session_state.page)
    if "page" in st.session_state:
        show_qr(st.session_state.page, d, "Link page")
        st.code(st.session_state.page, language=None)


def bulk(d):
    up = st.file_uploader("CSV with columns: name,text (max 100 rows)", type=["csv"])
    if not up or not st.button("Make all QRs"):
        return
    rows = list(csv.DictReader(io.StringIO(up.getvalue().decode("utf-8-sig", "replace"))))
    if not rows or not {"name", "text"} <= set(rows[0]):
        st.error("The CSV needs the headers name,text")
        return
    out, made = io.BytesIO(), 0
    with zipfile.ZipFile(out, "w") as z:
        for i, row in enumerate(rows[:100], 1):
            if not row["text"]:
                continue
            clean = "".join(c for c in (row["name"] or "") if c.isalnum() or c in " -_")[:40]
            try:
                z.writestr(f"{i}_{clean or 'qr'}.png", make_qr(row["text"], d))
                made += 1
            except Exception:
                st.warning(f"Row {i}: text too long, skipped.")
    st.success(f"{made} QR codes ready" + (" (first 100 rows only)" if len(rows) > 100 else ""))
    st.download_button("Download ZIP", out.getvalue(), "qr-bulk.zip", "application/zip")


def admin():
    password = secret("ADMIN_PASSWORD")
    if not password:
        return
    with st.expander("Admin"):
        typed = st.text_input("Admin password", type="password")
        if not hmac.compare_digest(typed.encode(), str(password).encode()):
            return
        sizes = store.sizes()
        st.write(f"Storage: {sum(sizes.values()) / 1048576:.1f} MB")
        for name in [n for n in sizes if n.endswith(".json")]:
            try:
                meta = json.loads(store.get(name))
            except Exception:
                continue
            drop_id = name[:-5]
            mb = sum(v for k, v in sizes.items() if k.startswith(drop_id)) / 1048576
            st.caption(f"{drop_id[:8]} · {mb:.2f} MB · {meta['left']} left · "
                       f"{max(0, meta['expires'] - time.time()) / 3600:.1f} h")
            st.button("Delete", key=f"adm_{drop_id}", on_click=remove_drop, args=(drop_id, meta["parts"]))
