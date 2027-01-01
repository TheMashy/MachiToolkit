# une voix de lecteur francais (CML-TTS, CC-BY) -> l'etat de voix de Pocket TTS
import numpy as np,soundfile as sf,onnxruntime as ort,voix as V,glob,sys,pickle,os
from math import gcd; from scipy.signal import resample_poly
def encoder(P,enc,bos,x,f,sec=10):
    g=gcd(f,24000); x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,24000//g,f//g).astype(np.float32)[:24000*sec]; x=x[:len(x)//1920*1920]
    i=enc.get_inputs()[0].name; c=enc.run(None,{i:x[None,None]})[0]; c=np.concatenate([bos.reshape(1,1,1024),c.reshape(1,-1,1024)],1).astype(np.float32)
    f={}
    for k in range(6): f[f'cache_{k}']=np.zeros((2,1,0,16,64),np.float32); f[f'offset_{k}']=np.array([0],np.int64)
    o=P.main.run(None,{'sequence':np.zeros((1,0,32),np.float32),'text_embeddings':c,**f})
    return {n[4:]:v for n,v in zip(P.mo,o[2:])}
if __name__=='__main__':
    from juge_f0 import f0
    P=V.Pocket(); enc=ort.InferenceSession('m/tts/pk/enc/mimi_encoder.onnx',V.opt()); print([(i.name,i.shape) for i in enc.get_inputs()],[(i.name,i.shape) for i in enc.get_outputs()]); bos=np.load('m/tts/pk/enc/bos_before_voice.npy'); H={}
    for w in sorted(glob.glob('d/cml/*.wav')):
        x,f=sf.read(w,dtype='float32'); H[os.path.basename(w).split('_')[0]]=(round(float(f0(x,f))),round(len(x)/f,1),w)
    print({k:v[:2] for k,v in H.items()}); E={}
    for k,(h,d,w) in H.items():
        if 75<h<150: x,f=sf.read(w,dtype='float32'); E['cml'+k]=encoder(P,enc,bos,x,f)
    pickle.dump(E,open('d/cml/voix.pkl','wb')); print(len(E),{k:v['cache_0'].shape for k,v in list(E.items())[:2]})
    for k,v in E.items():
        P.v[k]=v
        for i in (0,1,2): x,f,_=P.dire(V.PHRASES[i],k); sf.write(f'd/tts2/{k}_{i}.wav',x,f)
