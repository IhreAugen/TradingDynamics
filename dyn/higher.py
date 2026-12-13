"""Fixed scales, timing, order-three controls, and exact elimination after fixing the model."""
from market import *
from scipy.special import gammaincc
from scipy.linalg import expm, null_space
from collections import defaultdict
b=1/3;tau=2.
L=defaultdict(list)
def record(output,key,**kw):L[output].append(dict(**key,**kw))
def regress(X,y,mask):
 u=X[:,mask].reshape(-1,X.shape[-1]);v=y[:,mask].ravel()
 mean=u.mean(0);sd=u.std(0);sd[sd<1e-14]=1.
 w=np.linalg.lstsq((u-mean)/sd,v-v.mean(),rcond=1e-8)[0]
 return ((X-mean)/sd)@w+v.mean()
def q(y,f):return 100*(1-((y-f)**2).sum()/(y*y).sum())
def table(i,j,v,k):
 a=np.bincount(i*k+j,minlength=k*k).reshape(k,k)
 p=a.sum(1);r=a.sum(0);z=np.zeros((k,k));pi=np.r_[p,r]/(2*len(v))
 m=np.r_[np.bincount(i,v-v.mean())/p,np.bincount(j,v-v.mean())/r]
 S=a/np.sqrt(p[:,None]*r[None,:])
 W=np.block([[z,S],[S.T,z]])
 H=W*np.sqrt(pi[None,:]/pi[:,None])
 assert np.allclose(H.sum(1),1)
 return m,H,W,pi
