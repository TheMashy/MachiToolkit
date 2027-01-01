import numpy as np
from scipy.signal import resample_poly
def f0(x,f):
    x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,1,f//8000) if f%8000==0 else resample_poly(x,80,441); R=[]
    for i in range(0,len(x)-400,160):
        y=x[i:i+400]-x[i:i+400].mean(); 
        if np.sqrt((y**2).mean())<.02: continue
        a=np.correlate(y,y,'full')[399:]; a/=a[0]+1e-9; k=25+np.argmax(a[25:120]); 
        if a[k]>.5: R.append(8000/k)
    return np.median(R) if R else 0
