# Roles keyed by Cafe ID where present. IDs above 100 are builder keys.
# key, donor, target, loaded actor, star, fee, zenny, HR points
SPEC={
 11290:(1,11256,1,1,12,1100,11100,620),
 11291:(6,11379,7,7,14,2000,20200,910),
 11292:(58,11378,0x207,0x407,14,2300,22800,980),
 11278:(12,10452,93,85,11,500,5100,300),
 11279:(47,11231,56,56,12,1000,10500,540),
 11280:(8,11204,44,44,12,1050,10800,560),
 11281:(62,11260,0x101,1,12,1250,12900,670),
 11282:(64,11396,0x102,2,14,1950,19600,920),
 11283:(132,11405,32,32,14,2000,20200,935),
 11284:(177,11403,77,77,14,2050,20700,950),
 11285:(232,11152,0x120,32,14,2250,22600,995),
 11286:(107,11452,0x107,7,14,2100,21100,955),
 11287:(507,11155,0x507,7,14,2300,23200,1020),
 11288:(176,11138,0x14c,76,11,650,6700,380),
 11289:(167,11493,0x143,67,13,1750,17700,815)}
# Owner = original quest that installs the same DE stand-in.
OWN={q:r[1] for q,r in SPEC.items() if r[2]!=r[3]}
RANK={q:r[4] for q,r in SPEC.items()}
TITLE={
 12:('Great Jaggi','Head of the Pack','A pack has blocked the trail.'),
 47:('Nibelsnarf','Beneath the Dunes','Our pack animals will not cross\r\nthe dunes. Watch the sand for\r\nsigns of movement.'),
 8:('Barroth','Mud on the Trail','There is a trail of mud leading\r\nstraight across the grassland.'),
 62:('Pink Rathian','Rose in the Dust','Look for pink scales near the\r\ncaravan trail.'),
 64:('Azure Rathalos','Blue Above the Plains','A blue shadow swept over our\r\nscouts on the sand.'),
 132:('Tigrex','Roar on the Ridge','We heard a roar that shook the\r\nwhole ridge.'),
 177:('Seregios','A Rain of Scales','Our tents are riddled with\r\nsharp scales. Look up!'),
 232:('Brute Tigrex','Thunder Without Rain','The riders heard thunder under\r\na cloudless sky.'),
 107:('Monoblos','A Single Horn','We found a horn mark in the\r\nside of the wagon.'),
 507:('White Monoblos','Pale Spear of the Plains','A pale horn rose from the sand\r\nright in front of us.'),
 176:('Desert Seltas','Wings in the Wind','A buzzing sound follows our\r\ncaravan from camp to camp.'),
 167:('Tigerstripe Zamtrios','Stripes in the Sand','It burst out of the sand,\r\nstriped from head to tail.')}
SPAWN={1:(3,2),6:(6,7),58:(8,11),12:(2,4),47:(7,4),8:(4,0),62:(4,1),64:(6,0),
       132:(6,7),177:(4,0),232:(8,11),107:(6,7),507:(7,2),176:(6,0),167:(7,2)}
SLEEP={m:10 for m,*_ in SPEC.values()}
SLEEP.update({12:5,8:3,176:3,167:10})
MEAL={m:7 for m in SLEEP}
MEAL.update({1:3,62:3,64:3,12:5,8:3,47:8,132:3,232:3,177:3,176:8,167:4})
