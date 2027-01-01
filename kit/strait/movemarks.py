import re
p='data/charts/features/strait.yaml'; s=open(p,encoding='utf-8').read()
M="the land model's ground (package 147, the Strait's step)"
D={
'tarifa-island':(36.0028,-5.6096,"the isle's middle, by "+M),
'tarifa-island-tower':(36.0010,-5.6100,"the isle's low south-east part, as Tofiño says, by "+M),
'tarifa-light':(36.0010,-5.6100,"the tower's own place on the isle, by "+M),
'marroquina':(36.0003,-5.6122,"Tofiño's half a musket shot SW of the tower; awash; a cable off the isle's shore as the chart now has it"),
'santa-catalina-tarifa':(36.0093,-5.6071,"the little hill itself, 12 m in "+M+"; the encyclopaedia's 'Castillo de Santa Catalina' (es, read 2027-01-01)"),
'guadalmesi-point':(36.0378,-5.5172,"the point within 500 m of Tofiño's bearing and distance from the isle, by "+M),
'acebuche-point':(36.0514,-5.4688,"the point nearest Tofiño's bearing and distance from Guadalmesí, by "+M),
'frayle-point':(36.0531,-5.4604,"Tofiño's bearing and distance from the western Acebuche, by "+M),
'san-garcia-tower':(36.1069,-5.4335,"Tofiño's bearing and distance from Punta Carnero, on the front's height by "+M),
'punta-mala':(36.1736,-5.3728,"the encyclopaedia's 'Fuerte de Punta Mala' (es, read 2027-01-01), on the height by "+M),
'fort-san-felipe':(36.1606,-5.3553,"the western end of the lines on Faden's plan of 1781, as the chart's own file of Gibraltar fits it"),
'fort-santa-barbara':(36.1595,-5.3392,"the eastern end of the lines on Faden's plan of 1781, and N 84° W of San Felipe as Tofiño says"),
'gibraltar-rock':(36.1255,-5.3439,"the Rock's crest at its highest in the land model (package 147, the Strait's step)"),
'old-mole':(36.1462,-5.3559,"on the mole, by Faden's plan of 1781, as the chart's own file of Gibraltar fits it"),
'new-mole':(36.1261,-5.3561,"on the mole, by Faden's plan of 1781, as the chart's own file of Gibraltar fits it"),
'europa-point':(36.1095,-5.3464,"the point's south end, by "+M),
'europa-light':(36.1099,-5.3450,"the encyclopaedia's 'Europa Point Lighthouse' (en, read 2027-01-01), 30 m inland of its place to stand on the chart's ground"),
'devils-tower':(36.1467,-5.3417,"the encyclopaedia's 'Devil's Tower' (en, read 2027-01-01), on the sand under the Rock's north-east end as Faden draws it"),
'cape-spartel':(35.7894,-5.9225,"the cape by "+M),
'fraylecillo':(35.7974,-5.8994,"Tofiño's distance from the cape, close to the land by "+M),
'tangier-point':(35.7900,-5.8130,None),
'cape-malabata':(35.8176,-5.7478,"the point by "+M),
'alcazar-point':(35.8440,-5.5612,"the steep point west of the river, by "+M),
'cires-point':(35.9065,-5.4819,"the point by "+M),
'perejil':(35.9134,-5.4180,"the isle's middle, by "+M+"; the encyclopaedia's 'Isla de Perejil' (es, read 2027-01-01) agrees to 80 m"),
'punta-leona':(35.9205,-5.4022,"the point's end, by "+M+" and the French survey of 1855"),
'torre-blanca':(35.9166,-5.3656,"'Blanca Point' on the French survey of 1855, as the chart's own file of Ceuta fits it"),
'the-acho':(35.8959,-5.2904,"'Fort Acho' on the French survey of 1855, as the chart's own file of Ceuta fits it"),
'almina-light':(35.8994,-5.2810,"the light on the French survey of 1855, as the chart's own file of Ceuta fits it"),
'santa-catalina-ceuta':(35.9060,-5.2888,"the point's end, by the French survey of 1855 and "+M),
'cape-negro':(35.6850,-5.2745,"the cape by "+M),
'camarinal-point':(36.0896,-5.8118,"the cape now called de Gracia, where the light stands, by "+M),
'pena-tower':(36.0558,-5.6531,"the rock at the sierra's foot half a mile from Tofiño's bearing and distance, by "+M),
'carbonera':(36.2070,-5.3601,"the sierra's highest in the land model, 304 m, 3 1/2 miles north of the Rock's north end (package 147, the Strait's step)"),
'trafalgar-tower':(36.1829,-6.0343,None),
}
L=s.split('\n'); i=0; done=set(); cur=None; out=[]
for l in L:
    m=re.match(r'  - id: (\S+)',l)
    if m: cur=m[1]
    if cur in D:
        la,lo,fx=D[cur]
        if l.startswith('    lat_deg:'): l=f'    lat_deg: {la:.4f}'; done.add(cur)
        elif l.startswith('    lon_deg:'): l=f'    lon_deg: {lo:.4f}'
        elif l.startswith('    fix:') and fx: l='    fix: "'+fx+'"'; done.add(cur+'!')
    out.append(l)
for k,(a,b,fx) in D.items():
    if k not in done: print('no',k)
    if fx and k+'!' not in done: print('no fix line',k)
open(p,'w',encoding='utf-8').write('\n'.join(out))
