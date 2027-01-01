import pickle,glob,sys,importlib.util,numpy as np,soundfile as sf,os,time
from multiprocessing import Pool
s=importlib.util.spec_from_file_location('j','/home/user/MachiToolkit/jarvis.py'); J=importlib.util.module_from_spec(s); s.loader.exec_module(J)
from scipy.signal import fftconvolve
D='m/oww'; E=None; W=16
def emb(x):                                    # une empreinte toutes les 80 ms, comme Jarvis
    global E
    if E is None: E=J.Empreintes(D,avec_hey=False)
    x=np.clip(x*32767,-32768,32767).astype(np.int16); return E._empreintes_bloc(x).reshape(-1,96).astype(np.float32)
def lire(w): return sf.read(w,dtype='float32')[0]
def piece(x,rng):
    n=int(rng.uniform(.15,.6)*16000); h=rng.normal(0,1,n)*np.exp(-6.9*np.arange(n)/n); h[:40]=0; h/=np.sqrt((h**2).sum()); return (x+rng.uniform(.2,.9)*fftconvolve(x,h)[:len(x)]).astype(np.float32)
def positif(a):
    (g,x),fond,seed=a; rng=np.random.default_rng(seed); pre=int(rng.uniform(1.4,1.7)*16000); mot=len(x)
    y=np.concatenate([np.zeros(pre,np.float32),x,np.zeros(16000,np.float32)])
    if rng.random()<.6: y=piece(y,rng)
    f=np.resize(fond,len(y)); p=np.sqrt((x**2).mean()+1e-9); snr=rng.uniform(2,25); y=y+f*p/np.sqrt((f**2).mean()+1e-9)*10**(-snr/20)+rng.normal(0,.001,len(y)); y*=rng.uniform(.08,.9)/max(1e-3,np.abs(y).max())
    e=emb(y.astype(np.float32)); R=[]
    # fin du mot : la fin du son, ou ~0,65 s apres le debut quand une phrase suit
    act=np.abs(x)>.02*np.abs(x).max(); i0=np.argmax(act); i1=len(x)-np.argmax(act[::-1]) if g=='fin' else i0+int(.62*16000)
    t=(pre+i1)/16000; k=int((t*16000/160-76)/8)+1
    for d in range(1,6):
        j=k+d
        if W<=j<=len(e): R.append(e[j-W:j].reshape(-1))
    return np.array(R,np.float32)
def negatif(a):
    x,fond,seed=a; rng=np.random.default_rng(seed); y=np.concatenate([np.zeros(24000,np.float32),x,np.zeros(12000,np.float32)]); 
    if rng.random()<.6: y=piece(y,rng)
    f=np.resize(fond,len(y)); y=y+f*np.sqrt((x**2).mean()+1e-9)/np.sqrt((f**2).mean()+1e-9)*10**(-rng.uniform(3,25)/20); y*=rng.uniform(.08,.9)/max(1e-3,np.abs(y).max()); e=emb(y.astype(np.float32))
    return np.array([e[j-W:j].reshape(-1) for j in range(W,len(e)+1,2)],np.float32)
def parole(w):
    rng=np.random.default_rng(abs(hash(w))%2**32); x=lire(w); x=x*(rng.uniform(.08,.9)/max(1e-3,np.abs(x).max())); e=emb(x); return np.array([e[j-W:j].reshape(-1) for j in range(W,len(e)+1,4)],np.float32)
if __name__=='__main__':
    t0=time.time(); tr=sorted(glob.glob('d/tr/**/*.wav',recursive=True)); rng=np.random.default_rng(0); rng.shuffle(tr); fonds=[lire(w) for w in tr[:150]]; neg=tr[150:150+int(sys.argv[1])]
    P=[];N=[]
    for w in [i for i in range(4) if os.path.exists(f'd/syn_{i}.pkl')]:
        p,n=pickle.load(open(f'd/syn_{w}.pkl','rb')); P+=p;N+=n
    with Pool(4) as po:
        XP=np.concatenate([r for r in po.imap_unordered(positif,[(p,fonds[rng.integers(150)],i) for i,p in enumerate(P*2)],8) if len(r)])
        XN=np.concatenate(po.map(negatif,[(n,fonds[rng.integers(150)],i) for i,n in enumerate(N*2)],8)); XS=np.concatenate([r for r in po.map(parole,neg,8) if len(r)])
    np.savez('d/traits.npz',P=XP,N=XN,S=XS); print('mots',len(P),XP.shape,'voisins',XN.shape,'parole',XS.shape,round(time.time()-t0),'s')
