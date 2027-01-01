# les « Jarvis » et leurs voisins, dans des pieces, des bruits, des volumes et des phrases differents
import pickle,glob,sys,numpy as np,time,os
from multiprocessing import Pool
import train as T
W=16
def voisin_(x,f,rng,amp,snr): return x+f*amp/np.sqrt((f**2).mean()+1e-9)*10**(-snr/20)
def enrouer(x,rng):                          # la meme chose dite en soufflant : le timbre reste, la corde vocale non
    n=512;h=128; f=np.hanning(n); y=np.pad(x,(n,n)); K=(len(y)-n)//h; X=np.fft.rfft(np.stack([y[i*h:i*h+n]*f for i in range(K)])); m=np.log(np.abs(X)+1e-5)
    c=np.fft.irfft(m); c[:,24:-24]=0; e=np.exp(np.fft.rfft(c).real); Z=np.fft.irfft(e*np.exp(2j*np.pi*rng.random(e.shape)))*f; o=np.zeros(len(y)); 
    for i in range(K): o[i*h:i*h+n]+=Z[i]
    o=o[n:-n][:len(x)]; o*=np.sqrt((x**2).mean()/((o**2).mean()+1e-9)); a=rng.uniform(.3,1); return (a*o+(1-a)*x).astype(np.float32)
def presser(x,r,n=480):                      # plus vite ou plus lent, meme hauteur (recollage de tranches)
    f=np.hanning(n); pas=n//2; L=int(len(x)*r); o=np.zeros(L+2*n); w=np.zeros(L+2*n)+1e-3; x=np.pad(x,(0,2*n)); prev=None
    for s in range(0,L,pas):
        a=int(s/r)
        if prev is not None:
            z=x[max(0,a-120):a+120+n]
            if len(z)>=n+1: a=max(0,a-120)+int(np.argmax(np.correlate(z,prev,'valid')))
        g=x[a:a+n]
        if len(g)<n: break
        o[s:s+n]+=g*f; w[s:s+n]+=f; prev=x[a+pas:a+pas+n]
        if len(prev)<n: break
    return (o/w)[:L].astype(np.float32)
def scene(a):
    genre,x,fond,avant,seed=a; rng=np.random.default_rng(seed)
    if rng.random()<.3: x=presser(x,rng.uniform(.62,1.25))
    if rng.random()<.25: x=enrouer(x,rng)
    pre=int(rng.uniform(1.4,1.9)*16000); p=np.sqrt((x**2).mean()+1e-9)
    y=np.concatenate([np.zeros(pre,np.float32),x,np.zeros(13000,np.float32)])
    if rng.random()<.35:                       # quelqu'un parlait juste avant
        q=avant[:int(rng.uniform(.5,1.4)*16000)]; t=max(0,pre-len(q)-int(rng.uniform(.03,.6)*16000)); q=q[-(pre-t):]; y[t:t+len(q)]+=q*p/np.sqrt((q**2).mean()+1e-9)*10**(rng.uniform(-10,4)/20)
    if rng.random()<.55: y=T.piece(y,rng)
    if rng.random()<.3:                        # un micro qui coupe les graves ou les aigus
        k=np.zeros(9); k[4]=1; k[3]=k[5]=rng.uniform(-.35,.35); y=np.convolve(y,k,'same')
    f=np.resize(fond,len(y)); y=voisin_(y,f,rng,p,rng.uniform(2,30)) if rng.random()<.6 else y
    y=y/max(1e-3,np.abs(y).max())*np.exp(rng.uniform(np.log(.012),np.log(.9)))+rng.normal(0,np.exp(rng.uniform(np.log(.0002),np.log(.0015))),len(y)); e=T.emb(y.astype(np.float32))
    if genre is None: return np.array([e[j-W:j] for j in range(W,len(e)+1,2)],np.float16)
    act=np.abs(x)>.02*np.abs(x).max(); i0=np.argmax(act); i1=len(x)-np.argmax(act[::-1]) if genre=='fin' else i0+int(.62*16000); k=int(((pre+i1)/160-76)/8)+1
    return np.array([e[j-W:j] for j in range(k+1,k+6) if W<=j<=len(e)],np.float16).reshape(-1,W,96)
if __name__=='__main__':
    t0=time.time(); n=int(sys.argv[1]); rng=np.random.default_rng(7); tr=sorted(glob.glob('d/tr/**/*.wav',recursive=True)); rng.shuffle(tr); F=[T.lire(w) for w in tr[:300]]; P=[];N=[]
    for f in sorted(glob.glob('d/syn_?.pkl')+glob.glob('d/syn2_?.pkl')+glob.glob('d/syn3_?.pkl')): p,q=pickle.load(open(f,'rb')); P+=p;N+=q
    c=lambda: F[rng.integers(300)]
    with Pool(4) as po:
        XP=np.concatenate([r for r in po.imap_unordered(scene,[(g,x,c(),c(),i) for i,(g,x) in enumerate(P*n,10**6)],16) if len(r)]); print(len(P),XP.shape,round(time.time()-t0),'s',flush=True)
        XN=np.concatenate(list(po.imap_unordered(scene,[(None,x,c(),c(),i) for i,x in enumerate(N*max(1,n-1),2*10**6)],16)))
    np.savez('d/traits3.npz',P=XP,N=XN); print('voisins',len(N),XN.shape,round(time.time()-t0),'s')
