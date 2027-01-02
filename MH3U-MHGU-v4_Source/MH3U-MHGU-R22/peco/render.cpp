// Orthographic inspection renderer for the converted player meshes.
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
struct Point { float x,y,z,u,v,nx,ny,nz; };
static float sat(float x){return clamp(x,0.0f,1.0f);}
extern "C" void triangles(Point* p,int count,unsigned char *tex,int tw,int th,int cut,
    unsigned char *rgb,int width,int height,float *depth) {
  for(int i=0;i<count;i+=3) {
    Point a=p[i],b=p[i+1],c=p[i+2];
    float D=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
    if(D >= -1e-5f)continue;
    int x0=max(0,(int)floor(min({a.x,b.x,c.x}))),x1=min(width-1,(int)ceil(max({a.x,b.x,c.x})));
    int y0=max(0,(int)floor(min({a.y,b.y,c.y}))),y1=min(height-1,(int)ceil(max({a.y,b.y,c.y})));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
      float dx=x+.5f-a.x,dy=y+.5f-a.y;
      float u=(dx*(c.y-a.y)-dy*(c.x-a.x))/D,v=((b.x-a.x)*dy-(b.y-a.y)*dx)/D,w=1-u-v;
      if(min({u,v,w})<-.00001f)continue;
      int offset=y*width+x;
      float z=a.z*w+b.z*u+c.z*v;
      if(z<depth[offset])continue;
      float s=tw*(a.u*w+b.u*u+c.u*v)-.5f,r=th*(a.v*w+b.v*u+c.v*v)-.5f;
      float pixel[4]={};
      for(int j=0;j<2;j++) for(int k=0;k<2;k++){
        int ix=int(floor(s))+j,iy=int(floor(r))+k;
        auto source=tex+4*((iy&(th-1))*tw+(ix&(tw-1)));
        float coeff=(1-fabs(s-ix))*(1-fabs(r-iy));
        for(int ch=0;ch<4;ch++)pixel[ch]+=coeff*source[ch];
      }
      if(pixel[3]<cut)continue;
      float nx=a.nx*w+b.nx*u+c.nx*v,ny=a.ny*w+b.ny*u+c.ny*v,nz=a.nz*w+b.nz*u+c.nz*v;
      float len=sqrt(nx*nx+ny*ny+nz*nz)+.000001f;
      nx/=len;ny/=len;nz/=len;
      float key=sat(-.48f*nx+.61f*ny+.63f*nz),rim=sat(.78f*nx+.32f*ny-.47f*nz);
      float gloss=pow(sat(-.32f*nx+.38f*ny+.868f*nz),27.0f);
      for(int h=0;h<3;h++){
        float value=pixel[h]*(.73f+.51f*key+.13f*ny+.08f*rim)+gloss*(10+pixel[3]*.24f)+rim*(6+3*h);
        rgb[4*offset+h]=clamp(value,0.0f,255.0f);
      }
      rgb[4*offset+3]=255;depth[offset]=z;
    }
  }
}
