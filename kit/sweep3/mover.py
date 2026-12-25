"""The depth sweep's mover. Each entry: port -> dict(at=(lat,lon), fig=None or new figure, fix="appended to the mark's note",
note="the port file's own note", says=[(old,new)], port=[(old,new)], feat=[(old,new)]). Every replacement must be found exactly once."""
import re,sys,glob,textwrap,os
from decimal import Decimal
def fblock(s,fid):
    i=re.search(rf"^( *)- id: {re.escape(fid)}$",s,re.M); m=re.search(r"^ *- id: ",s[i.end():],re.M); j=i.end()+m.start() if m else len(s)
    return i.start(),j," "*(len(i.group(1))+2)
def once(t,o,n,w):
    assert t.count(o)==1,(w,o[:90],t.count(o)); return t.replace(o,n)
def q(x): return f"{x:g}"
def move(root,M):
    sys.path.insert(0,root); import yaml
    feats={p:open(p,encoding="utf-8").read() for p in glob.glob(root+"/data/charts/features/*.yaml")}
    for port,e in M.items():
        pf=f"{root}/data/ports/{port}.yaml"; P=open(pf,encoding="utf-8").read(); d=yaml.safe_load(P); fid=d["anchorage"]["feature"]
        fp=next(p for p,s in feats.items() if re.search(rf"^ *- id: {re.escape(fid)}$",s,re.M)); s=feats[fp]; i,j,ind=fblock(s,fid); t=s[i:j]
        la,lo=e["at"]; t,n=re.subn(rf"^{ind}lat_deg: -?[\d.]+",f"{ind}lat_deg: {la:.5f}",t,flags=re.M); assert n==1
        t,n=re.subn(rf"^{ind}lon_deg: -?[\d.]+",f"{ind}lon_deg: {lo:.5f}",t,flags=re.M); assert n==1
        old=re.search(rf"^{ind}depth_fathoms: ([\d.]+)",t,re.M).group(1)
        if e.get("fig") is not None: t=once(t,f"{ind}depth_fathoms: {old}",f"{ind}depth_fathoms: {q(e['fig'])}",port)
        for o,n in e.get("says",[])+e.get("feat",[]): t=once(t,o,n,port)
        m=re.search(rf"^{ind}fix: (.*)$",t,re.M); add=e["fix"]
        if m:
            v=m.group(1); c=v[0] if v[0] in "'\"" else ""
            if not c: v="'"+v.replace("'","''")+"'"; c="'"
            t=t[:m.start(1)]+v[:-1]+"; "+(add.replace("'","''") if c=="'" else add)+c+t[m.end(1):]
        else:
            w=[x for x in re.finditer(rf"^{ind}(?:says|bottom|source): .*$",t,re.M)][-1]; t=t[:w.end()]+f"\n{ind}fix: '"+add.replace("'","''")+"'"+t[w.end():]
        feats[fp]=s[:i]+t+s[j:]
        # the port's file: each spot that names the mark
        out=[]; k=0; top=re.split(r"(?m)^(?=[a-z_]+:)",P); moved=0
        for part in top:
            if re.match(r"(outer_road|anchorage|mooring):",part) and re.search(rf"^  feature: {re.escape(fid)}\b",part,re.M):
                part,a=re.subn(r"^(  lat_deg: )-?[\d.]+",rf"\g<1>{la:.5f}",part,flags=re.M); part,b=re.subn(r"^(  lon_deg: )-?[\d.]+",rf"\g<1>{lo:.5f}",part,flags=re.M); assert a==b<=1; moved+=1
                if e.get("fig") is not None and re.search(rf"^  depth_fathoms: {re.escape(old)}\b",part,re.M): part=re.sub(rf"^(  depth_fathoms: ){re.escape(old)}\b",rf"\g<1>{q(e['fig'])}",part,flags=re.M)
            out.append(part)
        P="".join(out)
        for o,n in e.get("port",[]): P=once(P,o,n,port)
        note="\n".join(textwrap.wrap("The mark, read against its pilot (package 147, the depth sweep). "+e["note"],98,initial_indent="# ",subsequent_indent="# ",break_long_words=False,break_on_hyphens=False))
        h=re.search(rf"^id: {re.escape(port)}$",P,re.M); before=P[:h.start()].rstrip("\n"); P=before+"\n#\n"+note+"\n\n"+P[h.start():]
        open(pf,"w",encoding="utf-8").write(P); yaml.safe_load(P); print(port,fid,"spots",moved,"figure",old,"->",q(e["fig"]) if e.get("fig") is not None else old)
    for p,s in feats.items():
        yaml.safe_load(s); open(p,"w",encoding="utf-8").write(s)
