"""Additional algebraic and out-of-sample checks, no network."""
from market import *
from scipy.special import gammainc
from scipy.linalg import expm
from scipy.integrate import quad_vec
def read(k):return pd.read_csv(R/(k+'.csv'))
def verify():
 for f,total in [('fresh',3179520),('nov',518400)]:
  z=pd.read_csv(O/f/'source.csv');assert z.rows.sum()==total and z.sha256.str.len().eq(64).all()
  for r in z.itertuples():
   with np.load(O/f/f'{r.symbol}_{r.market}_{r.month}.npz') as x:
    assert len(x['op'])==r.rows and (x['quote']==0).sum()==r.zero
 for label in ('flow','price'):
  x=pd.read_csv(R/(label+'_holdout.csv.gz'))
  assert len(x)==74934 and x[['utc','symbol']].duplicated().sum()==0
  r=read('scores').query("scope=='pool' and period=='26new' and target==@label")
  r=r[r.block==(1 if label=='flow' else 5)].iloc[0]
  for k in list(x)[4:]:
   assert abs(100*(1-((x.y-x[k])**2).sum()/(x.y**2).sum())-r[k])<1e-7
 z=read('bridge');assert (z.total-z['between']-z.within).abs().max()<1e-10
 z=read('november');assert z.n.eq(12216).all()
 r=z.query("target=='flow' and early=='free'").iloc[0]
 assert abs(r.gain-.584665318917)<1e-8 and r.pos==6
 assert read('mix').max_error.max()<1e-12
 # Independent check with a joint probability table, nonzero hidden initial state, and nonzero source.
 rng=np.random.default_rng(461);J=rng.exponential(size=(10,10))
 S=J/np.sqrt(J.sum(1)[:,None]*J.sum(0));Z=np.zeros_like(S)
 H=np.block([[Z,S],[S.T,Z]])
 idx=np.arange(20)//2;mass=np.r_[J.sum(1),J.sum(0)];G=np.eye(10)[idx]
 U=G*np.sqrt(mass[:,None]/(mass@G));V=np.linalg.qr(U,mode='complete')[0][:,10:]
 A=U.T@H@U;C=V.T@H@U;D=V.T@H@V
 b=1/3;tau=2;L=np.eye(20)+b*H;Lq=np.eye(10)+b*D
 z0=rng.normal(size=20);m=rng.normal(size=20);eq=np.linalg.solve(L,b*m)
 z=lambda u:eq+expm(-L*u/tau)@(z0-eq)
 err=0
 for u in [.1,1,2,5,15]:
  p=U.T@z(u)
  mem=quad_vec(lambda v:b*b/tau*C.T@expm(-Lq*(u-v)/tau)@(C@U.T@z(v)-V.T@m),0,u)[0]
  rhs=b*U.T@m-(np.eye(10)+b*A)@p-b*C.T@expm(-Lq*u/tau)@V.T@z0+mem
  err=max(err,np.linalg.norm(rhs-U.T@(b*m-L@z(u))))
  v=m.copy();out=np.zeros(20)
  for n in range(1,41):
   out+=b*(-b)**(n-1)*gammainc(n,u/tau)*v
   v=H@v
  assert np.linalg.norm(out-(eq-expm(-L*u/tau)@eq))<1e-12
 assert err<1e-11
 print('Independent convolution error',err)
 print('Checks passed')
if __name__=='__main__':verify()
