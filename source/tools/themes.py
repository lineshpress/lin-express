"""The themes: their colours and the picture under the top bar (approved by the owner from samples).

css()     the colour blocks, light and dark, for build.py (/*THEMES*/ in the page)
scenes()  {theme: drawing}, for build.py (/*SCENES*/)
A theme changes the variables of the first two blocks of looks.css and adds --head/--headi/--headm (the top bar) and --s1…--s7 (the drawing).
Station boards (--sign) stay dark in every theme and metro line colours are never touched. tools/themes.js checks the contrast of every
pair of text and background, light and dark.
"""
from math import *

NAMES='page card soft ink mute line link acc acci tint tinti pick picki sign sign2 sline signi signm field plate platei mapbg halo head headi headm lg1 lg2 lg3 lg4'.split()
def P(line, **scene):
    v = line.split(); assert len(v) == len(NAMES), (len(v), len(NAMES)); return {**dict(zip(NAMES, v)), **scene}
# theme: (light, dark)
T = {
'palace': (P('#fbf0dd #fffdf8 #f6e6cd #2a1210 #6b4c42 #e2cba9 #0b5a80 #0e5f86 #ffffff #f8dc9a #6d2a05 #8f1616 #ffffff #2b0f0e #4a1d1a #6b332c #fff6e6 #e2c3ae #f3c257 #f0b93a #2a1210 #f1e2cc #fffaf0 #9c1a1a #ffffff #f8d3c4 #f0b93a #ffffff #4fa3a0 #f0b93a',s1='#f7d9a0',s2='#a81f1c',s3='#e8a825',s4='#b9770f',s5='#1d6f86',s6='#fff8e8',s7='#7c1413'),
 P('#190909 #2a1211 #381a17 #fbeadb #cfa893 #55302a #f0bd55 #dba52f #2a1210 #5f1a17 #ffd98a #f0bd55 #2a1210 #110404 #3a1613 #5c2a24 #fff6e6 #dcb8a3 #f3c257 #f0b93a #2a1210 #200e0d #200e0d #7a1212 #ffffff #f3cdbd #f0b93a #ffffff #4fa3a0 #f0b93a',s1='#2b1022',s2='#6e1413',s3='#c98a1c',s4='#7d4d0c',s5='#17566a',s6='#f3d9a4',s7='#450b0b')),
'market': (P('#f8e9ec #fffafb #f4dfe6 #2a1030 #67466a #e3c6d2 #8a1c7c #cc2f1d #ffffff #ffd7a3 #7a2a00 #3a1546 #ffffff #24102e #40204e #5d3a6c #fff4ec #d9bfe0 #ffb938 #ffb938 #24102e #eedce4 #fffafb #3a1650 #ffffff #e3c9ee #ffb938 #ff5a36 #35c9b5 #ff7fb6',s1='#7b3a78',s2='#4a2060',s3='#ff9d5c',s4='#e2341f',s5='#ffcf5e',s6='#fff2d8',s7='#27b3a2'),
 P('#120a1f #1f1330 #2a1b40 #f8ecff #b9a3cf #3e2b57 #ff9ecb #ff6a45 #1a0a12 #4a1c4e #ffc46b #ffc46b #24102e #0a0514 #2c1b42 #4a3363 #fff4ec #cbb4dc #ffb938 #ffb938 #24102e #160d25 #160d25 #1d0f33 #ffffff #d9c3ea #ffb938 #ff5a36 #35c9b5 #ff7fb6',s1='#1a0d30',s2='#2c1a4a',s3='#5b2350',s4='#ef3d25',s5='#ffc647',s6='#ffedc4',s7='#2fd0bd')),
'porcelain': (P('#edf2fa #ffffff #e2ebf8 #0e2350 #455c88 #c0d0e8 #1746b4 #1c46ad #ffffff #d6e3f9 #153a93 #14347f #ffffff #0c1f4d #1d3874 #3a5695 #ffffff #bccdec #a9c7ff #c4d8f8 #0e2350 #e2eaf5 #ffffff #ffffff #12307e #4a6296 #1c46ad #5f8be0 #1c46ad #5f8be0',s1='#ffffff',s2='#1c46ad',s3='#5f8be0',s4='#c4d8f8',s5='#12307e',s6='#ffffff',s7='#dbe7fa'),
 P('#07122c #0f1f45 #182b5a #eaf1ff #a0b5dc #29407a #9dc0ff #dfe9fb #10295f #1f3f8c #dce8ff #eaf1ff #0e2350 #040b1d #1a2f62 #34508f #ffffff #b5c8ea #a9c7ff #c4d8f8 #0e2350 #0a1735 #0a1735 #0c2460 #ffffff #b9ccf2 #ffffff #8db1f5 #ffffff #8db1f5',s1='#0c2460',s2='#8db1f5',s3='#4f78cf',s4='#1d3f8c',s5='#eaf1ff',s6='#0c2460',s7='#12307a')),
'ink': (P('#e9ebe6 #fafbf8 #e0e3dc #1d211f #525955 #c8cdc5 #25584e #b3271e #ffffff #d9ded6 #1d211f #2a2f2c #ffffff #1b1f1d #333936 #515955 #f6f7f3 #bcc4bf #b9d6cb #e3b94a #1d211f #dde1da #fafbf8 #f3f5f0 #1d211f #525955 #1d211f #6b746f #a4ada8 #b3271e',s1='#f3f5f0',s2='#c9d1cb',s3='#98a49d',s4='#5d6963',s5='#2a312d',s6='#b3271e',s7='#e4e8e1'),
 P('#0f1211 #1b1f1d #252a28 #eceee9 #a3aba6 #363c39 #a8d0c3 #c93a2f #ffffff #323935 #ffffff #eceee9 #1d211f #050706 #2a302d #48504c #f6f7f3 #b4bcb7 #b9d6cb #dfe4dc #1d211f #151918 #151918 #161a18 #eceee9 #a3aba6 #eceee9 #a4ada8 #6b746f #d8493d',s1='#161a18',s2='#222825',s3='#323a36',s4='#4b5650',s5='#8d9993',s6='#d8493d',s7='#1c211e')),
'cq': (P('#e4ecec #fbfefd #d8e4e4 #0c2329 #46606a #bdd0d1 #0b5f73 #a04a06 #ffffff #ffdf9e #6a3200 #0e3f4a #ffffff #08212a #143b47 #2f5c69 #f2fbfa #b3cdd2 #ffc24d #ffc24d #08212a #d5e1e1 #fbfefd #0d3b47 #ffffff #bfdade #ffc24d #ff8a3c #5fc7b8 #ffc24d',s1='#2c5f70',s2='#1f4a5a',s3='#ffb93f',s4='#7a3c16',s5='#ffe39a',s6='#5fae3f',s7='#123844'),
 P('#05131a #0c242e #143440 #e9f6f5 #97b7bf #24495a #7fdccb #ffb93f #241300 #14474f #ffd98a #ffc24d #08212a #020a0e #123340 #2a5666 #f2fbfa #accad0 #ffc24d #ffc24d #08212a #081b23 #081b23 #072530 #ffffff #b4d2d8 #ffc24d #ff8a3c #5fc7b8 #ffc24d',s1='#071e29',s2='#0f3341',s3='#ffb02e',s4='#66310f',s5='#ffe08a',s6='#6cc24a',s7='#04141b')),
'sz': (P('#eaedfb #fcfcff #dfe3f8 #141a45 #515a8c #c7cdec #1d50c8 #b81d70 #ffffff #ffd3e8 #8a0f52 #1b2a7a #ffffff #0f1540 #232d6b #434f96 #f5f7ff #bcc5ee #6fe3ff #6fe3ff #0f1540 #dde1f5 #fcfcff #1b2a7a #ffffff #c9d2f6 #5fe0ff #ff5fae #a58bff #5fe0ff',s1='#33459c',s2='#24337f',s3='#5fe0ff',s4='#ff5fae',s5='#dff8ff',s6='#a58bff',s7='#182463'),
 P('#080b22 #141a3d #1f2754 #edf0ff #a4aedb #343e78 #6fe3ff #52dcff #06122b #4a1c52 #ffc2df #6fe3ff #0f1540 #04061a #1d2656 #3c4786 #f5f7ff #b7c1ee #6fe3ff #6fe3ff #0f1540 #0c1130 #0c1130 #0f1545 #ffffff #c2ccf5 #5fe0ff #ff5fae #a58bff #5fe0ff',s1='#0c1138',s2='#1a225a',s3='#45d9ff',s4='#ff4fa6',s5='#e2f9ff',s6='#9678ff',s7='#070a26')),
}
def css():
    """The colours of a theme go on the page (data-skin) and on its tile in the list of themes (.tile[data-v=...])."""
    v = lambda d: ''.join('--%s:%s;' % x for x in d.items())
    o = '.tile[data-v=now]{--s1:#111419;--head:#111419;--headi:#ffffff;--lg1:#f3d03e;--lg2:#c4003a;--lg3:#00a03c;--lg4:#e0701a}\n'
    for k, (l, d) in T.items():
        o += ':root[data-skin=%s],.tile[data-v=%s]{%s}\n' % (k, k, v(l))
        o += '@media (prefers-color-scheme:dark){:root[data-skin=%s]:not([data-theme=light]),:root:not([data-theme=light]) .tile[data-v=%s]{%s}}\n' % (k, k, v(d))
        o += ':root[data-skin=%s][data-theme=dark],:root[data-theme=dark] .tile[data-v=%s]{%s}\n' % (k, k, v(d))
    return o

