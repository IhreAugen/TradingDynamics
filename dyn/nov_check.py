"""November holdout specified after the May-October analysis. Run this file as a separate process."""
import os
os.environ['NOV_CHECK']='1'
from market import *
from higher import make,regress,q
from bridge import diagnostic
def main():
 data,tr,fit,m=load()
 sel=m['26nov']
 assert np.array_equal(np.unique(days[sel]),np.arange(669,699))
 rows=[];symbols=[];bridge=[]
 for target in ['flow','price']:
  if target=='flow':
   y=np.array([p.x(t+16,15) for p,s in data]);v=np.array([p.x(t+15,15) for p,s in data])
  else:
   y=np.array([1e4*(p.o[t+16]/p.o[t+1]-1) for p,s in data]);v=np.array([1e4*(p.c[t+14]/p.c[t-1]-1) for p,s in data])
  sc=y[:,tr].std(1);y/=sc[:,None]
  mn=np.stack([make(pair,i,tr,target,1,v[i],sc[i])['stairs'] for i,pair in enumerate(data)])
  x=np.stack([np.stack([z.x(t[:,None]-np.arange(30),1) for z in pair],axis=1) for pair in data])
  weight=np.exp(-np.arange(29)/10.)
  h=np.dstack([x[:,:,:,0],x[:,:,:,1:]@(weight/weight.sum())])
  preds={k:regress(u,y,fit) for k,u in [('raw0',h[:,:,:2]),('raw10',h),('free',mn),('slowplus2',np.dstack([h,mn[:,:,:2]])),('slowplus3',np.dstack([h,mn[:,:,:3]]))]}
  old=pd.read_csv(R/'state_test.csv').query("period=='26new' and scope=='pool' and target==@target")
  for k,vp in preds.items():
   check=q(y[:,m['26new']],vp[:,m['26new']])
   prev=old[old.late==k].q_late.iloc[0] if k in old.late.values else old[old.early==k].q_early.iloc[0]
   assert abs(check-prev)<1e-8
   for j,name in enumerate(names):
    symbols.append(dict(symbol=name,target=target,model=k,score=q(y[j,sel],vp[j,sel])))
  s=y[:,sel]
  for l,r in [('raw10','free'),('raw10','raw0'),('slowplus3','slowplus2'),('slowplus3','raw10')]:
   diff=(s-preds[r][:,sel])**2-(s-preds[l][:,sel])**2
   lo,hi=interval(100*diff.sum(0),(s*s).sum(0),sel)
   rows.append(dict(target=target,n=s.size,early=r,late=l,q_early=q(s,preds[r][:,sel]),q_late=q(s,preds[l][:,sel]),
                    gain=100*diff.sum()/(s*s).sum(),lo=lo,hi=hi,pos=(diff.sum(1)>0).sum()))
 for name,(p,s) in zip(names,data):
  mask=sel&s.good(t+1,1)
  def states(a,u):
   return np.searchsorted(np.quantile(a.x(t[tr],1),np.arange(1,5)/5),a.x(u[mask],1),side='right')
  z=diagnostic(states(p,t),5*states(p,t+1)+states(s,t+1),states(p,t+2),mask,25)
  bridge.append(dict(symbol=name,n=mask.sum(),total=z[0,0],between=z[1,0],within=z[2,0],lo=z[2,1],hi=z[2,2]))
 write(rows,'november');write(symbols,'november_symbols');write(bridge,'november_bridge')
if __name__=='__main__':main()
