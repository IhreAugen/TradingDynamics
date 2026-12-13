"""Rebuild bar archives from Binance public data. Python 3.12."""
import concurrent.futures as fut, time, urllib.request as req, zipfile, hashlib, io, datetime
from pathlib import Path
import pandas as pd
import numpy as np
O=Path(__file__).resolve().parent
OUT=O/'extra'
OUT.mkdir(exist_ok=True)
CACHE=O.parent/'work'/'future_cache'
CACHE.mkdir(parents=True,exist_ok=True)
NAMES=['BTC','ETH','SOL','XRP','BNB','DOGE']
def grab(url):
 f=CACHE/url.split('data.binance.vision/data/')[1].replace('/','_')
 if f.exists():return f.read_bytes()
 for a in range(3):
  try:
   data=req.urlopen(url,timeout=28).read()
   f.write_bytes(data);return data
  except Exception as exc:
   if a==2: raise
   time.sleep(.6+a)
def one(args):
 venue,symbol,month=args
 prefix={'perp':'futures/um','spot':'spot'}[venue]
 name=symbol+'USDT'
 url=f'https://data.binance.vision/data/{prefix}/monthly/klines/{name}/1m/{name}-1m-2026-{month:02d}.zip'
 try:
  b=grab(url)
  h=hashlib.sha256(b).hexdigest()
  try: chk=grab(url+'.CHECKSUM').decode().split()[0]
  except Exception: chk='missing'
  assert chk=='missing' or chk==h
  with zipfile.ZipFile(io.BytesIO(b)) as z:
   head=z.open(z.namelist()[0]).read(100).split(b',')[0]
  df=pd.read_csv(io.BytesIO(b),compression='zip',skiprows=int(not head.isdigit()),header=None,usecols=[0,1,2,3,4,6,7,8,10])
  start=pd.Timestamp(2026,month,1);end=start+pd.offsets.MonthBegin()
  k=1000 if df[0].iloc[0]>1e14 else 1
  assert (df[0]%k==0).all() and (df[6]-df[0]==60000*k-1).all()
  ti=df[0]//(60000*k)-int(pd.Timestamp(2026,1,1).timestamp()/60)
  assert ti.is_unique and ti.is_monotonic_increasing
  assert ti.iloc[0]>=(start-pd.Timestamp(2026,1,1)).days*1440 and ti.iloc[-1]<(end-pd.Timestamp(2026,1,1)).days*1440
  assert (df[3]>0).all() and (df[2]>=df[[1,4]].max(axis=1)).all() and (df[3]<=df[[1,4]].min(axis=1)).all()
  assert df[10].between(0,df[7]).all()
  gap=(end-start).days*1440-len(ti)
  np.savez(CACHE/f'{symbol}_{venue}_{month}.npz',t=ti.to_numpy(),op=df[1].to_numpy(),cl=df[4].to_numpy(),quote=df[7].to_numpy(),buy=df[10].to_numpy(),count=df[8].to_numpy().astype('int32'))
  print(venue,symbol,month,len(df),gap,chk==h,flush=True)
  return dict(venue=venue,symbol=symbol,month=month,url=url,sha256=h,verified=chk==h,gaps=gap,zeros=int((df[7]==0).sum()),rows=len(df))
 except Exception as e:
  print('BAD',args,repr(e),flush=True); return dict(venue=venue,symbol=symbol,month=month,url=url,error=repr(e))
def combine(venue,symbol):
 arr={field:np.full(120*1440,np.nan) for field in ['op','cl','quote','buy','count']}
 for m in range(1,5):
  a=np.load(CACHE/f'{symbol}_{venue}_{m}.npz')
  for col in arr:arr[col][a['t']]=a[col]
 np.savez_compressed(OUT/f'{symbol}_{venue}.npz',**arr)
if __name__=='__main__':
 with fut.ThreadPoolExecutor(7) as pool:
  records=list(pool.map(one,[(v,s,m) for v in ['perp','spot'] for m in range(1,5) for s in NAMES]))
 df=pd.DataFrame(records)
 df.to_csv(OUT/'sources.csv',index=False)
 for v in ['perp','spot']:
  for s in NAMES:
   if df.query("venue==@v and symbol==@s").rows.count()==4:combine(v,s)
