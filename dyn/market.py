"""Shared data and paired UTC-day resampling. Requires the prior TradingScale snapshots."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import numpy as np
import pandas as pd
from functools import lru_cache
O=Path(__file__).resolve().parent
R=O/'output';R.mkdir(exist_ok=True)
BASE=Path(os.getenv('FORWARD_BASE',O.parent/'base'/'TradingScale'))
names=['BTC','ETH','SOL','XRP','BNB','DOGE']
start=pd.Timestamp('2025-01-01')
NOV=os.getenv('NOV_CHECK','0')=='1'
N_DAYS=699 if NOV else 669
days=np.repeat(np.arange(N_DAYS),68)
t=days*1440+np.tile([h for h in range(30,1411,20) if h not in [470,950]],N_DAYS)
date=start+pd.to_timedelta(t,unit='min')
asia=t%1440<480
def write(df,name):pd.DataFrame(df).to_csv(R/(name+'.csv'),index=False,float_format='%.12g')
def cumul(a):return np.r_[0.,np.cumsum(a,dtype='float64')]
class Bars:
 def __init__(self,s,v):
  stub=s+'_'+v
  paths=[BASE/d/(stub+'.npz') for d in ('data','extra')]+[O/'fresh'/f'{stub}_{m}.npz' for m in range(5,11)]
  if NOV:paths.append(O/'nov'/f'{stub}_11.npz')
  data={k:[] for k in ['quote','buy','op','cl']}
  for path in paths:
   with np.load(path) as f:
    for k in data:data[k].append(f[k])
  q,b,self.o,self.c=[np.concatenate(data[k]) for k in data]
  assert len(q)==N_DAYS*1440 and (self.o>0).all()
  self.ok=cumul(q<=0);self.q=cumul(q);self.b=cumul(b);self.rv=cumul((np.log(self.c/self.o)*1e4)**2)
 def good(self,u,d):return (self.ok[u]-self.ok[u-d])==0
 def x(self,u,d):
  b=self.b[u]-self.b[u-d];q=self.q[u]-self.q[u-d]
  return np.divide(2*b,q,where=q>0,out=np.ones_like(b))-1
 def r(self,u,d):return 1e4*np.log(self.c[u-1]/self.o[u-d])
def load():
 data=[[Bars(s,v) for v in ('perp','spot')] for s in names]
 old=pd.read_csv(BASE/'results'/'times.csv',parse_dates=['utc'])
 assert (date[:len(old)]==old.utc).all()
 hist=np.r_[old.calm,np.ones(len(t)-len(old),bool)]
 valid=np.logical_and.reduce([b.good(t,30) for pair in data for b in pair]+[p.good(t+17,17) for p,_ in data])
 assert np.array_equal(old.valid.to_numpy(),valid[:len(old)])
 tr=hist&(days<120);fit=hist&(days>=120)&(days<243)
 masks={'25calm':hist&(days>=243)&(days<365),'26early':(days>=365)&(days<485)&valid,'26new':(days>=485)&(days<669)&valid}
 if NOV:masks['26nov']=(days>=669)&valid
 lo=masks['26new'].copy()
 for x,col in [(np.array([np.sqrt(p.rv[t]-p.rv[t-30]) for p,_ in data]),'rv'),(np.array([p.q[t]-p.q[t-30] for p,_ in data]),'vol')]:
  r=np.median(x/np.median(x[:,(days<120)&valid],axis=1)[:,None],axis=0)
  assert np.allclose(r[:len(old)],old[col+'_rel'],atol=1e-6)
  lo&=r<=old[col+'cut'].iloc[0]
 masks['26low']=lo
 print('samples',tr.sum(),fit.sum(),[(k,int(v.sum())) for k,v in masks.items()],flush=True)
 return data,tr,fit,masks
@lru_cache(None)
def W(a,b):
 n=b-a+1
 rr=np.random.default_rng(8642).integers(0,n,(4000,(n+6)//7,1))
 indices=((rr+np.arange(7))%n).reshape(len(rr),-1)[:,:n]
 return np.array([np.bincount(i,minlength=n) for i in indices],float)
def interval(x,y,sel):
 # ratio of total changes in loss to total baseline squared target
 d=days[sel];a=d.min();b=d.max()
 u=W(a,b)@np.bincount(d-a,weights=x,minlength=b-a+1)
 v=W(a,b)@np.bincount(d-a,weights=y,minlength=b-a+1)
 return np.quantile(u[v>0]/v[v>0],[.025,.975])
