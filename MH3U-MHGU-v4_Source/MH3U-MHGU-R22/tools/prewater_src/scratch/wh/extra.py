from pathlib import Path
root=Path('Venom2/src')
p=root/'journal.py'
s=p.read_text().replace('288,5,7','288,11,7').replace('def notes():',"""# Nine independently registered hunt variants lack NOTE packages.
# Tail-only actors do not represent additional hunts.
EXTRA=[(0x60d,13,'G Crimson Fatalis'),(0x317,5,'Apex Rajang'),(0x32b,10,'Apex Deviljho'),
       (0x339,12,'Apex Zinogre'),(0x305,11,'Apex Gravios'),(0x307,11,'Apex Diablos'),
       (0x344,9,'Apex Tidal Najarala'),(0x320,11,'Apex Tigrex'),(0x34d,11,'Apex Seregios')]
def notes():""").replace('enumerate(NEW))+bytes(4)','''enumerate(NEW))+b''.join(
        struct.pack('<IHBBHHBBBB',292+i,mid,kind,7,258+i,65535,3,int(i>0),int(i>0),0)
        for i,(mid,kind,title) in enumerate(EXTRA))+bytes(4)''').replace('0x17fb00','0x180100').replace('mov r3,#20','mov r3,#56').replace('cmp r3,#160','cmp r3,#169').replace('cmp r1,#160','cmp r1,#169').replace('b[i+6]=160','b[i+6]=168 if addr==0x55ff3c else 169')
p.write_text(s)
p=root/'workshop.py'
s=p.read_text().replace("    d.strings('monsterName',289,[[a['Monster'][i] for i in (45,48,56)] for a in d.text])","    from journal import EXTRA\n    d.strings('monsterName',289,[[a['Monster'][i] for i in (45,48,56)]+[t for _,_,t in EXTRA] for a in d.text])")
s=s.replace('and scatters poisonous tail spikes."','''and scatters poisonous tail spikes.",
        "A G-rank Crimson Fatalis. Watch for\\r\\nmeteors as it rises onto its hind legs.",
        "An Apex Rajang. Watch the direction\\r\\nof its charge before closing in.",
        "An Apex Deviljho. Leave room for\\r\\nits sweeping breath attack.",
        "An Apex Zinogre. Watch its forelegs\\r\\nfor the start of a slam.",
        "An Apex Gravios. Stay clear of the\\r\\ngas it releases after a heat beam.",
        "An Apex Diablos. Watch the ground\\r\\nfor signs of a burrowing charge.",
        "An Apex Tidal Najarala. Its scales\\r\\ncan redirect water shots.",
        "An Apex Tigrex. A charge can turn\\r\\ninto another rush without warning.",
        "An Apex Seregios. Watch its talons\\r\\nwhen it circles overhead."''')
p.write_text(s)
p=root/'assess.py';p.write_text(p.read_text().replace("['monsterName']==292","['monsterName']==301"))
