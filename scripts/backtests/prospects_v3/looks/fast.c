// L2 logistic per mark with weights averaged over neighbouring marks, held out by class. Same objective as sklearn's LogisticRegression (C * loss + |w|^2 / 2, free intercept).
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MP 24
#define MM 12
static double sig(double z){ return z>0?1/(1+exp(-z)):exp(z)/(1+exp(z)); }
static void solve(int d,double*A,double*b){ // in-place Cholesky-free Gaussian elimination, A symmetric positive definite
  for(int i=0;i<d;i++){ double p=A[i*d+i]; for(int r=i+1;r<d;r++){ double f=A[r*d+i]/p; if(f==0)continue; for(int c=i;c<d;c++)A[r*d+c]-=f*A[i*d+c]; b[r]-=f*b[i]; } }
  for(int i=d-1;i>=0;i--){ for(int c=i+1;c<d;c++)b[i]-=A[i*d+c]*b[c]; b[i]/=A[i*d+i]; } }
static void logit_fit(int n,int p,const double*X,const unsigned char*y,double C,double*w){ // w[0..p-1], w[p]=intercept
  int d=p+1; double pos=0; for(int i=0;i<n;i++)pos+=y[i]; memset(w,0,d*sizeof(double)); w[p]=log((pos+.5)/(n-pos+.5));
  for(int it=0;it<40;it++){ double H[(MP+1)*(MP+1)]={0},g[MP+1]={0};
    for(int i=0;i<n;i++){ const double*x=X+i*p; double z=w[p]; for(int a=0;a<p;a++)z+=w[a]*x[a]; double q=sig(z),e=C*(q-y[i]),v=C*q*(1-q);
      for(int a=0;a<p;a++){ g[a]+=e*x[a]; double vx=v*x[a]; for(int b=a;b<p;b++)H[a*d+b]+=vx*x[b]; H[a*d+p]+=vx; } g[p]+=e; H[p*d+p]+=v; }
    for(int a=0;a<p;a++){ g[a]+=w[a]; H[a*d+a]+=1; } H[p*d+p]+=1e-10; for(int a=0;a<d;a++)for(int b=0;b<a;b++)H[a*d+b]=H[b*d+a];
    solve(d,H,g); double s=0; for(int a=0;a<d;a++){ if(g[a]>4)g[a]=4; if(g[a]<-4)g[a]=-4; w[a]-=g[a]; s+=fabs(g[a]); } if(s<1e-7)break; } }
static double level(int n,const double*z,double tgt){ double a=0; for(int it=0;it<60;it++){ double s=0,v=0; for(int i=0;i<n;i++){ double q=sig(a+z[i]); s+=q; v+=q*(1-q); } double st=(s-tgt)/(v+1e-12); if(st>2)st=2; if(st<-2)st=-2; a-=st; if(fabs(st)<1e-9)break; } return a; }
// X: n x p raw design (draft first), Q: k x p. pen: scale of each column after standardising. P: k x m odds. W: m x p averaged weights on standardised columns
void fitpred(int n,int p,int m,const double*X,const double*best,const double*marks,double C,int span,const double*pen,int k,const double*Q,double*P,double*W){
  double mu[MP],sd[MP]; double*A=malloc(sizeof(double)*n*p),*z=malloc(sizeof(double)*n); unsigned char*y=malloc(n); double w[MM][MP+1]; int hit[MM];
  for(int a=0;a<p;a++){ double s=0,q=0; for(int i=0;i<n;i++)s+=X[i*p+a]; mu[a]=s/n; for(int i=0;i<n;i++){ double e=X[i*p+a]-mu[a]; q+=e*e; } sd[a]=sqrt(q/n)+1e-9; for(int i=0;i<n;i++)A[i*p+a]=(X[i*p+a]-mu[a])/sd[a]*pen[a]; }
  for(int j=0;j<m;j++){ hit[j]=0; for(int i=0;i<n;i++){ y[i]=best[i]>=marks[j]-1e-9; hit[j]+=y[i]; } if(hit[j]>=2)logit_fit(n,p,A,y,C,w[j]); }
  int lastok=0; for(int j=0;j<m;j++)if(hit[j]>=2)lastok=j;
  for(int j=0;j<m;j++){ double b[MP]={0}; int c=0; for(int i=j-span;i<=j+span;i++)if(i>=0&&i<m&&hit[i]>=2){ for(int a=0;a<p;a++)b[a]+=w[i][a]; c++; } if(!c){ for(int a=0;a<p;a++)b[a]=w[lastok][a]; c=1; }
    for(int a=0;a<p;a++){ b[a]/=c; W[j*p+a]=b[a]; } for(int i=0;i<n;i++){ z[i]=0; for(int a=0;a<p;a++)z[i]+=A[i*p+a]*b[a]; } double a0=level(n,z,hit[j]>.5?hit[j]:.5);
    for(int i=0;i<k;i++){ double t=a0; for(int a=0;a<p;a++)t+=(Q[i*p+a]-mu[a])/sd[a]*pen[a]*b[a]; double q=sig(t); P[i*m+j]=(j&&P[i*m+j-1]<q)?P[i*m+j-1]:q; } }
  free(A); free(z); free(y); }
