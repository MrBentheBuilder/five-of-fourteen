// Exhaustive promised selector check. Compile with g++ -O3 -std=c++17.
#include <algorithm>
// State entries are weight-five masks. The goal is a singleton set.
// For a positive control change the budget from 15 to 16.
// When a witness exists the recursive trace prints gates in reverse order.
#include <cstdio>
#include <vector>
#include <unordered_map>
#include <cstdint>
using namespace std;
using State=vector<int>;
int tr[9][9][512],pos[512];
struct Key{uint64_t a,b;bool operator==(Key k)const{return a==k.a&&b==k.b;}};
struct Hash{size_t operator()(Key k)const{return k.a*11995408973635179863ULL+k.b*15183679468541472403ULL;}};
unordered_map<Key,int,Hash> cache;
long long cnt[20];
int order9[9];
// Sort wires by signatures, then encode the entire relabeled set.
Key canon(const State& s){
 int pairc[9][9]={};
 for(int x:s)for(int y=x;y;y&=y-1){
  int i=__builtin_ctz(y);
  for(int z=x;z;z&=z-1)pairc[i][__builtin_ctz(z)]++;
 }
 uint64_t sig[9]={};
 for(int i=0;i<9;i++){
  sort(pairc[i],pairc[i]+9);
  for(int j:pairc[i])sig[i]=(sig[i]<<7)|j;
  order9[i]=i;
 }
 sort(order9,order9+9,[&](int i,int j){return sig[i]<sig[j];});
 int bit[9];for(int i=0;i<9;i++)bit[order9[i]]=1<<i;
 Key k={0,0};
 for(int x:s){
  int a=0;for(int y=x;y;y&=y-1)a|=bit[__builtin_ctz(y)];
  int j=pos[a]; if(j<64)k.a|=1ULL<<j;else k.b|=1ULL<<(j-64);
 }
 return k;
}
bool dfs(const State& s,int d){
 if(s.size()==1)return true;
 if(s.size()>(1u<<d))return false;
 int all=511,any=0;
 for(int a:s)all&=a,any|=a;
 int live=any^all;
 // A spanning forest is needed on the components of single-bit exchanges.
 int group[9];for(int i=0;i<9;i++)group[i]=1<<i;
 bool has[512]={};for(int a:s)has[a]=true;
 int lb=0;
 for(int i=0;i<9;i++)for(int j=0;j<i;j++){
  if(group[i]==group[j])continue;
  for(int a:s)if(has[a^(1<<i)^(1<<j)]){
   int g=group[i]|group[j];for(int &b:group)if(b&g)b=g;
   lb++;break;
  }
 }
 if(lb>d)return false;
 // A state previously explored with more gates allowed dominates this one.
 auto k=canon(s);
 auto e=cache.emplace(k,d);
 if(!e.second){if(e.first->second>=d)return false;e.first->second=d;}
 cnt[d]++;
 for(int i=0;i<9;i++)if(live>>i&1)for(int j=0;j<i;j++)if(live>>j&1){
  int mask=(1<<i)|(1<<j);
  bool one=false,two=false;
  for(int a:s){one|=(a&mask)==(1<<i);two|=(a&mask)==(1<<j);if(one&&two)break;}
  // Without both orientations this gate is a fixed permutation.
  if(!one||!two)continue;
  // Keep one representative when both inputs map to the same output.
  State t;t.reserve(s.size());
  for(int a:s)if((a&mask)!=(1<<j)||!has[a^mask])t.push_back(tr[j][i][a]);
  if(dfs(t,d-1)){printf("%d:%d ",j,i);return true;}
 }
 return false;
}
int main(){
 State s;int c=0;
 for(int a=0;a<512;a++)if(__builtin_popcount(a)==5){
  pos[a]=c++;
  if(a!=31&&a!=481)s.push_back(a);
  for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)tr[i][j][a]=((a>>i&1)&&!(a>>j&1))?a^(1<<i)^(1<<j):a;
 }
 bool ok=dfs(s,15);
 printf("solution=%d states=%zu\n",ok,cache.size());
 for(int i=15;i>0;i--)printf("remaining %d: %lld\n",i,cnt[i]);
}
