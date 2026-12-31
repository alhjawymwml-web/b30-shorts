import subprocess,numpy as np
S="/tmp/claude-0/s/934798531249/scratchpad/v16/t.wav"
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",S,"-ac","1","-ar","24000","-f","f32le","-"],capture_output=True).stdout,np.float32)
h=480;e=np.array([20*np.log10(np.sqrt((a[i:i+h]**2).mean())+1e-6) for i in range(0,len(a)-h,h)])
r=[];s=None
for i,x in enumerate(list(e)+[-99]):
    if x>-30 and s is None:s=i
    if x<=-30 and s is not None:
        p=a[s*h:i*h];c=np.correlate(p,p,"full")[len(p)-1:];k=slice(60,min(300,len(c)-1));v=c[k].max()/c[0] if len(c)>80 else 0
        r.append((round(s*.02,2),round((i-s)*.02,2),round(float(e[s:i].max())),round(float(v),2)));s=None
print(r)
