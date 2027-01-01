import io,wave,sys,json,pickle,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from piper_tts import PiperVoice,SynthesisConfig
exec(open('prep.py').read()[open('prep.py').read().index('def r16'):open('prep.py').read().index('lots={}')])
w=int(sys.argv[1]); rng=np.random.default_rng(100+w)
def dire(V,t,sp,ls,ns):
    b=io.BytesIO()
    with wave.open(b,'wb') as f: V.synthesize_wav(t,f,syn_config=SynthesisConfig(speaker_id=sp,length_scale=ls,noise_scale=ns,noise_w_scale=float(rng.uniform(.5,1))))
    b.seek(0); x,sr=sf.read(b); return r16(x,sr)
def voix(x):                                     # une autre personne : hauteur et timbre decales
    r=rng.uniform(.84,1.2); n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x).astype(np.float32)
POS=["Jarvis.","Jarvis !","Jarvis ?","Jarvis…","Hé Jarvis.","Hé, Jarvis !","OK Jarvis.","Dis Jarvis.","Eh Jarvis ?"]
SUITE=["baisse le son.","allume la lumière.","quelle heure est-il ?","mets de la musique.","tu m'entends ?","arrête.","il fait quel temps ?","mets pause."]
NEG=["J'arrive.","Travis.","J'avais dit.","Le jardin.","Service.","Marvel.","J'ai ravi.","Au revoir.","Arrivé.","C'est l'avis de tous.","Je vis ici.","Harvey.","Javel.","Charisme.","Gravis la montagne.","J'arrive vite.","Il a servi.","À vis.","Il ravit tout le monde.","J'avise.","Jarry.","Mars, vis-à-vis.","Ça me ravit.","J'y arrive, vis-le.","Et j'avoue.","Chavirer.","Garde-le.","Merci.","Jean Davis.","Envie.","Larvé.","Par avis."]
P=[];N=[]
FR=[('tom',None),('gilles',None),('mls_ok',None),('upmc',0)]
VV={n:PiperVoice.load(f'm/piper/{n}.onnx') for n in ('tom','gilles','mls','upmc','libri')}; ok=json.load(open('d/mls_ok.json'))
for i in range(220):
    n,sp=FR[rng.integers(4)]
    if n=='mls_ok': n,sp='mls',int(rng.choice(ok))
    t=str(rng.choice(POS)); s=''
    a=voix(dire(VV[n],t,sp,rng.uniform(.8,1.35),rng.uniform(.5,.9)))
    if rng.random()<.35: s=str(rng.choice(SUITE)); full=voix(dire(VV[n],'Jarvis, '+s,sp,rng.uniform(.8,1.2),.7)); P.append(('suite',full))
    P.append(('fin',a))
    N.append(voix(dire(VV[n],str(rng.choice(NEG)),sp,rng.uniform(.8,1.3),.7)))
for i in range(220):
    sp=int(rng.integers(904)); ph=str(rng.choice(["[[ʒaɹvˈiːs]]","[[ʒɑːɹvˈis]]","[[dʒaɹvˈiːs]]","[[ʒaʁvˈis]]","[[ʒˈaɹvis]]","[[e ʒaɹvˈis]]"]))
    P.append(('fin',voix(dire(VV['libri'],ph+str(rng.choice(['.','!','?'])),sp,rng.uniform(.85,1.3),.667))))
    if i%2==0: N.append(voix(dire(VV['libri'],str(rng.choice(["[[ʒaɹˈiːv]]","[[tɹavˈis]]","[[ʒavˈɛ diː]]","[[ʒaɹdˈɛn]]","[[sɛɹvˈis]]","[[maɹvˈɛl]]","[[ʒə vˈi isˈi]]","[[ʃaɹˈism]]","[[ɡɹavˈi]]","[[avˈi]]","[[ʒaɹˈi]]"])),sp,rng.uniform(.85,1.3),.667)))
pickle.dump((P,N),open(f'd/syn_{w}.pkl','wb')); print(w,len(P),len(N))
