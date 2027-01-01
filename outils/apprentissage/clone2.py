import numpy as np,soundfile as sf,onnxruntime as ort,voix as V,glob,pickle,os; from clone import encoder
P=V.Pocket(); enc=ort.InferenceSession('m/tts/pk/enc/mimi_encoder.onnx',V.opt()); bos=np.load('m/tts/pk/enc/bos_before_voice.npy'); E={}
for w in sorted(glob.glob('d/cml/*.wav')): x,f=sf.read(w,dtype='float32'); E['cml'+os.path.basename(w).split('_')[0]]=encoder(P,enc,bos,x,f)
pickle.dump(E,open('d/cml/toutes.pkl','wb')); print(len(E))
