"""Forward-looking alternating conditional projections at a fixed target window.
Use FORWARD_BASE if TradingScale is installed outside ../base. No network access.
"""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']: os.environ[key]='1'
from pathlib import Path
from calendar import monthrange
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent
BASE=Path(os.getenv('FORWARD_BASE',ROOT.parent/'base'/'TradingScale'))
OUT=ROOT/'output'
ASSETS=['BTC','ETH','SOL','XRP','BNB','DOGE']
ANCHOR=pd.Timestamp('2025-01-01')
K=5
def months():
    for m in range(5,11):
        paths=[ROOT/'fresh'/f'{s}_{v}_{m}.npz' for s in ASSETS for v in ['perp','spot']]
        if not all(p.exists() for p in paths):break
        yield m

def load():
    fresh=list(months())
    n=365+120+sum(monthrange(2026,m)[1] for m in fresh)
    clock=(np.arange(n)[:,None]*1440+[t for t in range(30,1411,20) if t not in (470,950)]).ravel()
    old=pd.read_csv(BASE/'results'/'times.csv',parse_dates=['utc'])
    assert (ANCHOR+pd.to_timedelta(clock[:len(old)],unit='min')==old.utc).all()
    calm=np.r_[old.calm.to_numpy(bool),np.ones(len(clock)-len(old),bool)]
    assets=[];past=np.ones(len(clock),bool)
    for symbol in ASSETS:
        signals=[]
        for venue in ['spot','perp']:
            stub=f'{symbol}_{venue}'
            inputs=[BASE/a/(stub+'.npz') for a in ('data','extra')]+[ROOT/'fresh'/f'{stub}_{m}.npz' for m in fresh]
            arrays={k:[] for k in ['op','quote','buy']}
            for p in inputs:
                with np.load(p) as z:
                    for k in arrays:arrays[k].append(z[k])
            op,q,b=[np.concatenate(a) for a in arrays.values()]
            assert len(op)==n*1440
            valid=(q>0)&np.isfinite(op+q+b)
            past&=valid[clock[:,None]+np.arange(-30,0)].all(1)
            signals.append(2*b/np.where(valid,q,1)-1)
        assets.append((np.array(signals),op,q,b))
    ends=[('train',120),('match',243),('25calm',365),('26all',485)]
    if fresh:ends.append(('26fresh',n))
    print('Complete additional months',fresh)
    return assets,clock,calm&past,ends

def table(x0,x1,y):
    """Rows condition on x0. Compute both cross-view projections to x1."""
    U=[];sval=[];m=[]
    for j in [0,1]:
        a=x0[j];b=x1[1-j]
        C=np.bincount(a*K+b,minlength=K*K).reshape(K,K)
        p=C.sum(1);q=C.sum(0)
        assert min(p.min(),q.min())>0
        U.append(C/p[:,None]);m.append(np.bincount(a,weights=y,minlength=K)/p)
        sval.append(np.linalg.svd(C/np.sqrt(p[:,None]*q),compute_uv=False)[1])
    return np.array(U),np.array(m),max(sval)

def operators(S,t,tr,Y,d):
    """Future states and outcomes enter only for training rows. Prediction uses S[:, t-1]."""
    cuts=[np.quantile(side[t[tr]-1],[.2,.4,.6,.8]) for side in S]
    def states(u):return np.array([np.searchsorted(c,x[u-1],side='right') for x,c in zip(S,cuts)])
    a,b=states(t)
    full=np.column_stack([(x[:,None]==np.arange(K-1)).astype(float) for x in [a,b]])
    train=[states(t[tr]+k*d) for k in range(4)]
    y=Y[tr]
    H,m,rho=zip(*[table(x,z,y) for x,z in zip(train,train[1:]+train[3:])])
    scores=[];records=[]
    for j in range(4):
        w=m[j].copy()
        norm=lambda values,idx:np.sqrt(np.mean(np.array([v[c] for v,c in zip(values,idx)])**2))
        raw=norm(w,train[j])
        for i in reversed(range(j)):
            w=np.einsum('sij,sj->si',H[i],w[::-1])
        reduced=norm(w,train[0])
        bound=np.prod(rho[:j])
        assert reduced<=raw*bound+1e-11
        score=w[0,a]+w[1,b]
        # Verify membership in the additive current-bin span without fitting.
        rec=full@np.r_[(w[:,:-1]-w[:,[-1]]).ravel()]+w[:,-1].sum()
        assert np.allclose(score,rec,rtol=0,atol=1e-12)
        scores.append(score)
        records.append(dict(order=j+1,endpoint_rms=raw,projected_rms=reduced,ratio=reduced/raw,
                            norm_bound=bound,score_rms=np.std(score[tr])))
    return np.column_stack(scores),full,records

def fit(X,y,M):
    a=X[:,M].reshape(-1,X.shape[-1]);z=y[:,M].ravel()
    mu=a.mean(0);sd=a.std(0)
    b=np.linalg.lstsq((a-mu)/sd,z-z.mean(),rcond=1e-9)[0]
    return ((X-mu)/sd)@b+z.mean()

