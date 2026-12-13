"""Diagnostic (not a tradable prediction). Can the other market's next bin screen off the endpoints?"""
from market import *
def diagnostic(a,b,c,sel,k):
 # a,c continuous one minute pressure, b midpoint bin; within-day sufficient statistics.
 # Three statistics normalized by the same marginal SDs. Sample estimates recomputed in each block replicate.
 day=days[sel]; l=day.min(); n=day.max()-l+1
 z=np.column_stack([np.ones(len(day)),a,c,a*c,a*a,c*c])
 total=np.zeros((n,k,6))
 np.add.at(total,(day-l,b),z)
 def estimate(u):
  N,x,y,xy,xx,yy=u.sum(1).T
  denom=np.sqrt((xx-x*x/N)*(yy-y*y/N))
  tmp=np.divide(u[:,:,1]*u[:,:,2],u[:,:,0],where=u[:,:,0]>0,out=np.zeros_like(u[:,:,0])).sum(1)
  return np.column_stack([(xy-x*y/N)/denom,(tmp-x*y/N)/denom,(xy-tmp)/denom])
 central=estimate(total.sum(0,keepdims=True))[0]
 assert abs(central[0]-central[1]-central[2])<1e-10
 reps=estimate((W(l,l+n-1)@total.reshape(n,-1)).reshape(-1,k,6))
 return np.column_stack([central,np.quantile(reps,[.025,.975],axis=0).T])
def main():
 data,tr,fit,masks=load()
 rows=[]
 for d in [1,5,15]:
  for j,pair in enumerate(data):
   for swap in (0,1):
    A,B=pair[swap],pair[1-swap]
    i=t+2*d
    good=A.good(i,1)&B.good(t+d,1)&A.good(t+d,1)
    x=A.x(t,1);z=A.x(i,1);y=B.x(t+d,1)
    for k in [5,10]:
     cut=np.quantile(B.x(t[tr],1),np.arange(1,k)/k)
     bins=np.searchsorted(cut,y,side='right')
     same=np.searchsorted(np.quantile(A.x(t[tr],1),np.arange(1,k)/k),A.x(t+d,1),side='right')
     for cond,codes,num in [('other',bins,k),('same',same,k),('both',bins*k+same,k*k)]:
      if k==10 and cond!='other':continue
      for label,sub in [('AM',asia),('all',np.ones(len(t),bool))]:
       sel=masks['26new']&sub&good
       acut=np.quantile(A.x(t[tr],1),np.arange(1,5)/5)
       for ends,xa,zc in [('raw',x,z),('rank5',np.searchsorted(acut,x,side='right'),np.searchsorted(acut,z,side='right'))]:
        if ends=='rank5' and k>5:continue
        for subset,mask in [('26new',sel),('26low',sel&masks['26low'])]:
         if subset=='26low' and (cond!='both' or swap or ends!='rank5'):continue
         result=diagnostic(xa[mask],codes[mask],zc[mask],mask,num)
         row=dict(symbol=names[j],series=['perp','spot'][swap],session=label,delta=d,bins=k,cond=cond,endpoints=ends,period=subset,n=mask.sum())
         for keys,values in zip(['total','between','within'],result):
          row.update(dict(zip([keys,keys+'_lo',keys+'_hi'],values)))
         rows.append(row)
 write(rows,'bridge')
if __name__=='__main__':main()
