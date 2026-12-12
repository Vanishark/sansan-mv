"""Measure attacks from the supplied mix. Run from the project directory."""
import numpy as np, soundfile as sf, json
from scipy.signal import find_peaks
x, sr=sf.read('assets/song.mp3',dtype='float32')
assert sr==48000
x=x.mean(1)
z=np.lib.stride_tricks.sliding_window_view(x,1920)[::240]
w=np.hanning(1920).astype('float32')
a=np.concatenate([np.abs(np.fft.rfft(part*w,axis=1)[:,:400]).astype('f') for part in np.array_split(z,90)])
diff=np.maximum(0,np.diff(np.log1p(2*a),axis=0))
flux=diff.mean(1)
times=np.arange(len(flux))*.005+.025
p=find_peaks(flux,distance=14,prominence=.045)[0]
beats=[]
# Anchor the pulse to the first full chorus attack
for t in np.arange(53.275-172*60/196,192.7,60/196):
    b=p[np.argmin(abs(times[p]-t))]
    beats.append(round(float(times[b] if abs(times[b]-t)<.043 else t),3))
events=[]
for i in p:
    t=times[i]
    if not .53<t<192.7: continue
    band=[diff[i,:6].mean(),diff[i,6:80].mean(),diff[i,80:].mean()]
    events.append([round(float(t),3),round(min(1.,float(flux[i])/.38),3),int(np.argmax(band))])
json.dump(dict(duration=len(x)/sr,bpm=196,beats=beats,attacks=events),open('timeline/beats.json','w'),indent=1)
print(len(beats),len(events),len(x)/sr)
