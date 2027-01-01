# where does a sound begin? loudness and formants of a stretch of a wav: python3 senses/formant.py FILE T0 T1 STEP. Used on 1-1 to cut the voice of f17 behind «لل» and before «ع» (ع = first formant jumps to 800 and more after a dip)
import wave,sys,numpy as np
w=wave.open(sys.argv[1]); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,w.getnchannels()).mean(1)/32768; x0,x1,st=map(float,sys.argv[2:5])
def f(fr):
    fr=fr*np.hamming(len(fr)); fr=np.append(fr[0],fr[1:]-0.97*fr[:-1]); k=26 if sr<30000 else 46; r=np.correlate(fr,fr,"full")[len(fr)-1:][:k+1]
    R=np.array([[r[abs(i-j)] for j in range(k)] for i in range(k)])+np.eye(k)*r[0]*1e-6; c=np.linalg.solve(R,r[1:k+1]); z=np.roots(np.r_[1,-c]); z=z[z.imag>0]; q=np.sort(np.angle(z)*sr/2/np.pi); return [int(v) for v in q if 200<v<3500][:3]
for t in np.arange(x0,x1,st):
    fr=a[int(t*sr):int((t+st)*sr)]
    if len(fr)<100: break
    print(f"{t-x0:.2f} {20*np.log10(np.sqrt((fr**2).mean())+1e-9):.0f}dB {f(fr)}",end=" | ")
