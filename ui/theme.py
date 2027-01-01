from pathlib import Path

import streamlit as st

FX = Path(__file__).with_name("effects.js").read_text(encoding="utf-8")

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800&family=Figtree:wght@400;600;800&display=swap');
.stApp{background:var(--bg)}
.stApp,button,input,textarea{font-family:'Figtree',sans-serif}
.block-container{max-width:680px;padding-top:3.5rem}
footer{visibility:hidden}
.hero{padding:8px 0 20px;border-bottom:2px dashed #ffffff30;margin-bottom:8px}
.hero h1{font:800 clamp(2.8rem,13vw,4.6rem)/1 'Bricolage Grotesque',sans-serif;color:#fff;margin:0;padding:0}
.hero p{color:#c9ccea;font-size:1.05rem;margin:10px 0 0}
.stApp h3{font:800 1.2rem 'Bricolage Grotesque',sans-serif;margin-top:18px}
.stButton button,.stDownloadButton button,.stLinkButton a{width:100%;min-height:48px;border:0;border-radius:14px;
 background:var(--accent);color:var(--bg)!important;font-weight:800;transition:filter .15s,transform .15s}
.stButton button:hover,.stDownloadButton button:hover,.stLinkButton a:hover{filter:brightness(1.1)}
.stButton button:active{transform:scale(.98)}
.st-key-go_send button,.st-key-go_get button{min-height:84px;border-radius:18px;border:2px solid #ffffff2e;background:transparent;color:#fff!important}
.st-key-go_send button[kind="primary"],.st-key-go_get button[kind="primary"]{background:var(--accent);border-color:var(--accent);color:var(--bg)!important}
.st-key-go_send button p,.st-key-go_get button p{font-size:1.25rem;font-weight:800}
[data-testid="stBaseButton-pills"],[data-testid="stBaseButton-pillsActive"]{border-radius:12px;min-height:40px}
[data-testid="stBaseButton-pillsActive"]{background:var(--accent);border-color:var(--accent)}
[data-testid="stBaseButton-pillsActive"] p{color:var(--bg);font-weight:800}
[data-testid="stFileUploaderDropzone"]{background:#ffffff0a;border:2px dashed #ffffff45;border-radius:18px;padding:30px 18px}
[data-testid="stFileUploaderDropzone"]:hover{border-color:var(--accent)}
[data-testid="stExpander"]{background:#ffffff0a;border:1px solid #ffffff1f;border-radius:14px}
[data-testid="stAlertContainer"],[data-testid="stCode"] pre{border-radius:14px}
[data-testid="stImage"] img,.stApp video{border-radius:14px}
.steps{display:flex;gap:6px;margin:12px 0}
.steps span{flex:1;padding:6px 0 0;border-top:4px solid #ffffff26;color:#9ea3c8;font-weight:600;font-size:.9rem}
.steps span.on{border-color:var(--accent);color:#fff}
.ticket{position:relative;overflow:hidden;background:#fff;color:#111433;border-radius:22px;max-width:340px;margin:24px auto;padding:20px;text-align:center;overflow-wrap:anywhere;animation:print .5s ease-out}
.ticket img{width:100%;border-radius:8px}
.ticket .cut{position:relative;border-top:3px dashed #c8cbe0;margin:16px 0 12px}
.ticket .cut:before,.ticket .cut:after{content:'';position:absolute;top:-14px;width:24px;height:24px;border-radius:50%;background:var(--bg)}
.ticket .cut:before{left:-32px}.ticket .cut:after{right:-32px}
@keyframes print{from{clip-path:inset(0 0 100% 0)}}
button:focus-visible,a:focus-visible{outline:3px solid #fff;outline-offset:2px}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@property --accent{syntax:'<color>';inherits:true;initial-value:#C6FF3D}
@property --bg{syntax:'<color>';inherits:true;initial-value:#11132E}
@keyframes colours{0%,100%{--accent:#C6FF3D;--bg:#11132E}25%{--accent:#5CE1FF;--bg:#071F2E}
 50%{--accent:#FF7AD9;--bg:#25092E}75%{--accent:#FFC247;--bg:#2E1207}}
.wave{position:fixed;left:0;bottom:0;width:200%;height:130px;pointer-events:none;z-index:0;background:var(--accent);opacity:.22;
 -webkit-mask:var(--w) 0 0/50% 100% repeat-x;mask:var(--w) 0 0/50% 100% repeat-x;animation:wave 7s linear infinite;
 --w:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 100' preserveAspectRatio='none'%3E%3Cpath d='M0 50Q150 0 300 50T600 50V100H0Z'/%3E%3C/svg%3E")}
.wave.two{height:100px;opacity:.3;animation:wave 11s linear infinite reverse}
.wave.three{height:70px;opacity:.4;animation-duration:5s}
@keyframes wave{to{transform:translateX(-50%)}}
.fx{position:fixed;top:105vh;pointer-events:none;z-index:1;opacity:.55;animation:fly linear infinite}
@keyframes fly{50%{margin-left:35px}to{transform:translateY(-125vh) rotate(360deg)}}
.scan{position:relative;width:96px;height:96px;margin:0 0 16px;padding:13px;color:var(--accent);border-radius:20px;background:#ffffff0d;border:1px solid #ffffff33}
.scan svg{display:block;width:100%;height:100%}
.scan i{position:absolute;left:8px;right:8px;top:12px;height:3px;border-radius:3px;background:var(--accent);box-shadow:0 0 14px 3px var(--accent);animation:sweep 2.2s ease-in-out infinite alternate}
@keyframes sweep{to{top:81px}}
</style>
<div class="hero"><div class="scan"><svg viewBox="0 0 70 70" aria-hidden="true"><path d="M8 8h20v20H8zM42 8h20v20H42zM8 42h20v20H8z" fill="none" stroke="currentColor" stroke-width="6"/><path d="M42 42h8v8h-8zM54 54h8v8h-8zM54 42h8v8h-8zM42 54h8v8h-8z" fill="currentColor"/></svg><i></i></div><h1>QR Drop</h1><p>Upload a file, hand over a QR. It deletes itself when it's done.</p></div>"""

# name: (accent, background)
LOOKS = {"Lime": ("#C6FF3D", "#11132E"), "Sky": ("#7CD4FF", "#0B1B2B"),
         "Coral": ("#FF9B7A", "#23121C"), "Mono": ("#F1F2F6", "#121216")}


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
    with st.popover("⚙ Settings"):
        look = st.pills("Theme", ["Auto", *LOOKS], default="Auto", key="look") or "Auto"
        motion = st.toggle("Animations", True, key="motion")
    if look == "Auto":
        css = ":root{animation:colours 16s linear infinite}"
    else:
        accent, bg = LOOKS[look]
        css = f":root{{--accent:{accent};--bg:{bg}}}"
    if not motion:
        css += "*,*:before,*:after{animation:none!important}.fx,.wave{display:none}"
    icons = "📸🎵🎬📄✨🚀🎉💌📁🔒⚡🌈🎁🦋💎🔥🎧📱"
    flying = "".join(
        f'<div class="fx" style="left:{(i * 37) % 96}%;font-size:{1.2 + i % 3 * .4}rem;'
        f'animation-duration:{10 + i % 7}s;animation-delay:-{i * 1.7:.1f}s">{e}</div>'
        for i, e in enumerate(icons))
    waves = '<div class="wave"></div><div class="wave two"></div><div class="wave three"></div>'
    st.markdown(f"<style>{css}</style>{waves}{flying}", unsafe_allow_html=True)
    off = "false" if motion else "true"
    st.html(f"<script>window.__qrfxOff={off};{FX}</script>", unsafe_allow_javascript=True)