def elimination(key,iw,jw,v,baseH,basem):
 # Work in whitened coordinates. U and V are isometries onto retained and omitted subspaces.
 m,H,W,pi=table(iw,jw,v,10)
 G=np.eye(20//2)[np.arange(20)//2]
 mass=pi@G
 U=G*np.sqrt(pi[:,None]/mass[None,:]); V=null_space(U.T)
 A=U.T@W@U;C=V.T@W@U;D=V.T@W@V
 y=m*np.sqrt(pi);yp=U.T@y;yq=V.T@y
 assert np.allclose(A,baseH*np.sqrt(mass[:,None]/mass[None,:])) and np.allclose(yp,basem*np.sqrt(mass))
 gap=C.T@C
 assert np.max(abs(U.T@W@W@U-A@A-gap))<1e-12
 direct=A@A@yp
 via=gap@yp
 source=U.T@W@W@V@yq
 proj=U.T@W@W@y
 assert np.allclose(proj,direct+via+source)
 eig,Rq=np.linalg.eigh(D)
 rates=(1+b*eig)/tau
 weights=b*b/tau*np.sum((Rq.T@C)**2,1)
 def K(u):return (b*b/tau)*C.T@Rq@np.diag(np.exp(-rates*u))@Rq.T@C
 assert np.allclose(K(0),b*b/tau*gap)
 for time in [0.,1.,2.,3.,5.,10.,15.,30.]:
  k=K(time)
  assert np.linalg.eigvalsh(k).min()>-1e-11
  record('kernel',key,age=time,trace_k=np.trace(k),trace_ratio=np.trace(k)/weights.sum(),bound=np.exp(-(1-b)*time/tau))
 # Check real-time reduction against full system with a constant step input and visible plus hidden source.
 # Auxiliary state w(t) = int exp[-(I+bD)(t-u)/tau] (C p(u)-yq) du/tau. y_hidden = -b w.
 n=len(A);I=np.eye(n)
 reduced=np.block([[I+b*A,-b*b*C.T],[-C,I+b*D]])
 force=np.r_[b*yp,-yq]
 full=np.eye(20)+b*W
 errors=[];errs_bare=[]
 for t0 in [.5,1.,2.,5.,15.]:
  true=U.T@np.linalg.solve(full,(np.eye(20)-expm(-full*t0/tau))@(b*y))
  corrected=np.linalg.solve(reduced,(np.eye(20)-expm(-reduced*t0/tau))@force)[:n]
  bare=np.linalg.solve(I+b*A,(I-expm(-(I+b*A)*t0/tau))@(b*yp))
  errors.append(np.linalg.norm(corrected-true));errs_bare.append(np.linalg.norm(bare-true)/np.linalg.norm(true))
 assert max(errors)<1e-11
 record('mix',key,rel_hidden=np.linalg.norm(via)/np.linalg.norm(direct),
  rel_source=np.linalg.norm(source)/np.linalg.norm(direct),direct_rms=np.linalg.norm(direct),
  path_rms=np.linalg.norm(via),source_rms=np.linalg.norm(source),projected_rms=np.linalg.norm(proj),
  cosine=np.dot(proj,direct)/np.linalg.norm(proj)/np.linalg.norm(direct),
  trace_tau=np.sum(weights/rates)/np.sum(weights),min_tau=min(1/rates),max_tau=max(1/rates),
  max_error=max(errors),bare_error15=errs_bare[-1])
 return [a/np.sqrt(mass) for a in [direct,via,source,proj]]
def make(pair,j,tr,kind,delta,prior,scale):
 key=dict(symbol=names[j],block=delta,target=kind)
 # u is the end of the block. Last one used for differencing or predictive residuals only.
 u=np.maximum(t[:,None]-np.arange(0,31,delta),delta)
 a,beta=[z.x(u,delta) for z in pair]
 I,J=[np.searchsorted(np.quantile(x[tr,0],np.arange(1,10)/10),x,side='right') for x in [a,beta]]
 i,jj=I//2,J//2
 m,H,W,pi=table(i[tr,0],jj[tr,0],prior[tr],5)
 comp=elimination(key,I[tr,0],J[tr,0],prior[tr],H,m)
 k=5;P=np.sqrt(pi)
 ev,U=np.linalg.eigh(W)
 # Discard the constant +/- 1 modes. The largest nonconstant pair shares squared eigenvalue rho^2.
 r=np.linalg.svd(W[:5,5:],compute_uv=False)[1]
 use=np.isclose(abs(ev),r,atol=1e-9)
 hv=H@H@m
 top=(U[:,use]@(U[:,use].T@(m*P)))*r**2/P
 energy=np.sum(pi*top**2)/np.sum(pi*hv**2)
 mn=(m*P)@U
 for l in range(4):
  take=(ev**l*mn)**2
  record('modes',key,order=l+1,rho=r,leading_fraction=take[use].sum()/take.sum(),norm=np.sqrt(take.sum()),lambda2=r*r)
 age=1+np.arange(0,30,delta)
 J0=jj+k
 def obs(v):
  return (v[i]+v[J0])/scale
 init=obs(m)
 features=defaultdict(list)
 v=m.copy()
 for n in range(1,5):
  x=obs(v)
  w=gammaincc(n,age/tau)-gammaincc(n,(age+15)/tau)
  def add(label,x0):features[label].append(x0@w)
  add('stairs',x[:,:-1])
  # Initial state equal to equilibrium of block just before the history. Hold the last known input fixed.
  dx=x[:,:-1]-x[:,1:]
  dx[t<30+delta,-1]=0
  add('level',dx)
  # Best linear one-block prediction of the order-n series from its own previous two venue scores.
  loc=tr&(t>=30+delta)
  z1=v[i[:,1]]/scale;z2=v[J0[:,1]]/scale
  X=np.column_stack([np.ones(loc.sum()),z1[loc],z2[loc]])
  fit=np.linalg.lstsq(X,x[loc,0],rcond=1e-9)[0]
  innov=x[:,:-1]-(fit[0]+fit[1]*v[i[:,1:]]/scale+fit[2]*v[J0[:,1:]]/scale)
  innov[t<30+delta,-1]=0
  add('innov',innov)
  add('repeat',init[:,:-1])
  if n<=2:
   for xx in [a,beta]:add('raw',xx[:,:-1])
  if n==3:
   add('top',obs(top)[:,:-1])
   add('path',obs(comp[1])[:,:-1])
   add('source',obs(comp[2])[:,:-1])
   add('project',obs(comp[3])[:,:-1])
   assert np.allclose(comp[0],v)
  v=H@v
 return {k:np.column_stack(q) for k,q in features.items()}
def eval_all(target,d,X,Y,fit,masks,scale):
 key=dict(target=target,block=d)
 f=X['stairs'];u=f[:,:,:2]
 models={'raw4':X['raw'],'memory4':X['repeat'],'echo3':np.dstack((u,X['repeat'][:,:,2])),
        'top3':np.dstack((u,X['top'])),'path3':np.dstack((u,f[:,:,2:3]+X['path'])),
        'project3':np.dstack((u,X['project'])),'raw4plus3':np.dstack((X['raw'],f[:,:,:3])),
        'raw4plus2':np.dstack((X['raw'],u)),'raw4plus4':np.dstack((X['raw'],f))}
 for method in ['stairs','level','innov']:
  for l in range(1,5):models[method+str(l)]=X[method][:,:,:l]
 for method in ['stairs','level','innov']:
  for n in (2,3,4):
   z=models[method+str(n)][:,fit].reshape(-1,n);v=Y[:,fit].ravel()
   mu=z.mean(0);sd=z.std(0)
   slopes=np.linalg.lstsq((z-mu)/sd,v-v.mean(),rcond=1e-8)[0]/sd
   for k in range(n):record('coefficients',key,method=method,n=n,order=k+1,coef=slopes[k],feature_sd=sd[k],scaled=slopes[k]*sd[k],constant=v.mean()-mu@slopes,reference=b*(-b)**k)
 pred={k:regress(q,Y,fit) for k,q in models.items()}
 theor=b*(-b)**np.arange(4)
 pred['fixed']=X['stairs']@theor;pred['fixedLevel']=X['level']@theor
 # In 2 by 2 centered tables M3 is exactly rho^2 M1. In five bins measure the degree of mixing.
 for j,name in enumerate(names):
  x=f[j,fit,2];y=X['repeat'][j,fit,2]
  record('collinear',dict(**key,symbol=name),corr=np.corrcoef(x,y)[0,1],
   path_norm=np.linalg.norm(X['path'][j,fit])/np.linalg.norm(x),
   proj_corr=np.corrcoef(x,X['project'][j,fit,0])[0,1])
 contrasts=[('stairs3','stairs2'),('stairs4','stairs3'),('stairs4','raw4'),('stairs3','echo3'),
  ('stairs3','top3'),('path3','stairs3'),('project3','stairs3'),('level4','stairs4'),('innov4','stairs4'),
  ('level3','level2'),('innov3','innov2'),('raw4plus3','raw4plus2'),('raw4plus4','raw4')]
 for period,mask in masks.items():
  for scope,ids,sub in [('pool',list(range(6)),mask),('SOL_AM',[2],mask&asia),('BTC_AM',[0],mask&asia)]:
   y=Y[ids][:,sub]
   preds={k:z[ids][:,sub] for k,z in pred.items()}
   info=dict(**key,period=period,scope=scope,n=y.size,slots=sub.sum())
   qs={k:q(y,p) for k,p in preds.items()}
   record('scores',info,**qs)
   if target=='price':
    record('gross',info,**{k:np.mean(np.sign(p)*y*scale[ids,None]) for k,p in preds.items()})
   for k,l in contrasts:
    diff=(y-preds[l])**2-(y-preds[k])**2
    a,c=interval(100*diff.sum(0),(y**2).sum(0),sub)
    record('paired',info,later=k,earlier=l,delta=qs[k]-qs[l],lo=a,hi=c,positive=(diff.mean(1)>0).sum())
   if scope=='pool' and period=='26new':
    for j,name in enumerate(names):
     record('symbols',dict(**key,symbol=name),**{k:q(y[j],p[j]) for k,p in preds.items()})
  if d==(1 if target=='flow' else 5) and period=='26new':
   frames=[]
   for j,name in enumerate(names):
    frames.append(pd.DataFrame(dict(utc=date[mask],symbol=name,low=masks['26low'][mask],y=Y[j,mask],
      **{k:z[j,mask] for k,z in pred.items() if k in ['stairs2','stairs3','stairs4','raw4','echo3','level4','innov4','top3','path3','project3']})))
   pd.concat(frames).to_csv(R/(target+'_holdout.csv.gz'),index=False,float_format='%.11g',compression={'method':'gzip','mtime':0})
def main():
 data,tr,fit,masks=load()
 for target in ['flow','price']:
  if target=='flow':
   prior=np.stack([p.x(t+15,15) for p,_ in data])
   y=np.stack([p.x(t+16,15) for p,_ in data])
  else:
   prior=np.stack([1e4*(p.c[t+14]/p.c[t-1]-1) for p,_ in data])
   y=np.stack([1e4*(p.o[t+16]/p.o[t+1]-1) for p,_ in data])
  scale=y[:,tr].std(1)
  for d in [1,5,15]:
   out=[make(pair,j,tr,target,d,prior[j],scale[j]) for j,pair in enumerate(data)]
   X={k:np.stack([v[k] for v in out]) for k in out[0]}
   eval_all(target,d,X,y/scale[:,None],fit,masks,scale)
   print(target,d,'ok',flush=True)
 for key,rows in L.items():write(rows,key)
 old=pd.read_csv(BASE/'results'/'validation.csv')
 check=[]
 for row in L['scores']:
  if row['scope']!='pool' or row['period'] not in ['25calm','26early']:continue
  comp=old[(old.period==('25calm' if row['period']=='25calm' else '26all'))&(old.target==row['target'])&(old.minutes==row['block'])]
  if len(comp):
   for f,g in zip(['one','two','three','four','raw4'],['stairs1','stairs2','stairs3','stairs4','raw4']):
    check.append(abs(comp.iloc[0][f]-row[g]))
 print('old scores',len(check),'max error',max(check))
 assert max(check)<1e-7
if __name__=='__main__':main()
