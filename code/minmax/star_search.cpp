// Stochastic order changes for the public MinMax Arena L2 star point sets.
// This only proposes layouts. The exact grid audit in star_exact.py is authoritative.
#include <cstdlib>
#include <cassert>
#include <cmath>
#include <numeric>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <algorithm>
#include <array>
#include <chrono>
#include <random>
using namespace std;
constexpr int N=32,D=8;
double sqr(double a){return a*a;}
int n,d;
mt19937_64 rng;
int draw(int n){return (uint32_t)rng()*(uint64_t)n>>32;}
double randu(){return ((rng()>>12)+.5)*0x1p-52;}
using Rank=array<int,N>;
struct Grid{
 double x[D][N]={};
 Rank order[D]={};
 void sort_all(){
  for(int k=0;k<d;k++){
   iota(order[k].begin(),order[k].begin()+n,0);
   sort(order[k].begin(),order[k].begin()+n,[&](int i,int j){return x[k][i]<x[k][j];});
  }
 }
 double score(){
  double sum=n*n/pow(3.,d);
  for(int i=0;i<n;i++){
   double u=1.,b=1.;
   for(int k=0;k<d;k++){u*=.5*(1.-sqr(x[k][i]));b*=1.-x[k][i];}
   sum+=b-2*n*u;
   for(int j=0;j<i;j++){
    double v=1.;
    for(int k=0;k<d;k++)v*=1.-max(x[k][i],x[k][j]);
    sum+=v*2.;
   }
  }
  return sqrt(sum)/(double)n;
 }
 void print(string path){
  ofstream f(path);f<<fixed<<setprecision(14);
  for(int i=0;i<n;i++){for(int k=0;k<d;k++)f<<x[k][i]<<' ';f<<"\n";}
 }
};
struct Step{
 double A[N],B[N][N],w[N];
 void init(Grid &g,int t){
  for(int i=0;i<n;i++){ A[i]=n; for(int j=0;j<=i;j++)B[i][j]=1.; }
  for(int k=0;k<d;k++)if(k!=t){
   const double *v=g.x[k];
   for(int i=0;i<n;i++){
    A[i]*=.5*(1.-v[i]*v[i]);
    for(int j=0;j<=i;j++)B[i][j]*=1.-max(v[i],v[j]);
   }
  }
  for(int i=0;i<n;i++)for(int j=0;j<i;j++)B[j][i]=B[i][j];
 }
 void weights(Rank &a){
  for(int r=0;r<n;r++){
   int i=a[r];double y=B[i][i];
   for(int k=0;k<r;k++)y+=2.*B[i][a[k]];
   w[i]=y;
  }
 }
 inline double value(int i,double v)const{
  return v>=2.*A[i]?v-A[i]:.25*v*v/A[i];
 }
 bool move(Rank &a){
  int start=-1,stop=-1;
  double best=1e-15;
  double base[N];
  for(int i=0;i<n;i++)base[i]=value(i,w[i]);
  for(int t=0;t<n;t++){
   int i=a[t];
   for(int s=-1;s<=1;s+=2){
    double shift=0.,diff=-base[i];
    for(int r=t+s;r>=0&&r<n;r+=s){
      int j=a[r];double v=s*2.*B[i][j];
      shift+=v;diff+=value(j,w[j]-v)-base[j];
      double improvement=value(i,w[i]+shift)+diff;
      if(improvement>best){best=improvement;start=t;stop=r;}
    }
   }
  }
  if(start<0)return false;
  if(stop>start)rotate(a.begin()+start,a.begin()+start+1,a.begin()+stop+1);
  else rotate(a.begin()+stop,a.begin()+start,a.begin()+start+1);
  weights(a);return true;
 }
 double apply(Grid &g,int t,int changes,bool reorder){
  init(g,t);
  auto &o=g.order[t];
  weights(o);
  for(int j=0;j<changes&&move(o);j++){}
  double diff=0.;
  for(int i=0;i<n;i++){
    double z=min(.99999999,w[i]/(2.*A[i]));
    diff=max(diff,abs(g.x[t][i]-z));g.x[t][i]=z;
  }
  if(reorder)sort(o.begin(),o.begin()+n,[&](int i,int j){return g.x[t][i]<g.x[t][j];});
  return diff;
 }
 double relax(Grid &g,int r,int style){
   int start=draw(d);
   for(int h=0;h<r;h++){
    double diff=0.;
    for(int j=0;j<d;j++){
     int k=(start+j)%d;
     diff=max(diff,apply(g,k,(style>0 && h>=2 && (h==2||h==5||h%10==0))?style:0,h>=1));
    }
    if(diff<2e-12&&h>6)break;
   }
   return g.score();
 }
};
void kick(Grid& y,int force){
 if(draw(100)<6){
  int i=draw(n);
  for(int k=0;k<d;k++)if(draw(5)<3)y.x[k][i]=randu();
  y.sort_all();return;
 }
 int len=1+draw(force);
 for(int k=0;k<len;k++){
  int t=draw(d);auto &o=y.order[t];auto *v=y.x[t];
  int a=draw(n);int b=draw(6)==0?draw(n):clamp(a+(draw(2)?1:-1)*(1+draw(4)),0,n-1);
  if(a==b)b=(a+1)%n;
  if(draw(2)){
   swap(v[o[a]],v[o[b]]);swap(o[a],o[b]);
  }else{
   int s=(a>b)?-1:1;
   for(int i=a;i!=b;i+=s){swap(v[o[i]],v[o[i+s]]);swap(o[i],o[i+s]);}
  }
 }
}
int main(int argc,char**argv){
 if(argc!=8)return 2;
 n=atoi(argv[1]);d=atoi(argv[2]);int seed=atoi(argv[3]),budget=atoi(argv[6]);
 int flag=atoi(argv[7]);rng.seed(seed);
 Grid start;
 bool cold=string(argv[4])=="-";
 if(cold){
  for(int k=0;k<d;k++){
   for(int i=0;i<n;i++)start.x[k][i]=(i+randu())/n;
   for(int i=n-1;i>0;i--)swap(start.x[k][i],start.x[k][draw(i+1)]);
  }
 }else{
  ifstream f(argv[4]);for(int i=0;i<n;i++)for(int k=0;k<d;k++){f>>start.x[k][i];assert(!f.fail());}
 }
 start.sort_all();
 Step step;
 cout<<setprecision(15)<<n<<" "<<d<<" reference "<<start.score()<<endl;
 Grid best=start,cur=start;
 double opt=step.relax(best,60,5),now=opt,ref=start.score();
 if(opt<ref-1e-13)best.print(argv[5]);
 auto clock0=chrono::steady_clock::now();int j=0,good=0;
 int cycle=flag==3?1400:(flag==4?3500:(flag>0?148:440));
 for(;;j++){
  if(budget<0 && j>=-budget)break;
  if(budget>=0&&j%64==0){
   if(chrono::duration<double>(chrono::steady_clock::now()-clock0).count()>=budget)break;
  }
  int t=j%cycle;
  if(!t){
   cur=best;now=opt;
   if(flag==2&&draw(4)==0){
    for(int k=0;k<d;k++)for(int i=0;i<n;i++)cur.x[k][i]=randu();
    cur.sort_all(); now=step.relax(cur,23,4);
   }
  }
  double temp=(cold?opt:ref)*(flag==3?.0028:(flag==4?.0016:(flag==0?.00045:.00016)))*exp(-4.*t/cycle);
  Grid x=cur;kick(x,(flag==1||flag>=3)?4:9);
  double trial=step.relax(x,flag==0?6:9,flag==0?1:3);
  if(trial>now && trial-now>-log(randu())*temp)continue;
  trial=step.relax(x,14,2);
  if(trial<opt-1.e-14){
    trial=step.relax(x,80,6);
    if(trial<opt-1.e-14){
     opt=trial;best=x;best.print(argv[5]);
     cout<<"gain "<<j<<" "<<opt<<" "<<(ref-opt)<<endl;
    }
  }
  now=trial;cur=x;good++;
 }
 cout<<j<<" trials "<<good<<" accepted best "<<opt<<" diff "<<ref-opt<<endl;
}
