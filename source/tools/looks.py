# generates the CSS for the four looks (light + dark for each)
LOOKS={
 'sign':dict(light=dict(page='#eceef1',ld0='#ffffff',ld4='#f3f4f6',ld3='#e1e4e8',ld7='#f6f7f8'),
             dark=dict(page='#0b0c0f',ld0='#17191e',ld4='#1f2228',ld3='#2b2f37',ld7='#101216'),
             ff="'Inter Tight'"),
 'calm':dict(light=dict(sumbg='#1d2330',page='#f5f3ef',ld0='#ffffff',ld4='#f5f3ef',ld3='#ebe7e0',ld7='#faf9f6',hd='#f5f3ef',hdi='#1d2330',hdm='#6b7080'),
             dark=dict(sumbg='#2b3242',page='#131417',ld0='#1d1f24',ld4='#26282e',ld3='#30333a',ld7='#18191d',hd='#131417',hdi='#eceef2',hdm='#9aa1ad'),
             ff="'Figtree'"),
 'line':dict(light=dict(page='#ffffff',ld0='#ffffff',ld4='#f3f4f6',ld3='#e3e5ea',ld7='#f7f7f5',hd='#c8102e',hdi='#ffffff',hdm='#ffd6dc'),
             dark=dict(page='#0f1013',ld0='#16181c',ld4='#1e2126',ld3='#2a2e36',ld7='#0c0d10',hd='#7d0a1d',hdi='#ffffff',hdm='#f2b8c2'),
             ff="'Archivo'"),
 'mix':dict(light=dict(sumbg='#1d2330',page='#f5f3ef',ld0='#ffffff',ld4='#f5f3ef',ld3='#ebe7e0',ld7='#faf9f6',hd='#f5f3ef',hdi='#1d2330',hdm='#6b7080'),
            dark=dict(sumbg='#2b3242',page='#131417',ld0='#1d1f24',ld4='#26282e',ld3='#30333a',ld7='#18191d',hd='#131417',hdi='#eceef2',hdm='#9aa1ad'),
            ff="'Figtree'"),
}
def vars_(d):
    return ';'.join(f'--{k}:{v}' for k,v in d.items())
out=[]
for k,L in LOOKS.items():
    s=f'html[data-look={k}]'
    out.append(f"{s}{{--ff:{L['ff']};{vars_(L['light'])}}}")
    out.append(f"@media (prefers-color-scheme:dark){{{s}:not([data-theme=light]){{{vars_(L['dark'])}}}}}")
    out.append(f"{s}[data-theme=dark]{{{vars_(L['dark'])}}}")