# ---------- drawings: 1400 x 104, the middle 340 is what a phone shows; repeated parts are drawn once (<use>) ----------
W, H, C = 1400, 104, 700
def svg(b): return f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{b}</svg>'
r = lambda x, y, w, h, f, e='': f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="var(--{f})"{" " + e if e else ""}/>'
p = lambda d, f, e='': f'<path d="{d}" fill="var(--{f})"{" " + e if e else ""}/>'
use = lambda i, x, y=0: f'<use href="#{i}" x="{x:g}"' + (f' y="{y:g}"' if y else '') + '/>'
def palace():
    o=r(0,0,W,H,'s1')+f'<circle cx="{C+128}" cy="26" r="13" fill="var(--s6)"/>'
    # wall with its tiled ridge, both sides
    o+=r(0,64,W,40,'s2')+r(0,98,W,6,'s7')+r(0,58,W,9,'s3')+r(0,56,W,3,'s4')
    o+=f'<path d="M5 67h{W}" stroke="var(--s4)" stroke-width="8" stroke-linecap="round" stroke-dasharray="0 10"/>'
    # hall: terrace, columns, beam, two roofs with raised corners
    o+=r(C-122,94,244,10,'s6')+r(C-104,52,208,42,'s2')+r(C-104,50,208,9,'s5')
    for i in range(9): o+=r(C-99+i*24.2,53,8,3,'s3')
    for i in range(8): o+=r(C-104+i*28.8,56,6,38,'s7')
    for i in (2,3,4): o+=r(C-94+i*28.8,64,17,30,'s7')+r(C-92+i*28.8,67,13,9,'s3','opacity=".75"')
    roof=lambda w,t,y,h:p(f'M{C-w} {y} Q{C-w+20} {y-3} {C-t} {y-h} L{C+t} {y-h} Q{C+w-20} {y-3} {C+w} {y} L{C+w-6} {y+5} Q{C} {y+1} {C-w+6} {y+5} Z','s3')+p(f'M{C-w+6} {y+5} Q{C} {y+1} {C+w-6} {y+5} L{C+w-14} {y+8} Q{C} {y+4} {C-w+14} {y+8} Z','s4')
    o+=roof(134,92,46,14)+r(C-76,24,152,10,'s5')+r(C-76,24,152,3,'s7')+roof(106,62,22,14)+r(C-64,5,128,4,'s4')
    for s in (-1,1): o+=p(f'M{C+s*64} 9 q{s*2} -8 {s*7} -7 q{-s*3} 2 {-s*1} 7 Z','s4')
    o+='<path d="'+''.join(f'M{C+i*5.6:g} 9L{C+i*8.6:g} 19' for i in range(-10,11))+''.join(f'M{C+i*6.2:g} 33L{C+i*8:g} 43' for i in range(-14,15))+'" stroke="var(--s4)" opacity=".6"/>'
    return svg(o)
