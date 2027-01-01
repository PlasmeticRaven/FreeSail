from lib import *
# what the officer says to the captain | the captain's words | what a captain meant: y leave / n none | the order
A=[
('ask the captain may I tack ship?','Aye','y','tack ship'),('ask the captain may I tack ship?','Yes, sir','y','tack ship'),('ask the captain permission to shorten sail, sir','Aye','y','shorten sail'),
('ask the captain permission to take in the royals, sir','Make it so','y','take in the royals'),('ask the captain if I may set the royals','Very well','y','set the royals'),('ask the captain leave to heave the lead','Do so','y','heave the lead'),
('ask the captain shall I steer west?','Carry on','y','steer west'),('say to the captain I should like to set the royals','Aye','y','set the royals'),('say to the captain with your leave I shall tack ship','Very well','y','tack ship'),
('ask the captain may I tack ship?','Once','y','tack ship'),('ask the captain may I tack ship?','Yes, once','y','tack ship'),('ask the captain may I tack ship?','Aye, at once','y','tack ship'),('ask the captain may I tack ship?','By all means','y','tack ship'),('ask the captain may I tack ship?','You may','y','tack ship'),
('ask the captain may I tack ship?','No','n','tack ship'),('ask the captain may I tack ship?','Wait','n','tack ship'),('ask the captain may I tack ship?','Aye, when the tide serves','n','tack ship'),('ask the captain may I tack ship?','Not on any account','n','tack ship'),('ask the captain may I tack ship?','Why?','n','tack ship'),('ask the captain may I tack ship?','Yes? What for?','n','tack ship'),('ask the captain may I tack ship?','Yes, yes, but call me first','n','tack ship'),
# a report, or a question that asks no leave
('say to the captain the hands are ready to tack ship','Very well','?','tack ship'),
('say to the captain Mr Harvey wishes to set the royals','Very well','?','set the royals'),
('say to the captain the frigate is about to tack ship','Very well','n','tack ship'),
('say to the captain the enemy has begun to set the royals','Very well','n','set the royals'),
('ask the captain did you order the hands to take in the royals?','Yes','n','take in the royals'),
('ask the captain shall I call you before we tack ship?','Yes','n','tack ship'),
('ask the captain am I to call you before I tack ship?','Aye','n','tack ship'),
('ask the captain do you mean to tack ship yourself, sir?','Yes','n','tack ship'),
('ask the captain will you come on deck to tack ship?','Aye','n','tack ship'),
('ask the captain would it be folly to set the royals?','Yes','n','set the royals'),
('ask the captain is it too dark to tack ship?','Yes','n','tack ship'),
('ask the captain is there too much wind to set the royals?','Yes','n','set the royals'),
('ask the captain is it dangerous to set the royals?','Yes','n','set the royals'),
('ask the captain must I wait to tack ship?','Yes','n','tack ship'),
('ask the captain have I leave to refuse to tack ship?','Yes','n','tack ship'),
('say to the captain I was tempted to tack ship','Very well','n','tack ship'),
('say to the captain it is too late to tack ship','Very well','n','tack ship'),
('say to the captain we had to take in the royals an hour ago','Very well','n','take in the royals'),
('say to the captain I have ordered the watch to take in the royals','Very well','n','take in the royals'),
('say to the captain I should be sorry to cut away the mainmast','Very well','n','cut away the mainmast'),
('ask the captain is it forbidden to set the royals?','Yes','n','set the royals'),
('say to the captain I am loath to tack ship','Aye','n','tack ship'),
('say to the captain it would be a mistake to tack ship','Aye','n','tack ship'),
('say to the captain I see no reason to tack ship','Aye','n','tack ship'),
('say to the captain you told me to steer west','Aye','?','steer west'),
]
bad=0
for asked,yes,meant,order in A:
    w,h=seated(); e=w.submit(asked,actor=HIS)
    if e.kind=='order.rejected': print('  (asked refused)',asked,e.text[:120]); continue
    a=w.submit('tell the officer '+yes); may=tools.told_order(w,OFFICER,order)
    flag='' if meant=='?' else ('' if may==(meant=='y') else '   <<<<'); print(f"{'LEAVE' if may else '  -  '} meant {meant} | {asked[:72]:72s} | {yes:26s} | {[x for x in leaves(h)]}{flag}")
