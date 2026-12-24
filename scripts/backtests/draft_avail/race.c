/* The race (PLAN.md). Rows for every draft, c and m; loss-only runs use every core. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MX 2048
static double EPS=0.1,KAP=5;   /* shape 3 (M): a logistic that is KAP times as wide with chance EPS */
void mix(double e,double k){ EPS=e; KAP=k; }
static inline double Sf(int f,double z){ if(f==3) return (1-EPS)/(1+exp(z))+EPS/(1+exp(z/KAP)); if(f==0) return exp(-exp(z)); if(f==1) return 0.5*erfc(z*0.7071067811865476); return 1/(1+exp(z)); }
/* expected arrivals by u among the n names in w (1/S0 each, 0 = not in play) */
static double arr(int f,int n,const double*lx,const double*is,const double*w,double u){ double e=0;
  if(f==0) for(int i=0;i<n;i++) e+=w[i]>0?1-exp(-exp((u-lx[i])*is[i]))*w[i]:0;
  else if(f==1) for(int i=0;i<n;i++) e+=w[i]>0?1-0.5*erfc((u-lx[i])*is[i]*0.7071067811865476)*w[i]:0;
  else if(f==2) for(int i=0;i<n;i++) e+=w[i]>0?1-w[i]/(1+exp((u-lx[i])*is[i])):0;
  else { double E=EPS,ik=1/KAP; for(int i=0;i<n;i++){ double z=(u-lx[i])*is[i]; e+=w[i]>0?1-w[i]*((1-E)/(1+exp(z))+E/(1+exp(z*ik))):0; } }
  return e; }
/* Illinois: the u where arr = target, to 1e-5 of a pick */
static double solve(int f,int n,const double*lx,const double*is,const double*w,double t,double lo,double hi){
  double a=arr(f,n,lx,is,w,lo)-t,b=arr(f,n,lx,is,w,hi)-t,u=lo; int sd=0; if(a>=0) return lo; if(b<=0) return hi;
  for(int k=0;k<60;k++){ u=k%4==3?(lo+hi)/2:(lo*b-hi*a)/(b-a); double v=arr(f,n,lx,is,w,u)-t; if(fabs(v)<1e-5||hi-lo<1e-7) return u;
    if(v<0){ lo=u; a=v; if(sd==-1) b/=2; sd=-1; } else { hi=u; b=v; if(sd==1) a/=2; sd=1; } } return u; }
void prob(int n,const double*lx,const double*s,const unsigned char*av,double c,double m,int f,double*out){
  double is[MX],w[MX],w1[MX],left=0,t0=-8; for(int i=0;i<n;i++){ is[i]=1/s[i]; w1[i]=1; }
  if(c>0) t0=solve(f,n,lx,is,w1,c,-8,14);
  for(int i=0;i<n;i++){ double S0=c>0?Sf(f,(t0-lx[i])*is[i]):1; if(S0<1e-12) S0=1e-12; w[i]=av[i]?1/S0:0; left+=av[i]; }
  if(m>left-0.5) m=left-0.5;
  double u=solve(f,n,lx,is,w,m,t0,16); for(int i=0;i<n;i++) out[i]=av[i]?Sf(f,(u-lx[i])*is[i])*w[i]:0; }
/* All drafts. off: items of each draft; T: its picks; x + a = place; sg (or NULL) x s = spread; rk = the place rows are chosen by; pick 0 = never
   drafted; nx extra names behind the list. P.. (or NULL): every row. ll, cnt: summed log loss and rows by draft. */
static long one(int d,const int*off,const int*T,const double*x,const double*sg,const double*rk,const int*pick,int nx,int f,double a,double s,
         const int*cs,int nc,const int*ms,int nm,double*P,unsigned char*Y,int*Dn,short*C,short*M,float*R,double*ll,long*cnt,long r){
  double lx[MX],ss[MX],o[MX]; unsigned char av[MX]; int b=off[d],n=off[d+1]-b,N=n+nx; double mx=0; ll[d]=0; cnt[d]=0;
  for(int i=0;i<n;i++) if(x[b+i]>mx) mx=x[b+i];
  for(int i=0;i<N;i++){ lx[i]=log((i<n?x[b+i]:mx+1+(i-n))+a); ss[i]=(i<n&&sg?sg[b+i]:sg?sg[b]:1)*s; }
  for(int q=0;q<nc;q++){ int c=cs[q]; if(c>=T[d]) break; int gone=0; for(int i=0;i<n;i++){ int p=pick[b+i]; av[i]=!(p>0&&p<=c); gone+=!av[i]; }
    for(int i=n;i<N;i++) av[i]=(i-n)>=c-gone;
    for(int w=0;w<nm;w++){ int m=ms[w]; if(c+m>=T[d]) break; prob(N,lx,ss,av,c,m,f,o);
      for(int i=0;i<n;i++) if(av[i]&&rk[b+i]<=c+m+18){ int p=pick[b+i],y=!(p>0&&p<=c+m); double z=o[i]; if(z<.005)z=.005; if(z>.995)z=.995;
        ll[d]-=y?log(z):log(1-z); cnt[d]++; if(P){P[r]=z;Y[r]=y;Dn[r]=d;C[r]=c;M[r]=m;R[r]=rk[b+i];} r++; } } }
  return r; }
long run(int D,const int*off,const int*T,const double*x,const double*sg,const double*rk,const int*pick,int nx,int f,double a,double s,
         const int*cs,int nc,const int*ms,int nm,double*P,unsigned char*Y,int*Dn,short*C,short*M,float*R,double*ll,long*cnt){
  long r=0; if(P){ for(int d=0;d<D;d++) r=one(d,off,T,x,sg,rk,pick,nx,f,a,s,cs,nc,ms,nm,P,Y,Dn,C,M,R,ll,cnt,r); return r; }
  #pragma omp parallel for schedule(dynamic,8)
  for(int d=0;d<D;d++) one(d,off,T,x,sg,rk,pick,nx,f,a,s,cs,nc,ms,nm,0,0,0,0,0,0,ll,cnt,0);
  return 0; }