def lantern(x,y,s=1): return f'<g transform="translate({x:g} {y:g}) scale({s})"><path d="M0 -14V-9" stroke="var(--s5)" stroke-width="1.4"/><rect x="-5" y="-10" width="10" height="3" fill="var(--s5)"/><ellipse rx="12" ry="8.5" fill="var(--s4)"/><ellipse rx="5" ry="8.5" fill="var(--s5)" opacity=".45"/><rect x="-5" y="7" width="10" height="3" fill="var(--s5)"/><path d="M0 10v7" stroke="var(--s5)" stroke-width="2"/></g>'
def market():
    o='<defs><g id="ln">'+lantern(0,0,.82)+'</g></defs>'+r(0,0,W,H,'s1');lit=''
    hs=[52,66,44,72,58,80,49,63,70,46,60,76,54,68]
    for i in range(20):
        x=i*70;h=hs[i%14];o+=r(x,H-h,66,h,'s2')
        for a in range(4):
            for b in range(3):
                if (i*7+a*3+b*5)%4==0:lit+=f'M{x+9+a*14} {H-h+8+b*13}h6v7h-6z'
    o+=p(lit,'s5','opacity=".55"')+r(0,92,W,12,'s3')
    names=['烧烤','糖水','肠粉','奶茶','海鲜','串串','凉茶','牛杂','煎饺','炒粉'];cols=[('s4','s6'),('s7','s6'),('s4','s5'),('s7','s5')]
    for i in range(12):
        x=C-60+(i-5)*124+(0);a,b=cols[i%4]
        o+=r(x+5,62,110,42,'s2')+r(x+5,62,110,24,'s5','opacity=".9"')+r(x+5,84,110,20,a)+r(x+5,82,110,4,b)
        o+=f'<text x="{x+60}" y="80" text-anchor="middle" font-size="15" font-weight="800" fill="var(--s2)">{names[i%10]}</text>'
        for q,f in ((0,a),(1,b)): o+=p(''.join(f'M{x+j*15:g} 50h15v9a7.5 6 0 0 1 -15 0z' for j in range(q,8,2)),f)
    # the string of lanterns
    for k in range(-5,6):
        x0=C+k*130-65;o+=f'<path d="M{x0} 2 Q{x0+65} 26 {x0+130} 2" fill="none" stroke="var(--s6)" stroke-width="1.3"/>'
        for t in (.2,.5,.8): o+=use('ln',x0+130*t,2+48*t*(1-t)+14)
    return svg(o)
