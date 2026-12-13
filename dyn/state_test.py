"""Test adding a short history to the contemporaneous state, and a restricted coefficient rule."""
from market import *
from higher import q,regress,make
def main():
 data,tr,fit,m=load()
 rows=[];coefs=[]
 d=1
 for target in ['flow','price']:
  if target=='flow':
   y=np.array([p.x(t+16,15) for p,s in data]);v=np.array([p.x(t+15,15) for p,s in data])
  else:
   y=np.array([1e4*(p.o[t+16]/p.o[t+1]-1) for p,s in data]);v=np.array([1e4*(p.c[t+14]/p.c[t-1]-1) for p,s in data])
  scales=y[:,tr].std(1)
  y/=scales[:,None]
  mn=np.stack([make(pair,i,tr,target,1,v[i],scales[i])['stairs'] for i,pair in enumerate(data)])
  age=np.arange(1,30)
  x=np.stack([np.stack([z.x(t[:,None]-np.arange(30),1) for z in pair],axis=1) for pair in data])
  def ew(w):
   weights=np.exp(-(age-1)/w)
   return x[:,:,:,1:]@(weights/weights.sum())
  E,F=ew(2.),ew(10.)
  curr=x[:,:,:,0]
  cuts=np.quantile(curr[:,tr],[.2,.4,.6,.8],axis=1)
  bins=(curr[None,:,:,:]>=cuts[:,:,None,:]).sum(0)
  sat=np.eye(25)[5*bins[:,:,0]+bins[:,:,1]][:,:,:24]
  pred={}
  for prefix,u in [('sat',sat),('raw',curr)]:
   H=np.dstack([u,E,F])
   for name,r in [('0',u),('2',np.dstack([u,E])),('10',np.dstack([u,F])),('both',H),('both2',np.dstack([H,mn[:,:,:2]])),('both3',np.dstack([H,mn[:,:,:3]]))]:
    pred[prefix+name]=regress(r,y,fit)
    if prefix=='raw' and name in ['both','10']:
     H0=r
     c=np.linalg.lstsq(np.column_stack([np.ones(6*fit.sum()),H0[:,fit].reshape(-1,r.shape[-1])]),y[:,fit].ravel(),rcond=1e-9)[0]
     coefs.append(dict(target=target,kind=name,intercept=c[0],**dict(zip(['p_now','s_now']+(['p_2','s_2'] if name=='both' else [])+['p_10','s_10'],c[1:]))))
  for key,r in [('perp',F[:,:,0]),('spot',F[:,:,1]),('common',F.sum(2)/2),('spread',(F[:,:,0]-F[:,:,1])/2)]:
   pred[key]=regress(np.dstack([curr,r]),y,fit)
  for n in (2,3,4):
   pred['slowplus'+str(n)]=regress(np.dstack([curr,F,mn[:,:,:n]]),y,fit)
  restrict=mn@((1/3)*(-1/3)**np.arange(4))
  pred['fixed_no_const']=restrict
  pred['fixed_const']=restrict+(y[:,fit]-restrict[:,fit]).mean()
  pred['rescale']=regress(restrict[:,:,None],y,fit)
  pred['free']=regress(mn,y,fit)
  pred['constant']=np.full_like(y,y[:,fit].mean())
  for per in ['25calm','26early','26new','26low']:
   for scope,ids,sel in [('pool',list(range(6)),m[per]),('BTC_AM',[0],m[per]&asia),('SOL_AM',[2],m[per]&asia)]:
    r=y[ids][:,sel]
    losses={k:(r-a[ids][:,sel])**2 for k,a in pred.items()}
    Q={k:q(r,a[ids][:,sel]) for k,a in pred.items()}
    pairs=[(p+l,p+s) for p in ['raw','sat'] for l,s in [('2','0'),('10','0'),('both','0'),('both','2'),('both','10'),('both2','both'),('both3','both2'),('both3','both')]]
    pairs.extend([('fixed_no_const','constant'),('fixed_const','constant'),('rescale','constant'),('free','rescale'),('rawboth','free')])
    pairs.extend([('raw10',k) for k in ['perp','spot','common','spread','free']]+[('slowplus3','slowplus2'),('slowplus3','raw10'),('slowplus4','raw10')])
    for a,b in pairs:
     diff=losses[b]-losses[a]
     lo,hi=interval(100*diff.sum(0),(r*r).sum(0),sel)
     rows.append(dict(period=per,scope=scope,target=target,early=b,late=a,n=r.size,q_early=Q[b],q_late=Q[a],gain=Q[a]-Q[b],lo=lo,hi=hi,pos=(diff.sum(1)>0).sum()))
 write(rows,'state_test');write(coefs,'state_coefficients')
if __name__=='__main__':main()
