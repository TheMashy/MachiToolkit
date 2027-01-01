# des heures de francais lu -> empreintes (16 bits), un fichier par source
import sys,io,glob,numpy as np,soundfile as sf,pyarrow.parquet as pq,time,os
from multiprocessing import Pool
import train as T
def une(b):
    x=sf.read(io.BytesIO(b),dtype='float32')[0] if isinstance(b,bytes) else sf.read(b,dtype='float32')[0]
    rng=np.random.default_rng(len(x)); x=x*(rng.uniform(.03,.9)/max(1e-3,np.abs(x).max())); return T.emb(x).astype(np.float16)
def source(nom):
    if nom=='fleurs_tr': yield from sorted(glob.glob('d/tr/**/*.wav',recursive=True)); return
    if nom=='fleurs_test': yield from sorted(glob.glob('d/fl/**/*.wav',recursive=True)); return
    f=pq.ParquetFile(f'd/neg/{nom}.parquet')
    for g in range(f.num_row_groups):
        for a in f.read_row_group(g,columns=['audio'])['audio'].to_pylist(): yield a['bytes']
if __name__=='__main__':
    for a in sys.argv[2:]:
        nom,h=a.split(':'); t0=time.time(); R=[];n=0
        with Pool(int(sys.argv[1])) as po:
            for e in po.imap(une,source(nom),4):
                R.append(e); R.append(np.full((1,96),np.nan,np.float16)); n+=len(e)     # NaN : une phrase s'arrete la
                if n>float(h)*45000: po.terminate(); break
        np.save(f'd/neg/e_{nom}.npy',np.concatenate(R)); print(nom,'%.1f h'%(n/45000),round(time.time()-t0),'s',flush=True)
