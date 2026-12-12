import numpy as np, subprocess, sys
def chunks(fn, gap=0.17, thr_db=-38):
    a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",fn,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout, np.int16).astype(np.float32)/32768
    hop=160; n=len(a)//hop; e=np.array([np.sqrt((a[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(n)])
    db=20*np.log10(e); sp=db>thr_db
    # fill short gaps
    out=[]; i=0
    while i<n:
        if sp[i]:
            j=i
            while j<n and sp[j]: j+=1
            out.append([i*0.01,j*0.01]); i=j
        else: i+=1
    merged=[]
    for s,e_ in out:
        if merged and s-merged[-1][1]<gap: merged[-1][1]=e_
        else: merged.append([s,e_])
    merged=[m for m in merged if m[1]-m[0]>0.06]
    return merged, len(a)/16000
if __name__=="__main__":
    for f in sys.argv[1:]:
        m,T=chunks(f); print(f,T,len(m)); print(' '.join(f'{s:.2f}-{e:.2f}' for s,e in m))
