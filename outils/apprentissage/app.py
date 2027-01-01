# un petit reseau de convolutions sur 1,28 s d'empreintes ; apprend surtout de ce qui le trompe
import numpy as np,jax,jax.numpy as jnp,time,sys,pickle,glob,os
W=16; t0=time.time(); G=int(os.environ.get('GRAINE','0')); rng=np.random.default_rng(G); D=[np.load(f) for f in os.environ.get('TRAITS','d/traits2.npz').split(',')]; P=np.concatenate([d['P'] for d in D]);V=np.concatenate([d['N'] for d in D])
def fen(nom):                                   # toutes les fenetres d'une source, sans traverser une fin de phrase
    e=np.load(f'd/neg/e_{nom}.npy'); nan=np.isnan(e[:,0]).astype(np.int32); c=np.r_[0,np.cumsum(nan)]; i=np.arange(len(e)-W+1); return e,i[(c[i+W]-c[i])==0]
SRC=[fen(n) for n in sys.argv[1].split(',')]
class Div:
    def __init__(s,F): s.a=[np.memmap(f,np.float16,'r').reshape(-1,W,96) for f in F]; s.n=np.cumsum([0]+[len(a) for a in s.a])
    def __len__(s): return int(s.n[-1])
    def __getitem__(s,i):
        i=np.asarray(i); o=np.empty((len(i),W,96),np.float16); k=np.searchsorted(s.n,i,'right')-1
        for j in np.unique(k): m=k==j; o[m]=s.a[j][i[m]-s.n[j]]
        return o
A=Div(sorted(glob.glob('d/neg/acav_?.bin')))
E=np.concatenate([e for e,_ in SRC]); o=np.cumsum([0]+[len(e) for e,_ in SRC]); I=np.concatenate([i+b for (_,i),b in zip(SRC,o)]); print('positifs',len(P),'voisins',len(V),'francais',len(I),'divers',len(A),round(time.time()-t0),'s',flush=True)
def F(i): return E[i[:,None]+np.arange(W)]
s=np.concatenate([F(rng.choice(I,20000)),A[rng.choice(len(A),20000)]]).astype(np.float32); mu=s.mean((0,1)); sd=s.std((0,1))+1e-3; C=48
def init(k):
    ks=jax.random.split(k,5); g=lambda k,*f:jax.random.normal(k,f)*np.sqrt(2/np.prod(f[:-1]))
    return dict(w1=g(ks[0],96,C),b1=jnp.zeros(C),w2=g(ks[1],3*C,C),b2=jnp.zeros(C),w3=g(ks[2],3*C,C),b3=jnp.zeros(C),w4=g(ks[3],12*C,48),b4=jnp.zeros(48),w5=g(ks[4],48,1)*.1,b5=jnp.zeros(1))
def net(p,x,k=None,q=0.):
    dr=(lambda h,i: h*jax.random.bernoulli(jax.random.fold_in(k,i),1-q,h.shape)/(1-q)) if k is not None else (lambda h,i:h)
    h=jax.nn.relu(x@p['w1']+p['b1']); h=dr(h,1)
    c=lambda h:jnp.concatenate([h[:,:-2],h[:,1:-1],h[:,2:]],-1)
    h=jax.nn.relu(c(h)@p['w2']+p['b2']); h=dr(h,2); h=jax.nn.relu(c(h)@p['w3']+p['b3']); h=h.reshape(h.shape[0],-1); h=dr(h,3); h=jax.nn.relu(h@p['w4']+p['b4']); return (dr(h,4)@p['w5']+p['b5'])[:,0]
def perte(p,x,y,w,k): z=net(p,x,k,.15); y=y*.98+.005; return (w*(jnp.maximum(z,0)-z*y+jnp.log1p(jnp.exp(-jnp.abs(z))))).mean()+2e-5*sum((v**2).sum() for n,v in p.items() if n[0]=='w')
@jax.jit
def pas(p,m,v,t,x,y,w,k,lr):
    g=jax.grad(perte)(p,x,y,w,k); m=jax.tree.map(lambda a,b:.9*a+.1*b,m,g); v=jax.tree.map(lambda a,b:.999*a+.001*b*b,v,g)
    return jax.tree.map(lambda a,b,c:a-lr*(b/(1-.9**t))/(jnp.sqrt(c/(1-.999**t))+1e-8),p,m,v),m,v
note=jax.jit(net)
def noter(p,f,n,b=8192): return np.concatenate([np.asarray(note(p,jnp.asarray((f(slice(i,i+b)).astype(np.float32)-mu)/sd))) for i in range(0,n,b)])
p=init(jax.random.PRNGKey(G)); m=jax.tree.map(jnp.zeros_like,p); v=m; moy=p; t=0; N=int(sys.argv[2]); T=int(sys.argv[3]); dur_f=rng.choice(I,20000); dur_a=rng.choice(len(A),20000); key=jax.random.PRNGKey(G+1); vp=rng.permutation(len(V))
for tour in range(T):
    poids=1+2.*tour/max(1,T-1)
    for _ in range(N):
        t+=1; x=np.concatenate([P[rng.integers(len(P),size=160)],V[rng.integers(len(V),size=96)],F(rng.choice(I,64)),A[rng.integers(len(A),size=64)],F(rng.choice(dur_f,160)),A[rng.choice(dur_a,224)]]).astype(np.float32); x=(x-mu)/sd; x+=rng.normal(0,.12,x.shape).astype(np.float32)
        y=np.zeros(len(x),np.float32); y[:160]=1; w=np.where(y>0,1.,poids).astype(np.float32); lr=2e-3*min(1,t/200)*(.5+.5*np.cos(np.pi*t/(N*T)))+1e-5
        key,k=jax.random.split(key); p,m,v=pas(p,m,v,t,x,y,w,k,lr); moy=jax.tree.map(lambda a,b:.995*a+.005*b,moy,p) if t>300 else p
    if tour<T-1:
        j=np.sort(rng.choice(I,min(len(I),500000),replace=False)); za=noter(moy,lambda s:F(j[s]),len(j)); ka=np.argsort(-za)[:12000]; dur_f=j[ka]; ja=np.sort(rng.choice(len(A),500000,replace=False)); zb=noter(moy,lambda s:A[ja[s]],len(ja)); kb=np.argsort(-zb)[:12000]; dur_a=ja[kb]
        q=lambda z,s:int((1/(1+np.exp(-z))>s).sum()); print('tour',tour,'fr>.5',q(za,.5),'divers>.5',q(zb,.5),round(time.time()-t0),'s',flush=True)
pickle.dump(dict(mu=mu,sd=sd,**{k:np.asarray(v,np.float32) for k,v in moy.items()}),open(sys.argv[4],'wb')); print('fait',round(time.time()-t0),'s')
