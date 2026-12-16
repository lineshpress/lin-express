import re, sys, os, json
def clean_zh(s):
    s = re.sub(r"\{\{small\|[^{}]*\}\}", "", s)
    s = re.sub(r"[{}\[\]'|]|lang|zh-cn|zh-hans|zh|large", "", s)
    return s.strip()
def parse(path):
    txt = open(path).read()
    tables=[]; cur=None; depth=0
    for line in txt.split("\n"):
        if line.startswith("{|"):
            depth+=1
            if depth==1: cur={"rows":[[]]}
            continue
        if line.startswith("|}"):
            depth-=1
            if depth==0 and cur:
                tables.append(cur); cur=None
            continue
        if cur is not None:
            if line.startswith("|-"): cur["rows"].append([line] if re.search(r"lightgr[ae]y|#d3d3d3|#dcdcdc|silver", line.lower()) else [])
            else: cur["rows"][-1].append(line)
    out=[]
    for t in tables:
        segs=[[]]
        for r in t["rows"]:
            body="\n".join(r)
            m=re.search(r"\{\{stl\|[^|}]+\|([^}|]+)",body) or re.search(r"^\|\s*(style=[^|]*\|)?\s*'*\[\[[^\]]+\]\]",body,re.M)
            if not m:
                if re.search(r"colspan", body) and segs[-1]: segs.append([])
                continue
            # ensure the stl is a station-name cell (line start)
            namecell = [l for l in r if re.match(r"^\|\s*(style=[^|]*\|)?\s*'*(\{\{stl|\[\[(?!File:|Image:)[^\]]*(station|Station)[^\]]*\]\])", l)]
            if not namecell: 
                continue
            mm=re.search(r"\{\{stl\|[^|]+\|([^}|]+)", namecell[0]) or re.search(r"\[\[(?:[^\]|]*\|)?([^\]|]+)\]\]", namecell[0])
            name=mm.group(1).strip()
            zm=re.search(r"\{\{lang\|zh[^|]*\|(.+)", body)
            zh=clean_zh(zm.group(1).split("\n")[0]) if zm else ""
            flags=[]
            low=body.lower()
            if re.search(r"under construction|planned|u/c|\buc=1\b.*" , low) and "uc=1" not in namecell[0]: pass
            if "''" in namecell[0]: flags.append("ITALIC")
            if re.search(r"lightgr[ae]y|#d3d3d3|#dcdcdc|#ddd\b|#ccc\b|#eee\b|#c0c0c0|silver", low): flags.append("GREY")
            if re.search(r"under construction|not yet open|planned|reserved", low): flags.append("UC?")
            segs[-1].append((name,zh,flags))
        segs=[s for s in segs if s]
        if segs: out.append(segs)
    return out
if __name__=="__main__":
 for p in sys.argv[1:]:
    print("=====", os.path.basename(p))
    for ti,t in enumerate(parse(p)):
        for si,s in enumerate(t):
            print(f" T{ti}S{si}:", " | ".join(f"{n}/{z}"+("["+",".join(f)+"]" if f else "") for n,z,f in s))

def rows_with_dist(path):
    """Return segments as lists of dict(en, zh, cum, inter, flags)."""
    txt=open(path).read()
    res=[]
    for t in parse(path):
        res.append([[dict(en=n,zh=z,flags=f) for n,z,f in s] for s in t])
    # distances: scan rows again
    dist={}
    rows=re.split(r"\n\|-", txt)
    for r in rows:
        m=re.search(r"^\|\s*(?:style=[^|]*\|)?\s*'*\{\{stl\|[^|}]+\|([^}|]+)", r, re.M)
        if not m: continue
        nums=re.findall(r"^\|\s*(?:style=[^|]*\|)?\s*(\d+\.\d+)\s*$", r, re.M)
        if nums: dist.setdefault(m.group(1), [float(x) for x in nums])
    return res, dist