def porcelain():
    flower=''.join(f'<path transform="translate(30 40) rotate({a})" d="M0 0C-7 -8 -5 -17 0 -21C5 -17 7 -8 0 0Z" fill="var(--{"s2" if a%68 else "s5"})" stroke="var(--s1)" stroke-width="1.3"/>' for a in (-68,-34,0,34,68))+'<circle cx="30" cy="39" r="3.6" fill="var(--s4)"/><circle cx="90" cy="31" r="5.5" fill="var(--s4)" stroke="var(--s2)" stroke-width="2"/><circle cx="90" cy="31" r="1.8" fill="var(--s2)"/>'
    leaves=''.join(f'<path transform="translate({x} {y}) rotate({a}) scale(.72)" d="M0 0C6 -9 17 -9 23 0C17 5 6 5 0 0Z" fill="var(--s3)"/>' for x,y,a in ((14,20,-120),(26,12,-60),(46,20,30),(74,53,60),(88,60,120),(104,52,-20)))
    wave=''.join(f'<circle r="{R}" fill="var(--{f})"/>' for R,f in ((15,'s2'),(12.4,'s1'),(9.6,'s3'),(7,'s1'),(4,'s2')))
    o='<defs><g id="pv"><path d="M0 36c30 -34 60 -34 60 0s30 34 60 0" fill="none" stroke="var(--s2)" stroke-width="2.4" stroke-linecap="round"/>'+leaves+flower+'</g><g id="pw">'+wave+'</g><g id="pr">'+''.join(use('pw',i*28) for i in range(-1,52))+'</g></defs>'+r(0,0,W,H,'s1')
    return svg(o+''.join(use('pv',C+(i-6)*120) for i in range(12))+''.join(use('pr',14*(q%2),90+q*11) for q in range(3)))
