import json, time
from pathlib import Path
import streamlit as st
from cryptography.exceptions import InvalidTag
from core.qr import extract_id, read_qr
from core.store import open_drop, store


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


