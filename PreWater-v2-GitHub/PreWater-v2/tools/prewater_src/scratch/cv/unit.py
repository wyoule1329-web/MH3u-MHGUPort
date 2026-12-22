from explore import *
import tour,land,mapui
print({a:len(v) for a,v in tour.wildlife().items()})
print(len(tour.labels(prev('mhgu_de/tundra.bin'))))
print(len(tour.quest(prev)))
print(mapui.images()[0])
print(len(land.common(read)))
