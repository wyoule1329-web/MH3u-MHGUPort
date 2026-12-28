from scan import *
d=next(d for k,t,d in w.cafe('arc/quest/us/quest00.arc') if k.endswith('11626'))
def group(p):
 arr=[]
 for j in range(5):
  n=up('<I',d,p)[0];p+=4;arr.append(d[p:p+n].decode());p+=n
 return arr,p
titles,p=group(8);targets,p=group(p+2)
if __name__=='__main__':print(titles,targets)
