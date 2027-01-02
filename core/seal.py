"""Locks QR contents so only this app's Receive page can read them."""
import base64, hashlib, secrets
import streamlit as st
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESSIV
from core.store import secret

PREFIX = "QRDROP1."


@st.cache_resource
def cipher():
    # without QR_KEY or SUPABASE_KEY (test mode) the key changes on every restart
    key = secret("QR_KEY") or secret("SUPABASE_KEY") or secrets.token_hex(32)
    return AESSIV(hashlib.sha512(key.encode()).digest())


def seal(text):
    return PREFIX + base64.urlsafe_b64encode(cipher().encrypt(text.encode(), None)).decode()


def unseal(code):
    """The original text, or None if this app did not make the code."""
    if not code.startswith(PREFIX):
        return None
    try:
        return cipher().decrypt(base64.urlsafe_b64decode(code[len(PREFIX):]), None).decode()
    except (InvalidTag, ValueError):
        return None
