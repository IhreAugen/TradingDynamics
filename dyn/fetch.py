from pathlib import Path
import urllib.request as url, time,hashlib,zipfile,io
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, numpy as np
O=Path(__file__).resolve().parent
D=O/'fresh';D.mkdir(exist_ok=True)
C=O/'work'/'cache';C.mkdir(parents=True,exist_ok=True)
def get(u,path):
 if path.exists():return path.read_bytes()
 for i in range(3):
  try:
   b=url.urlopen(u,timeout=19).read()
   path.write_bytes(b);return b
  except Exception as e:
   if i==2 or getattr(e,'code',0)==404:raise
   time.sleep(1)
def task(args):
 m,s,k=args
 tag=f'{s}_{k}_{m}';name=s+'USDT';venue='spot' if k=='spot' else 'futures/um'
 u=f'https://data.binance.vision/data/{venue}/monthly/klines/{name}/1m/{name}-1m-2026-{m:02d}.zip'
 r=dict(symbol=s,month=m,market=k,url=u)
 try:
  raw=get(u,C/(tag+'.zip'))
  sha=hashlib.sha256(raw).hexdigest()
  assert sha==get(u+'.CHECKSUM',C/(tag+'.CHECKSUM')).decode().split()[0]
  z=zipfile.ZipFile(io.BytesIO(raw))
  header=not z.open(z.namelist()[0]).read(30).split(b',')[0].isdigit()
  f=pd.read_csv(io.BytesIO(raw),compression='zip',skiprows=int(header),header=None)
  scale=1000 if f[0][0]>1e14 else 1
  start=pd.Timestamp(2026,m,1,tz='UTC')
  t=pd.to_datetime(f[0],unit='us' if scale==1000 else 'ms',utc=True)
  assert t.tolist()==pd.date_range(start,start+pd.offsets.MonthBegin(),freq='min',inclusive='left').tolist()
  assert (f[6]-f[0]==60000*scale-1).all() and (f[3]>0).all() and f[10].between(0,f[7]).all()
  np.savez_compressed(D/(tag+'.npz'),op=f[1].to_numpy(float),cl=f[4].to_numpy(float),quote=f[7].to_numpy(float),buy=f[10].to_numpy(float),count=f[8].to_numpy(float))
  r.update(sha256=sha,rows=len(t),zero=int((f[7]==0).sum()))
  print(tag,len(t),flush=True)
 except Exception as e:
  print(tag,str(e),flush=True);r['error']=str(e)
 return r
if __name__=='__main__':
 with ThreadPoolExecutor(7) as pool:
  jobs=[(m,s,k) for m in range(5,11) for s in ['SOL','BTC','ETH','XRP','BNB','DOGE'] for k in ['perp','spot']]
  rows=list(pool.map(task,jobs))
 pd.DataFrame(rows).to_csv(D/'source.csv',index=False)