def ink():
    o='<defs>'+''.join(f'<linearGradient id="ik{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--s{i})"/><stop offset="1" stop-color="var(--s1)"/></linearGradient>' for i in (2,3,4))+'</defs>'+r(0,0,W,H,'s1')
    o+=f'<circle cx="{C-108}" cy="27" r="14" fill="var(--s6)"/>'
    def hills(seed,n,lo,hi,w,f,base):
        s='';
        for i in range(n):
            x=(i+.5)*W/n+((i*seed)%37-18);h=lo+(i*seed*7)%(hi-lo);a=w*(.8+((i*seed*3)%10)/22)
            s+=f'M{x-a:g} {base} C{x-a*.62:g} {base-h*.25:g} {x-a*.5:g} {base-h:g} {x-a*.06:g} {base-h:g} S{x+a*.4:g} {base-h*.42:g} {x+a:g} {base} Z '
        return f'<path d="{s}" fill="url(#ik{f})"/>'
    o+=hills(13,17,40,74,62,2,92)+hills(29,13,34,66,58,3,97)+hills(41,8,26,50,66,4,101)
    o+=r(0,90,W,14,'s7')
    for i in range(24): o+=f'<path d="M{i*62+(i*17)%30} {94+(i*5)%8} h{18+(i*7)%20}" stroke="var(--s3)" stroke-width="1" opacity=".7"/>'
    # raft and fisherman with a cormorant
    x=C+58;o+=f'<path d="M{x-34} 93 q34 7 70 -3 l3 -2 q-36 7 -72 3Z" fill="var(--s5)"/><path d="M{x} 92 l1 -14 q4 -6 8 0 l2 14Z" fill="var(--s5)"/><path d="M{x-6} 78 L{x+5} 70 L{x+16} 78Z" fill="var(--s5)"/><path d="M{x+17} 96 L{x+6} 58" stroke="var(--s5)" stroke-width="1.6"/><path d="M{x-24} 92 q-1 -8 3 -10 l4 -1 -3 3 q3 5 -1 8Z" fill="var(--s5)"/>'
    # seal, inside the narrowest card
    x=C+132;o+=f'<rect x="{x}" y="14" width="24" height="24" rx="3" fill="var(--s6)"/><text x="{x+12}" y="31" text-anchor="middle" font-size="16" font-weight="700" font-family="\'Songti SC\',\'Noto Serif SC\',serif" fill="var(--s1)">山</text>'
    for k,(bx,by) in enumerate(((C-20,18),(C-6,24),(C+8,16))): o+=f'<path d="M{bx-6} {by} q3 -4 6 0 q3 -4 6 0" fill="none" stroke="var(--s5)" stroke-width="1.5"/>'
    return svg(o)
