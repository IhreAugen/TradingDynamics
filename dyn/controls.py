"""Pooled nested Q² diagnostics, conditioned only on completed observations."""
from market import names,t,load,np,interval,asia,write,R,pd
from higher import make,regress,q

EDGES=[0,1,2,5,10,15,30]
def past(pair,view,tr):
    k=1 if view=='spot' else 0
    bars=pair[k]
    fun=bars.r if view=='ret' else bars.x
    z=np.column_stack([fun(t-low,high-low) for low,high in zip(EDGES,EDGES[1:])])
    return (z-z[tr].mean(0))/z[tr].std(0)

def peer(x):return (x.sum(0,keepdims=True)-x)/(len(names)-1)

def main():
    data,tr,fit,masks=load()
    v=np.stack([p.x(t+15,15) for p,_ in data])
    y=np.stack([p.x(t+16,15) for p,_ in data])
    scales=y[:,tr].std(1)
    y/=scales[:,None]
    f=[make(pair,j,tr,'flow',1,v[j],scales[j]) for j,pair in enumerate(data)]
    stairs=np.stack([x['stairs'][:,:3] for x in f])
    raw=np.stack([x['raw'] for x in f])
    perp,spot,returns=[np.stack([past(pair,k,tr) for pair in data]) for k in ['perp','spot','ret']]
    both=np.dstack((perp,spot))
    c=np.dstack((both,peer(both)))
    d=np.dstack((c,returns,peer(returns)))
    groups={'none':None,'raw4':raw,'A':perp,'B':both,'C':c,'D':d,'D_raw4':np.dstack((d,raw))}
    rows=[]
    for group,x in groups.items():
        base=np.full_like(y,y[:,fit].mean()) if x is None else regress(x,y,fit)
        combo=stairs if x is None else np.dstack((x,stairs))
        plus2=regress(combo[:,:,:-1],y,fit);plus3=regress(combo,y,fit)
        assert np.all(np.isfinite(plus3))
        for scope,ids,sub in [('pool',list(range(6)),masks['26new']),('SOL_AM',[2],masks['26new']&asia),('BTC_AM',[0],masks['26new']&asia)]:
            actual=y[ids][:,sub]
            a,b,r=[u[ids][:,sub] for u in (base,plus2,plus3)]
            diff=(actual-b)**2-(actual-r)**2
            lo,hi=interval(100*diff.sum(0),(actual**2).sum(0),sub)
            rows.append(dict(period='26new',scope=scope,target='flow',block=1,control=group,
                      n=actual.size,n_control=combo.shape[2]-3,base=q(actual,a),
                      plus2=q(actual,b),plus3=q(actual,r),delta=q(actual,r)-q(actual,b),
                      lo=lo,hi=hi,positive=(diff.mean(1)>0).sum()))
    write(rows,'controls')
    print(pd.DataFrame(rows)[['scope','control','base','plus2','plus3','delta','lo','hi']].round(6).to_string(index=False))
    if (R/'scores.csv').exists():
        ref=pd.read_csv(R/'scores.csv').query("target=='flow' and block==1 and period=='26new'").set_index('scope')
        for row in rows:
            src=ref.loc[row['scope']]
            if row['control']=='none': assert np.allclose([row['plus2'],row['plus3']],[src.stairs2,src.stairs3],atol=1e-8,rtol=0)
            if row['control']=='raw4': assert np.allclose([row['base'],row['plus2'],row['plus3']],[src.raw4,src.raw4plus2,src.raw4plus3],atol=1e-8,rtol=0)
if __name__=='__main__':main()
