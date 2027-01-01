import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&family=Unbounded:wght@800&display=swap');
:root{--bg:#0A0B24;--lime:#C6FF3D;--cyan:#2EE6FF;--pink:#FF4FD8;--card:#15173A}
.stApp{background:radial-gradient(circle at 10% 10%,#ff4fd833,transparent 40%),
 radial-gradient(circle at 90% 30%,#2ee6ff2e,transparent 40%),var(--bg)}
.stApp,button,input,textarea{font-family:'Figtree',sans-serif}
.block-container{max-width:720px;padding-top:3.5rem}
.hero{text-align:center;padding:26px 10px;animation:rise .8s ease-out}
.hero h1{font-family:'Unbounded',sans-serif;font-size:clamp(2.4rem,11vw,4.4rem);margin:0;
 background:linear-gradient(90deg,var(--cyan),var(--pink),var(--lime),var(--cyan));background-size:300%;
 -webkit-background-clip:text;background-clip:text;color:transparent;animation:flow 6s linear infinite;
 filter:drop-shadow(0 0 18px #2ee6ff88)}
.hero p{color:#dfe2ff;margin:10px 0 0}
.stButton button,.stDownloadButton button,.stLinkButton a{width:100%;border:0;border-radius:40px;padding:.75rem;
 font-weight:800;background:linear-gradient(90deg,var(--lime),var(--cyan));color:var(--bg)!important;
 box-shadow:0 0 18px #2ee6ff66;transition:.2s}
.stButton button:hover,.stDownloadButton button:hover,.stLinkButton a:hover{transform:translateY(-3px);box-shadow:0 0 34px #c6ff3daa}
.st-key-go_send button,.st-key-go_get button{min-height:130px;border-radius:26px;background:var(--card);
 color:#fff!important;border:2px solid var(--cyan);box-shadow:0 0 24px #2ee6ff77,inset 0 0 24px #2ee6ff33}
.st-key-go_get button{border-color:var(--pink);box-shadow:0 0 24px #ff4fd877,inset 0 0 24px #ff4fd833}
.st-key-go_send button p,.st-key-go_get button p{font-size:1.4rem;font-weight:800}
[data-testid="stFileUploaderDropzone"]{background:var(--card);border:2px dashed var(--cyan);border-radius:22px;animation:pulse 2.4s ease-in-out infinite}
[data-testid="stExpander"]{background:var(--card);border-radius:18px}
.steps{display:flex;gap:8px;margin:8px 0}
.steps span{flex:1;text-align:center;padding:8px;border-radius:30px;background:var(--card);color:#9ea3d6;font-weight:600}
.steps span.on{background:var(--lime);color:var(--bg);box-shadow:0 0 18px #c6ff3d99}
.ticket{background:#fff;color:#0A0B24;border-radius:26px;max-width:360px;margin:22px auto;padding:20px;text-align:center;
 overflow-wrap:anywhere;box-shadow:0 0 0 3px var(--pink),0 0 45px #ff4fd899;animation:rise .6s ease-out}
.ticket img{width:100%}
.ticket .cut{border-top:3px dashed #c8cbe8;margin:12px 0}
@keyframes flow{to{background-position:300%}}
@keyframes rise{from{opacity:0;transform:translateY(30px) scale(.96)}}
@keyframes pulse{50%{box-shadow:0 0 30px #2ee6ff99}}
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
@keyframes halo{50%{box-shadow:0 0 0 3px var(--cyan),0 0 55px #2ee6ffaa}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
<div class="hero"><h1>QR Drop</h1><p>Drop a file, get a glowing QR, share it with friends.</p></div>"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
