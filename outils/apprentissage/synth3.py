# deuxieme fournee : les voix de Pocket TTS et de Supertonic 3 ; estelle et M3/F3 restent pour juger
import os; os.environ['FILS']='1'
import sys,pickle,time,numpy as np; from scipy.signal import resample_poly; from math import gcd; import voix as V, glob
w=int(sys.argv[1]); dur=float(sys.argv[2]); rng=np.random.default_rng(900+w)
def r16(x,sr): g=gcd(int(sr),16000); return resample_poly(x,16000//g,sr//g).astype(np.float32)
def couper(x):
    r=np.convolve(x**2,np.ones(160)/160,'same'); on=np.nonzero(r>1e-4*max(r.max(),1e-9)*3)[0]; return x[max(0,on[0]-400):on[-1]+600] if len(on) else x
def autre(x,a=.86,b=1.16): r=rng.uniform(a,b); n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x).astype(np.float32)
POS=["Jarvis.","Jarvis !","Jarvis ?","Jarvis…","Jarviss.","Jarvisse.","Jarvisse ?","Charvis ?","Charvisse.","Djarvis.","Jervis.","Jârvis !","Jarviiis !","Hé Jarvis.","Hé, Jarvis !","OK Jarvis.","Dis Jarvis.","Eh Jarvis ?","Bon, Jarvis.","Jarvis, Jarvis !"]
SUITE=["baisse le son.","allume la lumière.","quelle heure est-il ?","mets de la musique.","tu m'entends ?","arrête.","il fait quel temps ?","mets pause.","ouvre Spotify.","note ça."]
NEG=["J'arrive.","Travis.","J'avais dit.","Le jardin.","Service.","À votre service.","Marvel.","J'ai ravi.","Au revoir.","Arrivé.","C'est l'avis de tous.","Je vis ici.","Harvey.","Javel.","Charisme.","J'arrive vite.","Il a servi.","À vis.","Il ravit tout le monde.","J'avise.","Jarry.","Mars, vis-à-vis.","Ça me ravit.","J'y arrive, vite.","Et j'avoue.","Chavirer.","Garde-le.","Merci.","Jean Davis.","Envie.","Larvé.","Par avis.","Janvier.","Dix janvier.","J'ai une vis.","Le parvis.","Charles.","Clovis.","Elvis.","Jadis.","Jarre.","Tournevis.","J'ai envie.","Chaque vis.","J'avance.","Gervais.","Un nerf vif.","Serbie.","La larve.","Je dévisse.","Ça arrive.","Jouer.","Charly.","Iris.","Mavis.","Ça va vite.","J'ai bu.","Chère Alice.","J'ai écrit."]
PK=[os.path.basename(f)[:-12] for f in sorted(glob.glob('m/tts/pk/sv/*.safetensors'))]; PK=[p for p in PK if p!='estelle']
TENUES={'cml9834','cml7601','cml2216','cml4193','cml10087','cml1591','cml577','cml7400'}   # celles-la jugent
C=pickle.load(open('d/cml/toutes.pkl','rb')); NAT=sorted(set(C)-TENUES)
if w%4==3: T=V.Super(5); VO=['M1','M2','M4','M5','F1','F2','F4','F5']
else: T=V.Pocket(); T.v.update(C); VO=NAT[w%4::3]
P=[];N=[];t0=time.time();i=0
def dire(t):
    v=str(rng.choice(VO)); k=dict(speed=float(rng.uniform(.8,1.35))) if w%4==3 else {}
    if w%4!=3: T.temp=float(rng.uniform(.2,.6))
    x,f,_=T.dire(t,v,int(rng.integers(1<<30)),**k); return autre(couper(r16(x,f)))
while time.time()-t0<dur:
    i+=1; r=rng.random()
    if r<.5:
        x=dire(str(rng.choice(POS)))
        if .3<len(x)/16000<1.9: P.append(('fin',x))
    elif r<.62: P.append(('suite',dire('Jarvis, '+str(rng.choice(SUITE)))))
    else: N.append(dire(str(rng.choice(NEG))))
pickle.dump((P,N),open(f'd/syn3_{w}.pkl','wb')); print(w,VO,len(P),len(N),'duree mediane %.2f'%np.median([len(x) for g,x in P if g=='fin'],).__truediv__(16000))
