from pathlib import Path
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&family=Unbounded:wght@800&display=swap');
:root{--bg:#0A0B24;--lime:#C6FF3D;--cyan:#2EE6FF;--pink:#FF4FD8;--card:#15173A}
.stApp{background:radial-gradient(circle at 10% 10%,color-mix(in srgb,var(--pink) 20%,transparent),transparent 40%),
 radial-gradient(circle at 90% 30%,color-mix(in srgb,var(--cyan) 18%,transparent),transparent 40%),var(--bg)}
.stApp,button,input,textarea{font-family:'Figtree',sans-serif}
.block-container{max-width:720px;padding-top:3.5rem}
.hero{text-align:center;padding:26px 10px;animation:rise .8s ease-out}
.hero h1{font-family:'Unbounded',sans-serif;font-size:clamp(2.4rem,11vw,4.4rem);margin:0;
 background:linear-gradient(90deg,var(--cyan),var(--pink),var(--lime),var(--cyan));background-size:300%;
 -webkit-background-clip:text;background-clip:text;color:transparent;animation:flow 6s linear infinite;
 filter:drop-shadow(0 0 18px color-mix(in srgb,var(--cyan) 53%,transparent))}
.hero p{color:#dfe2ff;margin:10px 0 0}
.stButton button,.stDownloadButton button,.stLinkButton a{width:100%;border:0;border-radius:40px;padding:.75rem;
 font-weight:800;background:linear-gradient(90deg,var(--lime),var(--cyan));color:var(--bg)!important;
 box-shadow:0 0 18px color-mix(in srgb,var(--cyan) 40%,transparent);transition:.2s}
.stButton button:hover,.stDownloadButton button:hover,.stLinkButton a:hover{transform:translateY(-3px);box-shadow:0 0 34px color-mix(in srgb,var(--lime) 66%,transparent)}
.st-key-go_send button,.st-key-go_get button{min-height:130px;border-radius:26px;background:var(--card);
 color:#fff!important;border:2px solid var(--cyan);box-shadow:0 0 24px color-mix(in srgb,var(--cyan) 46%,transparent),inset 0 0 24px color-mix(in srgb,var(--cyan) 20%,transparent)}
.st-key-go_get button{border-color:var(--pink);box-shadow:0 0 24px color-mix(in srgb,var(--pink) 46%,transparent),inset 0 0 24px color-mix(in srgb,var(--pink) 20%,transparent)}
.st-key-go_send button p,.st-key-go_get button p{font-size:1.4rem;font-weight:800}
[data-testid="stFileUploaderDropzone"]{background:var(--card);border:2px dashed var(--cyan);border-radius:22px;animation:pulse 2.4s ease-in-out infinite}
[data-testid="stExpander"]{background:var(--card);border-radius:18px}
.steps{display:flex;gap:8px;margin:8px 0}
.steps span{flex:1;text-align:center;padding:8px;border-radius:30px;background:var(--card);color:#9ea3d6;font-weight:600}
.steps span.on{background:var(--lime);color:var(--bg);box-shadow:0 0 18px color-mix(in srgb,var(--lime) 60%,transparent)}
.ticket{background:#fff;color:#0A0B24;border-radius:26px;max-width:360px;margin:22px auto;padding:20px;text-align:center;
 overflow-wrap:anywhere;box-shadow:0 0 0 3px var(--pink),0 0 45px color-mix(in srgb,var(--pink) 60%,transparent);animation:rise .6s ease-out}
.ticket img{width:100%}
.ticket .cut{border-top:3px dashed #c8cbe8;margin:12px 0}
@keyframes flow{to{background-position:300%}}
@keyframes rise{from{opacity:0;transform:translateY(30px) scale(.96)}}
@keyframes pulse{50%{box-shadow:0 0 30px color-mix(in srgb,var(--cyan) 60%,transparent)}}
.stApp:before,.stApp:after{content:'';position:fixed;width:260px;height:260px;border-radius:50%;filter:blur(70px);
 opacity:.35;pointer-events:none;background:var(--pink);top:12%;left:-80px;animation:drift 11s ease-in-out infinite alternate}
.stApp:after{background:var(--cyan);top:65%;left:auto;right:-80px;animation-delay:-6s}
.st-key-go_send,.st-key-go_get{animation:bob 3.5s ease-in-out infinite}
.st-key-go_get{animation-delay:-1.7s}
.stDownloadButton button,.stLinkButton a{background-size:200%;background-image:linear-gradient(90deg,var(--lime),var(--cyan),var(--pink),var(--lime));animation:flow 5s linear infinite}
.steps span.on{animation:beat 1.8s ease-in-out infinite}
.ticket{animation:pop .7s cubic-bezier(.2,1.6,.4,1),halo 3s ease-in-out .7s infinite}
@keyframes drift{to{transform:translate(90px,120px) scale(1.4)}}
@keyframes bob{50%{transform:translateY(-8px)}}
@keyframes beat{50%{transform:scale(1.06)}}
@keyframes pop{from{opacity:0;transform:scale(.5) rotate(-6deg)}}
@keyframes halo{50%{box-shadow:0 0 0 3px var(--cyan),0 0 55px color-mix(in srgb,var(--cyan) 66%,transparent)}}
.stButton button,.stDownloadButton button,.stLinkButton a{letter-spacing:.02em}
[data-testid="stExpander"],.steps span,.st-key-go_send button,.st-key-go_get button,[data-testid="stFileUploaderDropzone"]{
 background:#ffffff0d;backdrop-filter:blur(16px)}
.steps span.on{background:var(--lime)}
[data-testid="stExpander"]{border:1px solid #ffffff26}
.stTextInput [data-baseweb="input"],.stTextArea [data-baseweb="textarea"]{border-radius:16px}
.scan{position:relative;width:96px;height:96px;margin:0 auto 16px;padding:13px;color:var(--cyan);border-radius:24px;
 background:#ffffff0d;border:1px solid #ffffff33;box-shadow:0 0 30px color-mix(in srgb,var(--cyan) 45%,transparent)}
.scan svg{display:block;width:100%;height:100%}
.scan i{position:absolute;left:8px;right:8px;top:12px;height:3px;border-radius:3px;background:var(--lime);
 box-shadow:0 0 14px 3px var(--lime);animation:sweep 2.2s ease-in-out infinite alternate}
.chips{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:14px}
.chips span{padding:6px 14px;border-radius:30px;font-size:.85rem;color:#fff;background:#ffffff12;border:1px solid #ffffff26}
[data-testid="stBaseButton-pills"],[data-testid="stBaseButton-pillsActive"]{border-radius:30px;padding:8px 16px;transition:.2s}
[data-testid="stBaseButton-pills"]:hover{transform:translateY(-2px);border-color:var(--cyan)}
[data-testid="stBaseButton-pillsActive"]{background:var(--lime);border-color:var(--lime);color:var(--bg);
 box-shadow:0 0 18px color-mix(in srgb,var(--lime) 60%,transparent)}
[data-testid="stBaseButton-pillsActive"] p{color:var(--bg);font-weight:800}
.stApp h3{font-size:1.15rem;border-left:5px solid var(--pink);padding:4px 0 4px 12px;margin-top:14px}
@keyframes sweep{to{top:81px}}
.stApp{background-image:radial-gradient(#ffffff1f 1px,transparent 1px),
 radial-gradient(circle at 10% 10%,color-mix(in srgb,var(--pink) 20%,transparent),transparent 40%),
 radial-gradient(circle at 90% 30%,color-mix(in srgb,var(--cyan) 18%,transparent),transparent 40%);background-size:26px 26px,100% 100%,100% 100%}
footer{visibility:hidden}
[data-testid="stAlertContainer"],[data-testid="stCode"] pre{border-radius:18px;border:1px solid #ffffff26}
[data-testid="stFileUploaderDropzone"]{padding:34px 18px;transition:.2s}
[data-testid="stFileUploaderDropzone"]:hover{transform:scale(1.02);border-color:var(--lime)}
[data-testid="stFileUploaderDropzone"]:before{content:'☁️';font-size:2.6rem;animation:bob 2.5s ease-in-out infinite}
[data-testid="stImage"] img,.stApp video{border-radius:22px;box-shadow:0 0 30px color-mix(in srgb,var(--cyan) 35%,transparent)}
.ticket{position:relative;padding-top:44px}
.ticket:before{content:'✦ QR DROP PASS ✦';position:absolute;top:14px;left:0;right:0;font-weight:800;font-size:.8rem;letter-spacing:.3em}
.ticket img{border-radius:16px;transition:.25s}
.ticket img:hover{transform:scale(1.04)}
::-webkit-scrollbar{width:8px}
::-webkit-scrollbar-thumb{background:var(--cyan);border-radius:8px}
@property --lime{syntax:'<color>';inherits:true;initial-value:#C6FF3D}
@property --cyan{syntax:'<color>';inherits:true;initial-value:#2EE6FF}
@property --pink{syntax:'<color>';inherits:true;initial-value:#FF4FD8}
@property --bg{syntax:'<color>';inherits:true;initial-value:#0A0B24}
@keyframes auto{
 33%{--lime:#FFD166;--cyan:#FF8A5B;--pink:#FF4F81;--bg:#1C0B1E}
 66%{--lime:#5CFFB0;--cyan:#6EC8FF;--pink:#A78BFA;--bg:#06141C}}
.fx{position:fixed;top:105vh;font-size:1.7rem;opacity:.5;pointer-events:none;z-index:1;animation:fly 14s linear infinite}
@keyframes fly{to{transform:translateY(-125vh) rotate(360deg)}}
[data-testid="stExpander"],[data-testid="stAlertContainer"],.stApp h3,.steps{animation:rise .6s ease-out}
.scan{animation:bob 3s ease-in-out infinite}
.chips span{animation:bob 3s ease-in-out infinite}
.chips span:nth-child(2){animation-delay:-1s}.chips span:nth-child(3){animation-delay:-2s}
[data-testid="stBaseButton-pillsActive"]{animation:beat 1.8s ease-in-out infinite}
/* no copying */
body,body *{-webkit-user-select:none!important;user-select:none!important;-webkit-touch-callout:none}
body input,body textarea{-webkit-user-select:text!important;user-select:text!important}
img,video{-webkit-user-drag:none}
[data-testid="stCodeCopyButton"]{display:none!important}
/* ultimate VFX */
.ticket:after{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;mix-blend-mode:multiply;
 background:radial-gradient(circle at var(--mx,50%) var(--my,0%),color-mix(in srgb,var(--cyan) 45%,#fff),color-mix(in srgb,var(--pink) 18%,#fff) 30%,#fff 60%)}
.ticket img{position:relative;z-index:1}
.ticket,.scan{transition:transform .12s ease-out}
.hero h1{animation:flow 6s linear infinite,glitch 5s steps(1) infinite}
@keyframes glitch{92%{text-shadow:-4px 0 var(--pink),4px 0 var(--cyan);transform:skewX(-8deg)}94%{text-shadow:4px 0 var(--lime),-4px 0 var(--pink);transform:skewX(6deg)}96%{text-shadow:none;transform:none}}
.stButton button,.stDownloadButton button,.stLinkButton a{position:relative;overflow:hidden}
.stButton button:after,.stDownloadButton button:after,.stLinkButton a:after{content:'';position:absolute;top:0;bottom:0;left:-60%;width:35%;
 background:linear-gradient(90deg,transparent,#ffffff8c,transparent);transform:skewX(-20deg);animation:shine 3.2s ease-in-out infinite}
@keyframes shine{55%,100%{left:130%}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
<div class="hero"><div class="scan"><svg viewBox="0 0 70 70" aria-hidden="true"><path d="M8 8h20v20H8zM42 8h20v20H42zM8 42h20v20H8z" fill="none" stroke="currentColor" stroke-width="6"/><path d="M42 42h8v8h-8zM54 54h8v8h-8zM54 42h8v8h-8zM42 54h8v8h-8z" fill="currentColor"/></svg><i></i></div><h1>QR Drop</h1><p>Drop a file, get a glowing QR, share it with friends.</p><div class="chips"><span>🔒 Password lock</span><span>⏳ Auto expiry</span><span>💥 Self delete</span></div></div>"""


LOOKS = {"Auto": ("#C6FF3D", "#2EE6FF", "#FF4FD8", "#0A0B24"),
         "Neon": ("#C6FF3D", "#2EE6FF", "#FF4FD8", "#0A0B24"),
         "Aurora": ("#5CFFB0", "#6EC8FF", "#A78BFA", "#06141C"),
         "Sunset": ("#FFD166", "#FF8A5B", "#FF4F81", "#1C0B1E"),
         "Mono": ("#FFFFFF", "#C9CCDA", "#8A8FA8", "#0B0B0F")}


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
    with st.popover("⚙ Settings"):
        look = st.pills("Theme", list(LOOKS), default="Auto", key="look") or "Auto"
        motion = st.toggle("Animations", True, key="motion")
    lime, cyan, pink, bg = LOOKS[look]
    css = f":root{{--lime:{lime};--cyan:{cyan};--pink:{pink};--bg:{bg}}}"
    if look == "Auto":  # colours drift through three looks by themselves
        css = ":root{animation:auto 24s linear infinite}"
    if motion:
        st.markdown("".join(
            f'<div class="fx" style="left:{x}%;animation-delay:-{d}s">{icon}</div>'
            for icon, x, d in (("📸", 4, 1), ("🎵", 18, 8), ("🎬", 33, 4), ("📄", 62, 11), ("✨", 78, 6), ("🚀", 92, 2))),
            unsafe_allow_html=True)
    if not motion:
        css += "*,*:before,*:after{animation:none!important;transition:none!important}"
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    for name in ("vfx.js", "planets.js"):
        js = Path(__file__).with_name(name).read_text(encoding="utf-8")
        st.html(f"<script>{js.replace('__ON__', 'true' if motion else 'false')}</script>", unsafe_allow_javascript=True)
