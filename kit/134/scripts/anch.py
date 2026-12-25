import json,sys
for f in sys.argv[1:]:
    d=json.load(open(f)); print("==",f.split("/")[-1])
    for a in d["anchorings"]:
        t=a[4]
        if a[2] in("standing.book_loaded","standing.book_unloaded","captain.state","sail.within_hail","evolution.short_handed","standing.held"): continue
        if "anchor" not in t: continue
        print("  ",a[0],a[1],"|",a[2],"|",a[3],"|",t[:130],a[6:])
