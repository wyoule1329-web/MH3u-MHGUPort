from route import *
import patrol5 as p5
for m in p5.PLAN:
 try: print(m,len(v.patrol(m,4)))
 except Exception as e: print(type(e),e)
nodes=waypoint.parse(p5.network(r['stage/_way_point/map05/m05a04']))['nodes']
print(len(nodes),sum(len(n['links']) for n in nodes))
