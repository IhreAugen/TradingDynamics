"""Local linear projections. Coefficients describe joint responses, not identified structural shocks."""
from market import *
from collections import defaultdict
def main():
 data,tr,fit,sets=load()
 log=[]; slopes=[];daydiag=[];cases=[]
 for d in [1,5,15]:
  P,S=[np.array([pair[i].x(t,d) for pair in data]) for i in [0,1]]
  returns=np.array([pair[0].r(t,d) for pair in data])
  common=[(x.sum(0)-x)/5 for x in [P,S,returns]]
  pastok=np.logical_and.reduce([b.good(t,np.minimum(t,d+30)) for pair in data for b in pair])&(t>=d+30)
  good=tr&pastok
  for j,(p,s) in enumerate(data):
   # Predetermined linear forecast of the just completed block, strictly before its first minute.
   v=np.maximum(t-d,30)
   Z=np.column_stack([a.x(v,w) for a in (p,s) for w in [1,5,15,30]]+[p.r(v,w) for w in (1,5,15,30)])
   Z=(Z-Z[good].mean(0))/Z[good].std(0)
   Z=np.column_stack([np.ones(len(t)),Z])
   x=np.column_stack([P[j],S[j]])
   coef=np.linalg.lstsq(Z[good],x[good],rcond=None)[0]
   pred=Z@coef; e=x-pred
   scales=e[good].std(0)
   # Both forecast errors are on their own training sample sd. A third block controls other assets.
   C=np.column_stack([a[j] for a in common])
   X=np.column_stack([np.ones(len(t)),e/scales,pred/scales,(C-C[good].mean(0))/C[good].std(0)])
   targets={}
   for a,name in [(p,'perp'),(s,'spot')]:
    targets[name+'_same']=a.x(t,d)*100
    for l,h in [(0,1),(1,2),(2,3),(3,5),(5,10),(10,15),(15,30),(1,16)]:
     targets[f'{name}_{l}_{h}']=a.x(t+h,h-l)*100
   targets['ret_same']=p.r(t,d)
   for h in [1,2,3,5,10,15,30]:
    targets[f'ret_0_{h}']=p.r(t+h,h)
   targets['ret_1_16']=1e4*np.log(p.o[t+16]/p.o[t+1])
   y=np.column_stack(list(targets.values()))
   for tag,sel in sets.items():
    for time,sub in [('utc00_08',asia),('all',np.ones(len(t),bool))]:
     # For exact 30 minute follow-up last bar need not reach the following day.
     ok=sel&sub&pastok&p.good(t+30,30)&s.good(t+30,30)
     xx=X[ok];yy=y[ok];dd=days[ok];first=dd.min();last=dd.max()
     beta=np.linalg.lstsq(xx,yy,rcond=None)[0];err=yy-xx@beta
     influence=xx@np.linalg.inv(xx.T@xx)
     ww=W(first,last)
     for k,side in enumerate(['perp','spot']):
      key=dict(symbol=names[j],session=time,period=tag,block=d,side=side,n=ok.sum())
      slopes.append(dict(**key,sd=scales[k],pred_Q=100*(1-np.sum(e[ok,k]**2)/np.sum(x[ok,k]**2)),resid_corr=np.corrcoef(e[ok].T)[0,1]))
      var=err*influence[:,k+1,None]
      sums=np.zeros((last-first+1,yy.shape[1]))
      np.add.at(sums,dd-first,var)
      lo,hi=np.quantile(ww@sums,[.025,.975],axis=0)+beta[k+1]
      for l,measure in enumerate(targets):
       log.append(dict(**key,measure=measure,impulse=beta[k+1,l],lo=lo[l],hi=hi[l],expected_per_same_unit=beta[k+3,l]))
     if time=='utc00_08' and tag=='26new' and d==1 and names[j] in ['SOL','BTC']:
      ids=np.where(ok)[0]
      event=np.abs(e[ok,0]/scales[0])>1.5
      direction=np.sign(e[ok,0][event])
      for l,measure in enumerate(targets):
       daydiag.append(dict(symbol=names[j],measure=measure,n=event.sum(),mean_signed=(direction*yy[event,l]).mean()))
      # First threshold crossing by calendar time, not by subsequent outcome.
      if event.any():
       point=ids[np.where(event)[0][0]]
       for lag in range(-5,31):
        at=t[point]+lag
        cases.append(dict(symbol=names[j],t_utc=date[point],lag=lag,minute_utc=start+pd.Timedelta(minutes=int(at)),forecast=x[point,0]-e[point,0],sd=scales[0],
        impulse=e[point,0]/scales[0],perp_flow=p.x(at+1,1),spot_flow=s.x(at+1,1),perp_close=p.c[at],move_from_preblock=1e4*np.log(p.c[at]/p.o[t[point]-1])))
  print('local',d,flush=True)
 for name,L in [('response',log),('state',slopes),('events',daydiag),('first',cases)]:write(L,name)
if __name__=='__main__':main()