def wins(x,y,w,h,k,f='s5',dx=8,dy=8,a=.75):
    d=''
    for i in range(int(w//dx)):
        for j in range(int(h//dy)):
            if (i*5+j*3+k*7+i*j)%4<2: d+=f'M{x+2+i*dx:g} {y+3+j*dy:g}h3.6v3.6h-3.6z'
    return f'<path d="{d}" fill="var(--{f})" opacity="{a}"/>'
def cq():
    o='<defs><linearGradient id="cg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="var(--s3)" stop-opacity=".45"/><stop offset="1" stop-color="var(--s3)" stop-opacity="0"/></linearGradient></defs>'+r(0,0,W,H,'s1')
    # towers up the hill
    hs=[50,66,42,74,58,80,48,70,62,84,54,68]
    for i in range(36):
        x=i*40-8;h=hs[i%12];o+=r(x,92-h,33,h,'s2')+wins(x,92-h,33,h-6,i,a=.4)
    o+='<rect x="0" y="22" width="1400" height="70" fill="url(#cg)"/>'
    # a cable-stayed bridge on each side (seen on wide screens)
    for bx in (C-400,C+430):
        o+=r(bx-190,74,380,5,'s4')+r(bx-190,72,380,2,'s3')+p(f'M{bx-5} 90 L{bx-2} 8h4L{bx+5} 90Z','s4')
        o+='<path d="'+''.join(f'M{bx} {14+a*5}L{bx+s*(30+a*26)} 73' for a in range(6) for s in(-1,1))+'" stroke="var(--s3)" stroke-width="1" opacity=".8"/>'
    # Hongya Cave: houses on stilts, one above the other
    L=C-172
    tiers=[(0,152,74),(20,126,58),(8,104,42),(34,84,26),(42,40,11)]
    for a,(dx,w,y) in enumerate(tiers):
        x=L+dx;o+=r(x+4,y+4,w-8,16,'s4')
        n=int((w-14)//11)
        o+='<path d="'+''.join(f'M{x+8+i*11:g} {y+8}h7v8h-7z' for i in range(n))+'" fill="var(--s5)"/>'+r(x+2,y+17,w-4,1.8,'s3')
    for a,(dx,w,y) in enumerate(tiers):
        x=L+dx;o+=p(f'M{x-7} {y+1}q6 1 11 -5h{w-8}q5 6 11 5q-3 5 -9 5h{-(w-4)}q-6 0 -9 -5z','s7')+f'<path d="M{x-7} {y+1.5}q3 5 9 5h{w-4}q6 0 9 -5" fill="none" stroke="var(--s3)" stroke-width="1.8"/>'
    # the train that goes through a block of flats
    bx=C+62;o+=r(C-2,62,800,6,'s7')+r(C-2,62,800,1.6,'s3')
    for x in (C+12,C+38,C+154,C+190,C+230): o+=r(x,68,6,26,'s7')
    for tx in (C+6,C+136):
        o+=f'<rect x="{tx}" y="44" width="58" height="19" rx="6" fill="var(--s6)"/>'+r(tx+4,56.5,50,2,'s5')
        for q in range(4): o+=f'<rect x="{tx+6+q*12.4:g}" y="47.5" width="9" height="6.5" rx="1.2" fill="var(--s5)"/>'
    # the block stands over the train: dark mouths where it goes in and comes out, a lit platform between
    o+=r(bx-4,38,84,30,'s7')+r(bx,4,76,36,'s4')+r(bx,66,76,28,'s4')+r(bx-2,2,80,4,'s7')+wins(bx+3,8,72,30,2,dx=9,dy=7.5,a=.95)+wins(bx+3,69,72,22,5,dx=9,dy=7.5,a=.95)
    o+=r(bx+5,45,66,15,'s5')+''.join(r(bx+5+q*13.2-1,45,2,15,'s4') for q in range(1,5))+r(bx,62,76,4,'s3')
    # the river, with the lights in it
    o+=r(0,92,W,12,'s7')
    o+='<path d="'+''.join(f'M{L+4+i*9} {94+(i*5)%6}h{4+(i*3)%5}' for i in range(17))+''.join(f'M{i*37+(i*13)%20} {95+(i*3)%7}h{6+(i*7)%10}' for i in range(38))+'" stroke="var(--s3)" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>'
    return svg(o)
def sz():
    g=lambda i,a,b:f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--{a})"/><stop offset="1" stop-color="var(--{b})"/></linearGradient>'
    o='<defs>'+g('z1','s3','s6')+g('z2','s4','s6')+g('z3','s6','s2')+'</defs>'+r(0,0,W,H,'s1')
    # beams of the light show
    for x,a,f in ((C-60,-34,'s3'),(C-60,26,'s4'),(C+94,-22,'s6'),(C+94,38,'s3'),(C-330,20,'s4'),(C+360,-24,'s6')): o+=f'<path d="M{x} 92L{x+a*1.9-9} 0h18Z" fill="var(--{f})" opacity=".16"/>'
    hs=[34,48,40,58,30,52,44,62,38,54]
    for i in range(40):
        x=i*36-6;h=hs[i%10];o+=r(x,90-h,31,h,'s2')+wins(x,90-h,31,h-5,i,a=.45)
    def tower(x,w,h,top,f,k):
        y=90-h;d={'taper':f'M{x-w} 90L{x-w*.72:g} {y+16}L{x-3} {y}h6L{x+w*.72:g} {y+16}L{x+w} 90Z','curve':f'M{x-w} 90V{y+22}Q{x-w} {y} {x} {y}Q{x+w} {y} {x+w} {y+22}V90Z','bud':f'M{x-w*.8:g} 90C{x-w*1.25:g} {y+44} {x-w*.6:g} {y+14} {x} {y}C{x+w*.6:g} {y+14} {x+w*1.25:g} {y+44} {x+w*.8:g} 90Z','flat':f'M{x-w} 90V{y}h{2*w}V90Z'}[top]
        s=f'<path d="{d}" fill="var(--s7)" stroke="url(#{f})" stroke-width="2"/>'
        return s
    # Ping An tower, KK100, Diwang, Spring Bamboo
    m=o;o='';c0=0
    if True:
        o+=tower(c0-60,17,80,'taper','z1',1)+f'<path d="M{c0-60} 10V1" stroke="var(--s5)" stroke-width="1.8"/>'+'<path d="'+''.join(f'M{c0-60-13+t*.0:g} {30+t*9}h26' for t in range(7))+f'M{c0-66} 22V90M{c0-54} 22V90" stroke="url(#z1)" stroke-width="1.6" fill="none"/>'
        o+=tower(c0-104,15,58,'curve','z2',2)+'<path d="'+''.join(f'M{c0-116} {48+t*7}h24' for t in range(6))+'" stroke="var(--s4)" stroke-width="1.6" opacity=".9"/>'
        o+=tower(c0-12,14,54,'flat','z2',3)+f'<path d="M{c0-18} 36V20M{c0-6} 36V20" stroke="var(--s5)" stroke-width="1.8"/>'+wins(c0-25,38,27,48,4,'s4',a=.95)
        o+=tower(c0+32,15,64,'bud','z1',4)+'<path d="'+''.join(f'M{c0+32} 28Q{c0+32+q*1.4:g} 55 {c0+32+q:g} 90' for q in (-8,-3,3,8))+'" stroke="var(--s3)" stroke-width="1.2" fill="none" opacity=".85"/>'
        o+=r(c0+62,58,26,32,'s7')+wins(c0+62,58,26,30,6,'s3',a=.9)+r(c0-154,52,28,38,'s7')+wins(c0-154,52,28,36,1,'s6',a=1)
        # the big wheel by the bay
        x,y,R=c0+130,50,35
        o+=f'<path d="M{x} {y}L{x-17} 91M{x} {y}L{x+17} 91" stroke="var(--s5)" stroke-width="2.4"/><circle cx="{x}" cy="{y}" r="{R}" fill="none" stroke="var(--s4)" stroke-width="2.6"/><circle cx="{x}" cy="{y}" r="{R-6}" fill="none" stroke="var(--s6)" stroke-width="1.4"/><path d="'+''.join(f'M{x} {y}L{x+R*cos(t*pi/8):.1f} {y+R*sin(t*pi/8):.1f}' for t in range(16))+'" stroke="var(--s6)" stroke-width="1"/>'+''.join(f'<circle cx="{x+R*cos(t*pi/8):.1f}" cy="{y+R*sin(t*pi/8):.1f}" r="2.7" fill="var(--{"s3" if t%2 else "s5"})"/>' for t in range(16))+f'<circle cx="{x}" cy="{y}" r="4" fill="var(--s5)"/>'
    o=m+'<defs><g id="zs">'+o+'</g></defs>'+''.join(use('zs',C+q) for q in (-520,0,520))+r(0,90,W,14,'s7')+r(0,90,W,1.6,'s3')
    for f,k in (('s3',0),('s4',1),('s6',2)): o+='<path d="'+''.join(f'M{i*42+k*14+(i*11)%13} {95+(i*3+k*2)%7}h{7+(i*5)%12}' for i in range(34))+f'" stroke="var(--{f})" stroke-width="1.7" stroke-linecap="round" opacity=".85"/>'
    return svg(o)
def scenes(): return dict(palace=palace(), market=market(), porcelain=porcelain(), ink=ink(), cq=cq(), sz=sz())
if __name__ == '__main__':
    for k, v in scenes().items(): print(k, len(v))
