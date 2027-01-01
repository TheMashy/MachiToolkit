# les voix francaises candidates, derriere la meme interface : dire(texte, voix) -> (x float32, freq), + premier son
import json,math,time,sys,os,glob,numpy as np,onnxruntime as ort,importlib.util,struct
ICI=os.path.dirname(os.path.abspath(__file__)); FILS=int(os.environ.get('FILS','2'))
def opt():
    o=ort.SessionOptions(); o.intra_op_num_threads=FILS; o.inter_op_num_threads=1; o.add_session_config_entry('session.intra_op.allow_spinning','0'); return o
def st_lire(f):
    b=open(f,'rb').read(); n=struct.unpack('<Q',b[:8])[0]; h=json.loads(b[8:8+n]); D={'F32':np.float32,'F16':np.float16,'I64':np.int64}
    return {k:np.frombuffer(b[8+n+v['data_offsets'][0]:8+n+v['data_offsets'][1]],D[v['dtype']]).reshape(v['shape']) for k,v in h.items() if k!='__metadata__'}
class Pocket:
    freq=24000
    def __init__(s,d=ICI+'/m/tts/pk',temp=.3):
        from tokenizers import Tokenizer
        s.d=d; s.m=json.load(open(d+'/manifest.json')); S=lambda n: ort.InferenceSession(f'{d}/{n}_int8.onnx',opt(),providers=['CPUExecutionProvider'])
        s.main,s.flow,s.dec=S('flow_lm_main'),S('flow_lm_flow'),S('mimi_decoder'); s.t=np.fromfile(d+'/text_embeddings.f16',np.float16).reshape(4001,1024); s.tok=Tokenizer.from_file(d+'/tokenizer.json'); s.v={}; s.temp=temp
        s.mo=[o.name for o in s.main.get_outputs()][2:]; s.do=[o.name for o in s.dec.get_outputs()][1:]
    def voix(s,n):
        if n not in s.v:
            e=st_lire(f'{s.d}/sv/{n}.safetensors'); f={}
            for i,l in enumerate(s.m['flow_layers']):
                o=int(np.asarray(e[l['name']+'/offset']).reshape(-1)[0]); f[f'cache_{i}']=e[l['name']+'/cache'][:,:,:o].astype(np.float32); f[f'offset_{i}']=np.array([o],np.int64)
            s.v[n]=f
        return dict(s.v[n])
    def dire(s,texte,v='estelle',graine=0):
        t0=time.perf_counter(); tx=texte.translate(str.maketrans(s.m['replace_characters'])).replace(';',',').strip(); tx=' '.join(tx.split()); tx=tx[0].upper()+tx[1:]
        if tx[-1] not in '.!?…': tx=tx.rstrip(',;:- ')+'.'
        apres=(3 if len(tx.split())<=4 else 1)+2; ids=s.tok.encode(tx).ids; r=np.random.default_rng(graine); f=s.voix(v)
        def pas(seq,txt):
            o=s.main.run(None,{'sequence':seq,'text_embeddings':txt,**f})
            for n,x in zip(s.mo,o[2:]): f[n[4:]]=x
            return o
        pas(np.zeros((1,0,32),np.float32),s.t[np.array(ids)][None].astype(np.float32)); vide=np.zeros((1,0,1024),np.float32); l=np.full((1,1,32),np.nan,np.float32); D={'float32':np.float32,'int64':np.int64,'bool':np.bool_}
        g={f'mimi_{i}':(np.ones if e['key']=='first' else np.zeros)(e['shape'],D[e['dtype']]) for i,e in enumerate(s.m['mimi_states'])}; A=[];att=[];fin=None;prem=None
        for k in range(math.ceil((len(ids)/3+2)*12.5)):
            o=pas(l,vide)
            if fin is None and k>=6 and o[1].reshape(-1)[0]>-4: fin=k
            if fin is not None and k>=fin+apres: break
            x=r.normal(0,math.sqrt(s.temp),(1,32)).astype(np.float32); x=x+s.flow.run(None,{'c':o[0],'s':np.zeros((1,1),np.float32),'t':np.ones((1,1),np.float32),'x':x})[0]; l=x.reshape(1,1,32); att.append(l)
            if len(att)>=(3 if prem is None else 6): A.append(s._dec(att,g)); att=[]; prem=prem or time.perf_counter()-t0
        if att: A.append(s._dec(att,g))
        return np.concatenate(A).reshape(-1),24000,prem or time.perf_counter()-t0
    def _dec(s,att,g):
        o=s.dec.run(None,{'latent':np.concatenate(att,1),**g})
        for n,x in zip(s.do,o[1:]): g[n[4:]]=x
        return o[0].reshape(-1)
class Super:
    def __init__(s,pas=8):
        from supertonic import TTS
        s.t=TTS(model_dir=ICI+'/m/tts/st3',auto_download=False,intra_op_num_threads=FILS,inter_op_num_threads=1); s.pas=pas; s.v={}
    def dire(s,texte,v='M1',graine=0,speed=1.05):
        t0=time.perf_counter(); np.random.seed(graine)
        if v not in s.v: s.v[v]=s.t.get_voice_style(voice_name=v)
        w,d=s.t.synthesize(texte,voice_style=s.v[v],lang='fr',total_steps=s.pas,speed=speed); return np.asarray(w).reshape(-1),s.t.sample_rate,time.perf_counter()-t0
PHRASES=["Bonsoir monsieur. Il est vingt-trois heures douze, et il fait quatre degrés dehors.","C'est fait.","Je n'ai pas trouvé ce fichier, mais j'en ai trouvé deux qui lui ressemblent. Voulez-vous que je les ouvre ?","Votre réunion de demain matin est à dix heures et quart, au troisième étage.","La musique est en pause, et j'ai baissé la lumière du bureau.","Un instant, je regarde ce qui ralentit votre ordinateur."]
if __name__=='__main__':
    import soundfile as sf
    os.makedirs('d/tts',exist_ok=True); qui=sys.argv[1]; t0=time.perf_counter(); T={'pocket':Pocket,'super':Super,'super5':lambda:Super(5)}[qui](); tc=time.perf_counter()-t0
    for v in sys.argv[2].split(','):
        T.dire("Bonjour.",v); R=[]
        for i,p in enumerate(PHRASES):
            t=time.perf_counter(); x,f,pr=T.dire(p,v); c=time.perf_counter()-t; R.append((c,len(x)/f,pr)); sf.write(f'd/tts/{qui}_{v}_{i}.wav',x,f)
        R=np.array(R); print('%s %-9s charge %.2f s | premier son %.2f s (max %.2f) | %.2f s de calcul par s de parole'%(qui,v,tc,np.median(R[:,2]),R[:,2].max(),R[:,0].sum()/R[:,1].sum()),flush=True)
