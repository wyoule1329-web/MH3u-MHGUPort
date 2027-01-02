"""Interior reachability independent of hand-chosen approach vectors."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

class Area:
    def __init__(self,terrain,area,land,step=25,margin=80.):
        self.i=area
        self.step=step
        inside=np.array([p[:3] for (a,b),p in land.items()if b==area])
        lo=(np.minimum(inside.min(axis=0),0)[::2]//step)*step-1700
        hi=(np.maximum(inside.max(axis=0),0)[::2]//step)*step+1700
        X,Z=np.meshgrid(np.arange(lo[0],hi[0]+1,step),np.arange(lo[1],hi[1]+1,step))
        self.x=X; self.z=Z
        self.y=Y=np.full_like(X,np.nan)
        def sub(tr,pad=0):
            lower=np.maximum(np.floor((tr.min(axis=0)[::2]-pad-lo)/step).astype(int),0)
            upper=np.maximum(np.ceil((tr.max(axis=0)[::2]+pad-lo)/step).astype(int)+1,0)
            return np.s_[lower[1]:upper[1],lower[0]:upper[0]]
        y0=np.median(inside[:,1])
        for t in terrain[area,'g']:
            a,b,c=t
            b=b-a;c=c-a
            norm=np.cross(b,c)
            det=-norm[1]
            if abs(det)<.00001 or abs(det)<.65*np.linalg.norm(norm):continue
            sl=sub(t)
            if not X[sl].size:continue
            x,z=X[sl]-a[0],Z[sl]-a[2]
            u=(x*c[2]-z*c[0])/det
            v=(z*b[0]-x*b[2])/det
            h=a[1]+u*b[1]+v*c[1]
            ok=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)&(~np.isfinite(Y[sl])|(np.abs(Y[sl]-y0)>np.abs(h-y0)))
            Y[sl][ok]=h[ok]
        # Horizontal wall distance at each grid location's own floor height.
        # For each triangle the active horizontal cross-section is a segment.
        # Lowest/highest endpoints give one edge. Select the other by height.
        safe=np.isfinite(Y)
        for t in terrain[area,'w']:
            a,b,c=t[np.argsort(t[:,1])]
            if c[1]-a[1]<.001:continue
            sl=sub(t,margin+2)
            if not np.any(safe[sl]):continue
            for h in [30,80,150]:
                test=Y[sl]+h
                valid=safe[sl]&(test>=a[1])&(test<c[1])
                if not np.any(valid):continue
                y=test[valid];xf=X[sl][valid];zf=Z[sl][valid]
                va=(y-a[1])/(c[1]-a[1])
                vb=np.where(y<b[1],(y-b[1])/max(b[1]-a[1],1e-9),(y-b[1])/max(c[1]-b[1],1e-9))
                def ends(idx):
                    l=a[idx]+va*(c[idx]-a[idx])
                    r=b[idx]+vb*np.where(y<b[1],b[idx]-a[idx],c[idx]-b[idx])
                    return l,r-l
                x,dx=ends(0);z,dz=ends(2)
                frac=np.clip(((xf-x)*dx+(zf-z)*dz)/np.maximum(dx*dx+dz*dz,1e-8),0,1)
                safe[sl][valid]=((x+frac*dx-xf)**2+(z+frac*dz-zf)**2>=margin**2)
        self.safe=safe
    def region(self,mask):
        z,x=np.nonzero(mask)
        if not len(z):raise ValueError('No walkable points')
        cells=np.full_like(mask,-1,dtype=int)
        cells[mask]=np.arange(len(x))
        f=[];t=[]
        for aa,bb in [(np.s_[:-1,:],np.s_[1:,:]),(np.s_[:,:-1],np.s_[:,1:])]:
            ok=mask[aa]&mask[bb]&(np.abs(self.y[aa]-self.y[bb])<1.1*self.step)
            f.append(cells[aa][ok]);t.append(cells[bb][ok])
        rows,cols=np.concatenate(f),np.concatenate(t)
        graph=coo_matrix((np.ones(len(rows),dtype=np.uint8),(rows,cols)),shape=(len(x),len(x))).tocsr()
        n,labels=connected_components(graph,directed=False)
        m=np.full_like(mask,-1,dtype=int)
        m[mask]=labels
        return m
    def nearest(self,labels,p,d=70):
        ix=(self.x-p[0])**2+(self.z-p[2])**2+(self.y-p[1])**2
        ix[~np.isfinite(ix)|(labels<0)]=np.inf
        k=np.unravel_index(ix.argmin(),ix.shape)
        if ix[k]>d**2:return -1
        return labels[k]
    def masks(self,exits):
        ans={}
        for (i,b),v in exits.items():
            if i==self.i:
                x,y,z,r,h=v
                ans[b]=((self.x-x)**2+(self.z-z)**2<=r*r)&(self.y>=y)&(self.y<=y+h)
        return ans
    def interior(self,exits,land,old):
        byexit=self.masks(exits)
        usable=self.safe&~np.logical_or.reduce(list(byexit.values()))
        regions=self.region(usable)
        points=[(str(j),p)for (j,i),p in land.items() if i==self.i]+[('old'+str(j),p)for(j,i),p in old.items() if i==self.i]
        anchor={j:int(self.nearest(regions,p)) for j,p in points}
        start=next(iter(anchor.values()))
        outside=(regions==start)&usable
        links={}
        for j,hits in byexit.items():
            valid=outside|(self.safe&hits)
            together=self.region(valid)
            reachable=valid&(together==self.nearest(together,points[0][1]))
            links[j]=int((reachable&hits).sum())
        return anchor,links, outside
