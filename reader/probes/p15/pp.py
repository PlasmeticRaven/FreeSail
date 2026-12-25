from meas import *
for n in ("xebec","polacre-of-war","tartane","lugger","frigate-36","seventy-four"):
    w=world(ship=n,pos=(37.,-.5)); g=ask(w,"0",deck=True)[1]["ship"]; print(n,stand(g),stand(g,True))
