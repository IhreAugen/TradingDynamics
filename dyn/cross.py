"""Exploratory timing x memory test, fixed horizon [t+4, t+19)."""
from market import *
from scipy.special import gammaincc
from forward import load as fload,operators,fit as ols
def main():
 assets,clock,ok,ends=fload()
 assert np.array_equal(clock,t)
 a=np.arange(4,19)
 age=4+np.arange(30)
 weight=np.stack([gammaincc(i,age/2.)-gammaincc(i,(age+15)/2.) for i in range(1,5)],axis=-1)
 T=t[:,None]-np.arange(30)
 masks={};startday=0
 for S,op,q,b in assets:
  ok&=(q[t[:,None]+np.arange(20)]>0).all(1)
 for k,end in ends:
  masks[k]=ok&(t>=1440*startday)&(t+19<1440*end);startday=end
 tr=masks['train'];match=masks['match']
 scores=[];paired=[]
 base=pd.read_csv(R/'forward.csv')
 for target in ['flow','price']:
  Y=np.array([2*b[t[:,None]+a].sum(1)/q[t[:,None]+a].sum(1)-1 if target=='flow' else
              10000*(op[t+19]/op[t+4]-1) for S,op,q,b in assets])
  Y/=Y[:,tr].std(axis=1)[:,None]
  pred={}
  for delta in (0,1):
   design=[];history=[];echo=[]
   for (S,*_),y in zip(assets,Y):
    # Reconstruct the additive five-bin functions learned at anchor times.
    x,B,rec=operators(S,t,tr,y-y[tr].mean(),delta)
    co=np.linalg.lstsq(np.column_stack([np.ones(tr.sum()),B[tr]]),x[tr],rcond=None)[0]
    assert np.allclose(co[0]+B@co[1:],x,rtol=0,atol=1e-12)
    xx=np.zeros(T.shape+(4,))+co[0]
    for side,raw in enumerate(S):
     cut=np.quantile(raw[t[tr]-1],[.2,.4,.6,.8]);ix=np.searchsorted(cut,raw[T-1],side='right')
     xx+=np.vstack([co[1+side*4:5+side*4],np.zeros(4)])[ix]
    assert np.allclose(xx[:,0,:],x,rtol=0,atol=1e-12)
    design.append(x);history.append(np.einsum('ijk,jk->ik',xx,weight));echo.append(xx[:,:,0]@weight[:,2])
   for h,F in enumerate([np.stack(design),np.stack(history)]):
    for n in [1,2,3,4]:
     pred[delta,h,n]=ols(F[:,:,:n],Y,match)
    if h==1:pred[delta,h,5]=ols(np.dstack([F[:,:,:2],np.stack(echo)]),Y,match)
  assert np.allclose(pred[0,1,1],pred[1,1,1])
  for tag,sel in list(masks.items())[2:]:
   y=Y[:,sel];yy=(y*y).sum(0)
   loss={k:(p[:,sel]-y)**2 for k,p in pred.items()}
   qs={k:100*(1-v.sum()/yy.sum()) for k,v in loss.items()}
   ref=base.query('period==@tag and target==@target and lead==4').iloc[0]
   for delta in [0,1]:
    for h in [0,1]:
     info=dict(target=target,period=tag,delta=delta,history=h,slots=sel.sum())
     row={f'q{n}':qs[delta,h,n] for n in (1,2,3,4)}
     if h:row['echo3']=qs[delta,h,5]
     else:
      for n in [2,3,4]:assert abs(row[f'q{n}']-ref[('sim' if delta==0 else 'd1')+str(n)])<1e-8
     scores.append(dict(**info,**row))
     contrasts=[('3-2',(delta,h,3),(delta,h,2)),('4-3',(delta,h,4),(delta,h,3))]
     if h:contrasts.extend([('3-echo',(delta,h,3),(delta,h,5)),('3-history',(delta,h,3),(delta,0,3))])
     if delta:contrasts.extend([('3-timing',(delta,h,3),(0,h,3)),('4-timing',(delta,h,4),(0,h,4))])
     for name,l,r in contrasts:
      diff=loss[r]-loss[l]
      lo,hi=interval(100*diff.sum(0),yy,sel)
      paired.append(dict(**info,test=name,diff=qs[l]-qs[r],lo=lo,hi=hi,positive=(diff.sum(1)>0).sum()))
 write(scores,'cross');write(paired,'cross_ci')
if __name__=='__main__':main()
