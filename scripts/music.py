"""Original instrumental score for the home viewing lesson. Run in the episode."""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt

import sys
rate=44100
seconds=float(sys.argv[1])+4
rng=np.random.default_rng(618)
beat=60/92
bus=np.zeros((int(rate*seconds),2),np.float32)
def play(start,sig,pan=0):
    i=round(rate*beat*start)
    x=bus[i:i+len(sig)]
    x+=sig[:len(x),None]*np.sqrt([1-pan,1+pan])
def note(start,n,dur,gain,pan=0,kind=0):
    t=np.arange(round(dur*beat*rate))/rate
    w=2*np.pi*440*2**((n-69)/12)*t
    if kind==1:
        # round bass
        a=np.sin(w)+.19*np.sin(2*w)
        decay=1.4
    else:
        # damped Rhodes with a second, slightly detuned tine
        a=np.sin(w+.38*np.exp(-7*t)*np.sin(2*w))+.44*np.sin(w*1.0008)+.105*np.sin(3*w)*np.exp(-5*t)
        decay=3.9 if kind==2 else 2.15
    a*=np.minimum(1,t/.009)*np.minimum(1,t[::-1]/.12)*np.exp(-decay*t)
    play(start,a*gain,pan)
    if kind==2:play(start+.74,a*.17*gain,-pan)
def brush(at,cutoff,gain,pan):
    t=np.arange(8300)/rate
    hf=sosfilt(butter(2,cutoff,fs=rate,output='sos',btype='highpass'),rng.standard_normal(len(t)))
    play(at,hf*np.exp(-31*t)*np.minimum(t/.007,1)*gain,pan)
chords=[(38,[57,61,64,66]),(33,[56,59,61,64]),(35,[54,57,61,62]),(31,[54,57,59,62])]
melody=[[69,73,74,76],[73,71,69,64],[66,69,73,71],[69,66,64,62]]
for bar in range(int(seconds/(4*beat))):
    b=4*bar
    root,keys=chords[bar%4]
    note(b,root,2.6,.30,kind=1)
    note(b+2.56,root+7,1.15,.16,kind=1)
    for i,n in enumerate(keys):
        note(b+i*.027,n,3.55,.135,(i-1.5)*.25)
        note(b+2.53+i*.01,n,1.35,.061,(i-1.5)*-.24)
    for i,n in enumerate(melody[bar%4]):
        if (i+bar//4)%4 in (0,2,3):
            note(b+[.52,1.03,1.77,3.06][i],n,1.41,.082,(-.28,.34)[i%2],2)
    for i in range(4):
        brush(b+i+.522,6500,.015,.3)
        if i%2:brush(b+i,1550,.027,-.26)
        else:
            t=np.arange(12400)/rate
            play(b+i,.24*np.sin(2*np.pi*(53*t-2*np.exp(-27*t)))*np.exp(-18*t)*np.minimum(t/.004,1))
dest=Path('build/instrumental.wav')
dest.parent.mkdir(parents=True,exist_ok=True)
write(dest,rate,(bus/np.max(abs(bus))*28500).astype('<i2'))
