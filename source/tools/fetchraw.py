import sys, urllib.request, urllib.parse, os, time, re
out = sys.argv[1]
for t in sys.argv[2:]:
    t = t.replace("_", " ")
    fn = os.path.join(out, t.replace(" ","_").replace("/","-")+".wiki")
    if os.path.exists(fn): continue
    title=t
    for hop in range(3):
        url = "https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title":title,"action":"raw"})
        txt=None
        for attempt in range(4):
            time.sleep(2 + attempt*15)
            try:
                txt = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"metro-data-script/1.0 (offline transit guide)"}), timeout=40).read().decode()
                break
            except Exception as e:
                print("retry", title, e, flush=True)
                if "404" in str(e): break
        if txt is None: print("FAIL", t); break
        m = re.match(r"#REDIRECT\s*\[\[([^\]#]+)", txt, re.I)
        if m: title=m.group(1); continue
        open(fn,"w").write(txt); print("OK", t, "->", title, len(txt), flush=True); break
