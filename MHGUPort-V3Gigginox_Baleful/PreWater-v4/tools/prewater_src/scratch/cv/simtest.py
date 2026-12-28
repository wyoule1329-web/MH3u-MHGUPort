from explore import *
import coast,check,mapui
bb=v8.read(ROOT+'exefs/subsdk1')
zoom=mapui.images()[0]
new=coast.patch(bb,zoom)
check.exercise(bb,new,zoom)
