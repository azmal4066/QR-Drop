import streamlit as st
from core.qr import extract_id
from core.store import store
from ui.receive import receive, receive_tab
from ui.send import send_tab
from ui.theme import apply_theme

st.set_page_config(page_title="QR Drop", page_icon="🎟️", layout="centered")
apply_theme()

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
    send, get = st.tabs(["📤 Anuppu", "📥 Vaangu"])
    with send:
        send_tab()
    with get:
        receive_tab()
