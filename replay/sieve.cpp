// Input is the index interval [0,N-1] in one progression. All large
// coordinates are reduced in Python. No truncation of the candidate list:
// on overflow the caller bisects the interval and repeats BOTH halves.
#include <cstdint>
#include <array>
#include <vector>
#include <cmath>
#include <algorithm>
#ifdef _WIN32
#define DLL extern "C" __declspec(dllexport)
#else
#define DLL extern "C"
#endif
using I=int64_t;
struct Rule {int q,c; unsigned char good[400];};
static int powq(int x,int n,int q){int r=1;while(n){if(n&1)r=r*x%q;x=x*x%q;n>>=1;}return r;}
static I inv(I a,I b){if(b==1)return 0; I u=1,v=0,Q=b;while(b){I k=a/b; I r=a-k*b;a=b;b=r;r=u-k*v;u=v;v=r;}return (u%Q+Q)%Q;}
struct Group{I M=1;std::vector<int> a={0};};
DLL int sieve(I N,int target,int power,int count,const int *data,I *out,int size){
    if(N<1||N>(1LL<<40)||count>80||count<=0)return -2;
    Rule R[80];int t=0;
    for(int i=0;i<count;i++,data+=4){
        const int q=data[0],z=data[1],x=data[2],step=data[3];
        if(q<2||q>=400)return -2;
        auto &r=R[t];r.q=q;r.c=0;
        bool a[400]={};
        for(int j=0;j<q;j++)a[powq(j,target,q)]=true;
        int y=x;
        for(int j=0;j<q;j++){
            bool ok=a[(z+q-powq(y,power,q))%q];
            r.c+=ok;r.good[j]=ok;y+=step;if(y>=q)y-=q;
        }
        if(!r.c)return 0;
        if(r.c!=q)t++;
    }
    std::sort(R,R+t,[](const Rule&a,const Rule&b){return double(a.c)/a.q<double(b.c)/b.q;});
    Group A,B;
    const I Mmax=std::min<I>(20000000,std::max<I>(1500,32*I(std::sqrt(double(N)))));
    bool merged[80]={};int order[80];double key[80];
    for(int i=0;i<t;i++){order[i]=i;key[i]=std::log(double(R[i].c)/R[i].q)/std::log(R[i].q);}
    std::sort(order,order+t,[&](int i,int j){return key[i]<key[j];});
    for(int i=0;i<t;i++){
        auto &g=(A.M<=B.M)?A:B;
        int h=order[i];auto &r=R[h];int q=r.q;
        if(g.M*q>Mmax||g.a.size()*r.c>110000)continue;
        std::vector<int> next;next.reserve(g.a.size()*r.c);
        // For any previous class x, x + g.M*k visits each residue once.
        for(int x:g.a){
            int j=x%q,add=int(g.M%q);
            for(int k=0;k<q;k++){if(r.good[j])next.push_back(int(x+k*g.M));j+=add;if(j>=q)j-=q;}
        }
        g.M*=q;g.a.swap(next);merged[h]=true;
    }
    int nr=0;for(int i=0;i<t;i++)if(!merged[i])order[nr++]=i;
    if(A.a.size()>B.a.size())std::swap(A,B);
    I m=A.M,n=B.M,iv=inv(m,n);
    if(m*iv%n!=1%n)return -2;
    for(int &x:B.a)x=int(x*iv%n);
    std::sort(B.a.begin(),B.a.end());
    int done=0;
    for(I u:A.a){
        if(u>=N)continue;
        // i=u+m*k, 0 <= k < len, so (k+u/m) mod n must be in B.a.
        I len=(N-1-u)/m+1, h=u*iv%n;
        for(I b=-h;b<len;b+=n){
            auto it=b<0?std::lower_bound(B.a.begin(),B.a.end(),-b):B.a.begin();
            for(;it!=B.a.end() && *it+b<len;++it){
                I i=u+m*(b+*it);
                int k=0;for(;k<nr;k++){auto &r=R[order[k]];if(!r.good[i%r.q])break;}
                if(k==nr){if(done==size)return -1;out[done++]=i;}
            }
        }
    }
    return done;
}
