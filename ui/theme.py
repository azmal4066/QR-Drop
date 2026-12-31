import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&family=Unbounded:wght@700&display=swap');
:root{--ink:#0C2B27;--main:#00796B;--sun:#FFB000;--paper:#F1F8F6}
.stApp{background:var(--paper)}
.stApp,button,input,textarea{font-family:'Figtree',sans-serif}
.block-container{max-width:720px;padding-top:3.5rem}
.hero{background:var(--main);border-radius:28px 28px 8px 8px;padding:30px;border-bottom:8px solid var(--sun)}
.hero h1{font-family:'Unbounded',sans-serif;color:#fff;margin:0;padding:0;font-size:clamp(2rem,8vw,3.2rem)}
.hero p{color:#fff;margin:10px 0 0}
.stButton button,.stDownloadButton button{width:100%;border:0;border-radius:14px;background:var(--ink);color:#fff;padding:.75rem;font-weight:800}
.stButton button:hover,.stDownloadButton button:hover{background:var(--main);color:#fff}
[data-testid="stFileUploaderDropzone"]{background:#fff;border:2px dashed var(--main);border-radius:18px}
[data-baseweb="tab-list"]{background:#fff;border-radius:16px;padding:5px}
[data-baseweb="tab"]{flex:1;justify-content:center;border-radius:12px}
[data-baseweb="tab"][aria-selected="true"]{background:var(--ink);color:#fff}
[data-baseweb="tab"][aria-selected="true"] p{color:#fff}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none}
[data-testid="stExpander"]{background:#fff;border-radius:18px}
.ticket{background:#fff;color:var(--ink);border-radius:24px;max-width:360px;margin:20px auto;padding:20px;text-align:center;box-shadow:0 14px 36px #00796b33}
.ticket img{width:100%}
.ticket .cut{border-top:3px dashed #b9d8d2;margin:14px -20px;position:relative}
.ticket .cut:before,.ticket .cut:after{content:'';position:absolute;top:-13px;width:24px;height:24px;border-radius:50%;background:var(--paper)}
.ticket .cut:before{left:-12px}.ticket .cut:after{right:-12px}
[role="tablist"]{background:#fff;border-radius:16px;padding:5px;gap:4px}
[role="tab"]{flex:1;justify-content:center;border-radius:12px;padding:0 10px}
[role="tab"][aria-selected="true"]{background:var(--ink)}
[role="tab"][aria-selected="true"] p{color:#fff}
.react-aria-SelectionIndicator{display:none}
</style>
<div class="hero"><h1>QR Drop</h1><p>File podunga, QR eduthu friend-ku anuppunga.</p></div>"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
