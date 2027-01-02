"""Separate sustained flight, ceiling attachment, landing, and sac actions."""
def apply(plans,maps):
 # MH3U 17 includes two complete wingbeats. 28 is a ceiling turn.
 # Each GU loop point receives the same wing phase as its last key.
 for k,end,loop in [((1,1),172,58),((1,2),226,0),((1,6),152,52),((2,39),102,0),((2,40),96,26),((2,58),102,32),((2,63),102,32)]:
  if loop==0:
   nodes=[(0,0),(end,132)]
  elif k[0]==1:nodes=[(0,66),(loop,132)]
  else:nodes=[(0,4),(loop,66),(end,132)]
  if loop>0 and k[0]==1:
   plans[k]=[(17,nodes),(17,[(loop,0),(end,132)])]
  else:plans[k]=[(17,nodes)]
 # Landing 25 uses a wing-supported touchdown and settles to a ground idle.
 plans[1,4]=[(25,[(0,36),(10,54),(22,66),(64,138),(112,190)])]
 # Lay and hatch. MH3U's combined egg clip posts the sac at 104, then
 # impact at 128 and 168. Finish the movement before the GU hold frames.
 plans[2,12]=[(250,[(0,0),(17,12),(58,92),(73,104),(92,128),(114,168),(192,248)]),(1,[(176,0),(192,15),(274,96)])]
 plans[2,13]=[(1,[(0,0),(100,100)])]
 # Poison sacs on the two other ground discharges. Keep GU's effect
 # launch frames. Return to a low stationary pose for the held interval.
 for j,t,loop,end in [(3,170,254,336),(37,94,192,274)]:
  plans[2,j]=[(26,[(0,0),(t-50,114),(t-36,152)]),(33,[(t-45,0),(t-30,16),(t,40),(t+30,80),(loop,164)]),(1,[(loop-12,0),(loop,12),(end,94)])]
 plans[2,38]=[(1,[(0,0),(40,40)]),(50,[(18,22),(54,142),(115,174),(175,293),(260,416)])]
 for (b,i),s in plans.items():maps[b][i]=s[0][0]