CSS='\n'.join(out)+r'''
body{background:var(--page,var(--bg));font-family:var(--ff),system-ui,-apple-system,"Segoe UI",Roboto,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC","Noto Sans CJK SC",sans-serif}
.rib{display:none}
/* --- A: station signage --- */
html[data-look=sign] .form{background:var(--bg);box-shadow:0 1px 2px rgba(0,0,0,.05)}
html[data-look=sign] .sum b{font-size:40px;letter-spacing:-.02em}
html[data-look=sign] .board{border-radius:12px}
html[data-look=sign] .board .ln{min-width:56px;justify-content:center;font-size:22px}
html[data-look=sign] .board .tw strong{font-size:22px}
html[data-look=sign] .lcard,html[data-look=sign] .rc,html[data-look=sign] .ecard,html[data-look=sign] .alt button{border-color:transparent;box-shadow:0 1px 2px rgba(0,0,0,.06)}
/* --- light headers (calm, mix) and red header (line) --- */
html[data-look=calm] header,html[data-look=mix] header,html[data-look=line] header{background:var(--hd);color:var(--hdi)}
html[data-look=calm] h1 small,html[data-look=mix] h1 small,html[data-look=line] h1 small{color:var(--hdm)}
html[data-look=calm] .easybtn,html[data-look=mix] .easybtn{background:var(--bg);border-color:var(--line);color:var(--ink)}
html[data-look=calm] header .theme,html[data-look=mix] header .theme{background:var(--bg);border-color:var(--line)}
html[data-look=calm] header .theme button,html[data-look=mix] header .theme button{color:var(--mute)}
html[data-look=calm] header .theme button[aria-pressed=true],html[data-look=mix] header .theme button[aria-pressed=true]{background:var(--ink);color:var(--bg)}
html[data-look=line] .easybtn,html[data-look=line] header .theme{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.28);color:#fff}
html[data-look=line] header .theme button{color:#ffe3e7}html[data-look=line] header .theme button[aria-pressed=true]{background:#fff;color:#a00d25}
html[data-look=line] nav button{color:var(--hdm)}html[data-look=line] nav button[aria-selected=true]{color:#fff;border-color:#fff}
html[data-look=calm] nav,html[data-look=mix] nav{background:var(--ld3);border-radius:999px;padding:4px;margin-bottom:12px;gap:2px}
html[data-look=calm] nav button,html[data-look=mix] nav button{flex:1 1 auto;border:0;border-radius:999px;color:var(--hdm);min-height:40px;padding:8px 12px}
html[data-look=calm] nav button[aria-selected=true],html[data-look=mix] nav button[aria-selected=true]{background:var(--bg);color:var(--ink);box-shadow:0 2px 6px rgba(0,0,0,.08)}
/* --- soft cards (calm, mix) --- */
html[data-look=calm],html[data-look=mix]{--sh:0 8px 24px rgba(30,35,48,.07)}
html[data-look=calm] .form,html[data-look=mix] .form{background:var(--bg);border-radius:22px;box-shadow:var(--sh)}
html[data-look=calm] .field input,html[data-look=mix] .field input{background:var(--ld4);border-color:transparent;border-radius:14px}
html[data-look=calm] .seg,html[data-look=mix] .seg{border:0;background:var(--ld3);border-radius:999px;padding:4px}
html[data-look=calm] .seg button,html[data-look=mix] .seg button{border-radius:999px}
html[data-look=calm] .seg button[aria-pressed=true],html[data-look=mix] .seg button[aria-pressed=true]{background:var(--bg);color:var(--ink);box-shadow:0 2px 6px rgba(0,0,0,.08)}
html[data-look=calm] .btn,html[data-look=mix] .btn{border-radius:14px}
html[data-look=calm] .sum,html[data-look=mix] .sum{display:block;background:var(--sumbg);color:#fff;border-radius:22px;padding:16px 18px}
html[data-look=calm] .sum span,html[data-look=mix] .sum span{color:#c6cad3;display:block;margin-top:6px}
html[data-look=calm] .rib,html[data-look=mix] .rib,html[data-look=line] .rib{display:flex;height:8px;gap:3px;margin-top:12px}
.rib{flex-basis:100%}.rib i{border-radius:9px;min-width:6px}
html[data-look=calm] .lcard,html[data-look=calm] .rc,html[data-look=calm] .ecard,html[data-look=calm] .alt button,html[data-look=calm] .phr div,
html[data-look=mix] .lcard,html[data-look=mix] .rc,html[data-look=mix] .ecard,html[data-look=mix] .alt button,html[data-look=mix] .phr div{border:0;border-radius:22px;box-shadow:var(--sh);background:var(--bg)}
html[data-look=calm] .alt button[aria-pressed=true],html[data-look=mix] .alt button[aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--ink),var(--sh)}
html[data-look=calm] .mapwrap,html[data-look=mix] .mapwrap{border:0;border-radius:22px;box-shadow:var(--sh)}
html[data-look=calm] .note,html[data-look=calm] .tipbox,html[data-look=mix] .note,html[data-look=mix] .tipbox{border-radius:14px}
/* calm: each step is its own card, no line drawing */
html[data-look=calm] .steps .st{display:block;background:var(--bg);border-radius:22px;box-shadow:var(--sh);padding:16px;margin-bottom:12px}
html[data-look=calm] .steps .st .rail{display:none}
html[data-look=calm] .steps .st.walk{background:none;box-shadow:none;padding:2px 16px 6px}
html[data-look=calm] .board,html[data-look=mix] .board{background:var(--ld4);color:var(--ink);border:0;border-radius:14px;align-items:center}
html[data-look=calm] .board .ln,html[data-look=mix] .board .ln{margin:8px;border-radius:12px;min-width:44px;height:44px;justify-content:center;padding:0 8px}
html[data-look=calm] .board .tw small,html[data-look=mix] .board .tw small{color:var(--mute)}
/* --- route line (line, mix): the trip drawn as a metro line --- */
html[data-look=line] .sum b{font-size:44px;letter-spacing:-.02em}
html[data-look=line] .st,html[data-look=mix] .st{grid-template-columns:38px minmax(0,1fr)}
html[data-look=line] .st .rail::before,html[data-look=mix] .st .rail::before{width:8px;border-radius:4px;top:24px}
html[data-look=line] .st .node,html[data-look=mix] .st .node{width:26px;height:26px;border-width:6px}
html[data-look=line] .st .tt{font-size:18px}
html[data-look=line] .board{display:inline-flex;background:none;color:var(--ink);border:2px solid var(--c,var(--line));border-radius:12px;align-items:center;max-width:100%}
html[data-look=line] .board .ln{margin:5px;border-radius:8px;padding:4px 9px;font-size:17px}
html[data-look=line] .board .tw{padding:6px 12px 6px 4px}html[data-look=line] .board .tw small{color:var(--mute)}
html[data-look=line] .form{background:var(--ld4)}
html[data-look=line] .logo i{box-shadow:0 0 0 2px rgba(255,255,255,.7)}
html[data-look=line] .lcard,html[data-look=line] .rc{border-width:2px}
html[data-look=mix] .steps{background:var(--bg);border-radius:22px;box-shadow:var(--sh);padding:18px 14px 4px}
'''
import os
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','looks.css'),'w').write(CSS)
print(len(CSS))
