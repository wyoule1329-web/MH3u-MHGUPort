#include <zarchive/zarchivereader.h>
#include <cstdio>
#include <iostream>
#include <string>
#include <fstream>
using namespace std;
void walk(ZArchiveReader*r,string parent) {
 auto dir=r->LookUp(parent,false,true);
 for(unsigned i=0;i<r->GetDirEntryCount(dir);i++){
  ZArchiveReader::DirEntry ent;
  if(!r->GetDirEntry(dir,i,ent))exit(1);
  string path=parent+(parent.empty()?"":"/")+string(ent.name);
  if(ent.isDirectory) walk(r,path);
  else cout<<path<<"\t"<<r->GetFileSize(r->LookUp(path))<<"\n";
 }
}
int main(int argc,char **argv){
 auto r=ZArchiveReader::OpenFromFile(argv[1]);if(!r)return 1;
 if(argc==2)walk(r,"");
 else {auto f=r->LookUp(argv[2],true,false);if(f==ZARCHIVE_INVALID_NODE)return 2;
  char b[65536];size_t s=0,n;
  while((n=r->ReadFromFile(f,s,sizeof b,b))){cout.write(b,n);s+=n;}
  if(s!=r->GetFileSize(f))return 3;
 }
}
