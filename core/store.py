import base64, json, os, secrets, time
from pathlib import Path
import streamlit as st
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

PART = 40 * 1024 * 1024  # Supabase free: 50 MB per object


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
            self.bucket.upload(name, data, {"content-type": "application/octet-stream", "upsert": "true"})
        else:
            (self.dir / name).write_bytes(data)

    def get(self, name):
        return self.bucket.download(name) if self.bucket else (self.dir / name).read_bytes()

    def sizes(self):
        """{object name: bytes}"""
        if self.bucket:
            rows = self.bucket.list("", {"limit": 1000})
            return {r["name"]: (r.get("metadata") or {}).get("size", 0) for r in rows}
        return {p.name: p.stat().st_size for p in self.dir.iterdir()}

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


def remove_drop(drop_id, parts):
    store.delete(*[f"{drop_id}.{i}.bin" for i in range(parts)], f"{drop_id}.json")


def use_once(drop_id):
    """Count one download; delete the drop when none are left."""
    meta = json.loads(store.get(f"{drop_id}.json"))
    meta["left"] = meta.get("left", 1) - 1
    if meta["left"] <= 0:
        remove_drop(drop_id, meta["parts"])
    else:
        store.put(f"{drop_id}.json", json.dumps(meta).encode())


@st.cache_data(ttl=600, show_spinner=False)
def cleanup():
    for name in store.sizes():
        if name.endswith(".json"):
            try:
                meta = json.loads(store.get(name))
                if time.time() > meta["expires"]:
                    remove_drop(name[:-5], meta["parts"])
            except Exception:
                pass  # already gone or unreadable: skip


def save(name, data, password, hours, limit=1, note=""):
    drop_id = secrets.token_urlsafe(16)
    head = json.dumps({"name": name, "note": note}).encode()
    blob = len(head).to_bytes(4, "big") + head + data
    meta = {"expires": time.time() + hours * 3600, "locked": bool(password), "left": limit}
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
    head = json.loads(blob[4:4 + n])
    return head["name"], blob[4 + n:], head.get("note", "")


