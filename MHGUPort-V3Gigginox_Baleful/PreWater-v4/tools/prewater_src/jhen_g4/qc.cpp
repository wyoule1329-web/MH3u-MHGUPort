#include<algorithm>
#include<cmath>
#include<cstdio>
#include<vector>
using namespace std;
struct Point{float x,y,z,u,v,layer;};
extern "C" void draw(Point *p,int n,unsigned char*tex,int w,int h,unsigned char*out,int W,int H){
 vector<float> dep(W*H,-1e20);
 for(int i=0;i<n;i+=3){
 auto a=p[i],b=p[i+1],c=p[i+2];
 float D=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
 if(fabs(D)<0.0001)continue;
 for(int y=max(0,(int)min({a.y,b.y,c.y}));y<=min(H-1,(int)max({a.y,b.y,c.y}));y++)
 for(int x=max(0,(int)min({a.x,b.x,c.x}));x<=min(W-1,(int)max({a.x,b.x,c.x}));x++){
 float u=((x-a.x)*(c.y-a.y)-(y-a.y)*(c.x-a.x))/D,v=((y-a.y)*(b.x-a.x)-(x-a.x)*(b.y-a.y))/D,t=1-u-v;
 if(min({u,v,t})<-.0001)continue;
 float z=a.z*t+b.z*u+c.z*v;int ix=y*W+x;
 if(dep[ix]>=z)continue;
 int s=floor(w*(a.u*t+b.u*u+c.u*v)),r=floor(h*(a.v*t+b.v*u+c.v*v));
 auto col=tex+4*((int(a.layer)*h+(r&(h-1)))*w+(s&(w-1)));
 if(col[3]<20)continue;
 if(a.layer==2){
   for(int k=0;k<3;k++)out[ix*3+k]=(col[k]*col[3]+out[ix*3+k]*(255-col[3]))/255;
 }else{
   dep[ix]=z;for(int k=0;k<3;k++)out[ix*3+k]=col[k];
 }
 }
 }
}
