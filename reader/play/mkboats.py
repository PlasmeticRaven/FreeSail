import re,glob
SH={"cutter":["the boat","the punt"],"merchant-brig":["the long-boat","the jolly boat"],"topsail-schooner":["the long-boat","the yawl"],"bilander":["the long-boat"],"smack":["the boat"],
"corvette-20":["the launch","the cutter","the jolly boat"],"polacre-of-war":["the long-boat","the jolly boat"],"frigate-36":["the launch","the barge","the pinnace","the first cutter","the second cutter","the jolly boat"],
"seventy-four":["the launch","the barge","the pinnace","the first cutter","the small cutter"],"three-decker":["the launch","the second launch","the barge"],"hermaphrodite-brig":["the long-boat","the yawl"]}
Y='''name: Her boats
seed: 7
start: 1805-06-12T10:00
position: {{lat_deg: 50.120, lon_deg: -5.020}}
region: channel-west
nation: britain
ship: {{file: data/ships/{s}.yaml, name: Bess, heading_deg: 200, glass: true}}
wind: {{from_deg: 270, knots: {kn}, gustiness: 0.0, variability: 0.0}}
papers:
  chart: {{year: 1804}}
  almanac: 1805
ports: [falmouth, plymouth, brest]
ships:
  - {{id: nancy, description: merchant brig, name: Nancy, nation: britain, position: {{lat_deg: 50.126, lon_deg: -5.020}}, goal: "in company with the ship", intent: "bound for Falmouth", colours: shown, heading_deg: 200}}
orders:
  - set plain sail
  - heave to
'''
def main():
    for s,bs in SH.items():
        open(f"b-{s}.yaml","w").write(Y.format(s=s,kn=6)); open(f"c-{s}.yaml","w").write(Y.format(s=s,kn=0.5).replace("  - set plain sail\n  - heave to\n","  - take in all sail\n").replace('orders:\n  - take in all sail\n',''))
        L=[f"#! --scenario reader/play/b-{s}.yaml",f"## {s}: each boat by her name, out, away, back","tick 600","the boats","go to the boat","where am I","come alongside","tick 60","the boat"]
        for b in bs:
            L+=[f"go to {b}","where am I","give way","pull for SE","tick 300","the speed","where am I","return to the ship","tick 420","come alongside","tick 300","where am I","the boat"]
        o=bs[-1]; L+=["## a second boat while one is out","go to the boat","go to "+o,"pull for SE","tick 60","go to "+o,"come alongside","tick 200"]
        L+=["tow the boat astern","go to "+o,"hoist in the boat","tick 400","the boat"]
        open(f"b-{s}.txt","w").write("\n".join(L)+"\n")
        C=[f"#! --scenario reader/play/c-{s}.yaml",f"## {s}: a calm, towed by the boat","tick 60","the speed","tow her with the boat to the NE","the boat","tick 600","the speed","the heading","tick 900","the speed","where am I","the people","steer SE","tick 900","the heading","the speed","the boat","tow her with "+bs[-1]+" to the N","cast off the tow","the boat alongside","tick 300","the boat","tow her with the boat","tick 300","the speed"]
        open(f"c-{s}.txt","w").write("\n".join(C)+"\n")
if __name__=='__main__': main()
