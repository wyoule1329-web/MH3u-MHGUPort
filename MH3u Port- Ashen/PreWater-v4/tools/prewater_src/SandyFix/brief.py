from scanner import *
for i in range(1,len(sys.argv),2):
 start,end=[int(j,16) for j in sys.argv[i:i+2]]
 scan(start,end)