// raw columns R: n x r, the first three are log pick, log positional rank, sqrt pick; cols: which others to use (NaN = missing). form 0 lp, 1 rank+sqrt, 2 all three
static void design(int n,int r,const double*R,const unsigned char*tr,int form,int nc,const int*cols,double*X){
  int p=nc+1; double mu[3],sd[3]; for(int a=0;a<3;a++){ double s=0,q=0; int c=0; for(int i=0;i<n;i++)if(tr[i]){ s+=R[i*r+a]; c++; } mu[a]=s/c; for(int i=0;i<n;i++)if(tr[i])q+=(R[i*r+a]-mu[a])*(R[i*r+a]-mu[a]); sd[a]=sqrt(q/(c-1)); }
  for(int i=0;i<n;i++){ double z[3]; for(int a=0;a<3;a++)z[a]=(R[i*r+a]-mu[a])/sd[a]; X[i*p]=form==0?z[0]:form==1?(z[1]+z[2])/2:(z[0]+z[1]+z[2])/3; }
  for(int c=0;c<nc;c++){ double sx=0,sy=0,sxx=0,sxy=0; int k=0; for(int i=0;i<n;i++){ double v=R[i*r+cols[c]]; if(tr[i]&&!isnan(v)){ double x=X[i*p]; sx+=x; sy+=v; sxx+=x*x; sxy+=x*v; k++; } }
    double b=(k*sxy-sx*sy)/(k*sxx-sx*sx+1e-12),a=(sy-b*sx)/k; for(int i=0;i<n;i++){ double v=R[i*r+cols[c]]; X[i*p+c+1]=isnan(v)?a+b*X[i*p]:v; } } }
// fit on rows tr, predict every row: P n x m; W m x p
void run(int n,int r,const double*R,const double*best,int m,const double*marks,const unsigned char*tr,int form,int nc,const int*cols,double C,int span,const double*pen,double*P,double*W){
  int p=nc+1,k=0; double*X=malloc(sizeof(double)*n*p),*T=malloc(sizeof(double)*n*p),*b=malloc(sizeof(double)*n); design(n,r,R,tr,form,nc,cols,X); for(int i=0;i<n;i++)if(tr[i]){ memcpy(T+k*p,X+i*p,sizeof(double)*p); b[k++]=best[i]; }
  fitpred(k,p,m,T,b,marks,C,span,pen,n,X,P,W); free(X); free(T); free(b); }
// each class (cls in 0..K-1, only rows with use=1) held out in turn; P rows with use=0 are left untouched
void loco(int n,int r,const double*R,const double*best,int m,const double*marks,const unsigned char*use,const int*cls,int K,int form,int nc,const int*cols,double C,int span,const double*pen,double*P){
  unsigned char*tr=malloc(n); double*Q=malloc(sizeof(double)*n*m),W[MM*MP]; for(int c=0;c<K;c++){ int any=0; for(int i=0;i<n;i++){ tr[i]=use[i]&&cls[i]!=c; any|=use[i]&&cls[i]==c; } if(!any)continue; run(n,r,R,best,m,marks,tr,form,nc,cols,C,span,pen,Q,W); for(int i=0;i<n;i++)if(use[i]&&cls[i]==c)memcpy(P+i*m,Q+i*m,sizeof(double)*m); } free(tr); free(Q); }
