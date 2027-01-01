import streamlit as st
from core.qr import extract_id
from core.store import cleanup, secret, store
from ui.receive import receive, receive_tab
from ui.send import send_tab
from ui.theme import apply_theme
from ui.extras import T, admin, recent

st.set_page_config(page_title="QR Drop", page_icon="🎟️", layout="centered")
apply_theme()
st.radio("Language", ["English", "தமிழ்"], horizontal=True, key="lang", label_visibility="collapsed")

try:
    cleanup()
    used = sum(store.sizes().values()) / 1048576
    st.progress(min(used / 1024, 1.0), text=f"Storage: {used:.0f} MB / 1024 MB")
except Exception:
    st.caption("Storage info is unavailable right now.")

if not store.bucket:
    st.warning("Test mode: Supabase is not set up, so files are lost when the app restarts.")

def signed_in():
    """Google login for senders. Skipped if [auth] secrets are not set."""
    if not secret("auth"):
        st.caption("Google login is not set up.")
        return True
    if not st.user.is_logged_in:
        st.info(T("Sign in to send files.", "கோப்புகளை அனுப்ப உள்நுழையவும்."))
        st.button("Sign in with Google", on_click=st.login, width="stretch")
        return False
    st.caption(f"Signed in as {st.user.get('email', '')}")
    st.button("Log out", on_click=st.logout)
    return True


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
    left.button(T("📤 Send", "📤 அனுப்பு"), key="go_send", on_click=go, args=("send",), width="stretch")
    right.button(T("📥 Receive", "📥 பெறு"), key="go_get", on_click=go, args=("get",), width="stretch")
    if mode == "send":
        if signed_in():
            send_tab()
    else:
        receive_tab()
    recent()
    admin()
