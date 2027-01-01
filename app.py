from pathlib import Path
import streamlit as st
from core.qr import extract_id
from core.store import cleanup, store
from ui.receive import receive, receive_tab
from ui.send import send_tab
from ui.theme import apply_theme

st.set_page_config(page_title="QR Drop", page_icon="🎟️", layout="centered")
apply_theme()


@st.dialog("User manual", width="large")
def manual():
    pdf = (Path(__file__).parent / "manual.pdf").read_bytes()
    st.download_button("⬇ Download PDF", pdf, "QR-Drop-Manual.pdf", "application/pdf", on_click="ignore")
    st.pdf(pdf, height=500)


if st.button("📖 How to use", width="stretch"):
    manual()

try:
    cleanup()
    used = sum(store.sizes().values()) / 1048576
    st.progress(min(used / 1024, 1.0), text=f"Storage: {used:.0f} MB / 1024 MB")
except Exception:
    st.caption("Storage info is unavailable right now.")

if not store.bucket:
    st.warning("Test mode: Supabase is not set up, so files are lost when the app restarts.")

linked = st.query_params.get("id")
if linked:
    drop_id = extract_id(linked)
    if drop_id:
        receive(drop_id)
    else:
        st.error("Invalid link.")
    if st.button("I want to send a file too"):
        st.query_params.clear()
        st.rerun()
else:
    def go(mode):
        st.session_state.mode = mode

    mode = st.session_state.get("mode", "send")
    left, right = st.columns(2)
    left.button("📤 Send", key="go_send", on_click=go, args=("send",), width="stretch")
    right.button("📥 Receive", key="go_get", on_click=go, args=("get",), width="stretch")
    if mode == "send":
        send_tab()
    else:
        receive_tab()