def block_ci(di,n):
    rows=(np.random.default_rng(1949).integers(n,size=(4000,(n+6)//7,1))+np.arange(7))%n
    W=np.stack([np.bincount(i,minlength=n) for i in rows.reshape(len(rows),-1)[:,:n]])
    def boot(a):return W@np.bincount(di,a.sum(0),minlength=n)
    return boot

def first_link_null(assets,t,d):
    # Hold actual intraday state histograms fixed, permute the ordering of future blocks.
    now=[];later=[]
    for S,*_ in assets:
        cuts=[np.quantile(x[t-1],[.2,.4,.6,.8]) for x in S]
        for xs,k in [(now,0),(later,d)]:
            xs.append([np.searchsorted(c,x[t-1+k],side='right') for x,c in zip(S,cuts)])
    a=np.array(now); b=np.array(later)[:,::-1]
    idx=np.arange(2*len(assets)).reshape(-1,2,1)*(K*K)+K*a
    def estimate(perm):
        C=np.bincount((idx+b[:,:,perm]).ravel(),minlength=2*len(assets)*K*K).reshape(-1,2,K,K)
        S=C/np.sqrt(C.sum(-1,keepdims=True)*C.sum(-2,keepdims=True))
        return np.linalg.svd(S,compute_uv=False)[...,1].max(axis=1)
    real=estimate(np.arange(len(t)))
    rng=np.random.default_rng(319)
    null=np.stack([estimate(np.argsort(t//1440+rng.random(len(t)))) for _ in range(499)])
    real=np.r_[real,real.mean()];null=np.column_stack([null,null.mean(1)])
    return [dict(symbol=s,delta=d,observed=r,median=np.median(x),q95=np.quantile(x,.95),
                 n_perm=len(x),n_ge=(x>=r).sum()) for s,r,x in zip(ASSETS+['mean'],real,null.T)]

def main():
    assets,t,ok,ends=load();OUT.mkdir(exist_ok=True)
    rows=[];se=[];diagnostics=[];nulls=[]
    for lead,deltas in [(4,[0,1]),(16,[0,1,5])]:
        stop=lead+15;valid=ok.copy();label={'flow':[],'price':[]}
        u=np.minimum(t,t.max()//1440*1440+1439-stop)
        for S,op,q,b in assets:
            valid&=(q[u[:,None]+np.arange(stop+1)]>0).all(1)
            w=u[:,None]+np.arange(lead,stop)
            label['flow'].append(2*b[w].sum(1)/np.maximum(q[w].sum(1),1e-14)-1)
            label['price'].append(1e4*(op[u+stop]/op[u+lead]-1))
        masks={};left=0;boots={}
        for name,end in ends:
            mask=valid&(t>=left*1440)&(t+stop<end*1440)
            assert np.array_equal(u[mask],t[mask])
            masks[name]=mask
            if name not in ('train','match'):boots[name]=block_ci(t[mask]//1440-left,end-left)
            left=end
        tr=masks['train'];match=masks['match']
        assert t[tr].max()+stop<t[match].min() and t[match].max()+stop<t[masks['25calm']].min()
        print(lead,{k:int(v.sum()) for k,v in masks.items()})
        if lead==16:
            for d in deltas:nulls.extend(first_link_null(assets,t[tr],d))
        for target,raw in label.items():
            Y=np.array(raw);Y/=Y[:,tr].std(1)[:,None]
            pred={};first=None
            for d in deltas:
                mode='sim' if d==0 else 'd'+str(d)
                X=[];A=[]
                for i,(S,*_) in enumerate(assets):
                    x,controls,info=operators(S,t,tr,Y[i]-Y[i,tr].mean(),d)
                    for record in info:
                        diagnostics.append(dict(lead=lead,target=target,symbol=ASSETS[i],mode=mode,**record))
                    X.append(x);A.append(controls)
                X=np.stack(X);A=np.stack(A)
                if first is None:
                    first=X[:,:,0];pred['bins']=fit(A,Y,match);pred['one']=fit(X[:,:,:1],Y,match)
                else: assert np.array_equal(first,X[:,:,0])
                for n in [2,3,4]:
                    pred[mode+str(n)]=fit(X[:,:,:n],Y,match)
            pairs=[(h+str(n),h+str(n-1)) for h in ['sim']+['d'+str(d) for d in deltas[1:]] for n in (3,4)]
            for d in deltas[1:]:
                h='d'+str(d)
                pairs.extend([(h+'2','one'),(h+'4','sim4'),(h+'4','bins'),(h+'3','sim3')])
            for period,boot in boots.items():
                M=masks[period];y=Y[:,M]
                key=dict(period=period,target=target,lead=lead,slots=M.sum(),days=np.unique(t[M]//1440).size)
                sq={k:(y-p[:,M])**2 for k,p in pred.items()}
                qs={k:100*(1-v.sum()/(y*y).sum()) for k,v in sq.items()}
                rows.append(dict(**key,**qs))
                denom=boot(y*y)
                for high,low in pairs:
                    diff=sq[low]-sq[high]
                    l,r=np.percentile(100*boot(diff)/denom,[2.5,97.5])
                    se.append(dict(**key,later=high,earlier=low,delta_pp=qs[high]-qs[low],lo=l,hi=r,
                                   positive=(diff.sum(axis=1)>0).sum()))
    for name,records in [('forward',rows),('forward_ci',se),('forward_projection',diagnostics),('forward_null',nulls)]:
        pd.DataFrame(records).to_csv(OUT/(name+'.csv'),index=False,float_format='%.12g')
if __name__=='__main__':main()
