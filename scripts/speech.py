"""Common signal preparation and pause measurement. Time base is 44100 Hz."""
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import numpy as np, json
S=44100
BUILD=Path('build')
BUILD.mkdir(exist_ok=True)
spec=json.loads(Path('episode/story.json').read_text(encoding='utf-8'))
shots=spec['shots']
def pauses(y, threshold=.01):
    # Half-open intervals, identical threshold to FFmpeg silencedetect at -40 dBFS.
    active=np.flatnonzero(np.abs(y)>=threshold)
    if not len(active): raise ValueError('VO kosong')
    edges=np.flatnonzero(np.diff(active)>S*.13)
    return active[0],active[-1]+1,[(active[k]+1,active[k+1]) for k in edges]
def clip(i):
    rate,y=wavfile.read('assets/audio/vo/%02d.wav'%(i+1))
    assert rate==S and y.ndim==1 and y.dtype==np.int16
    x=y.astype(float)/32768
    x=sosfiltfilt(butter(2,78,'highpass',output='sos',fs=S),x)
    rms=np.sqrt((x[:len(x)//441*441].reshape(-1,441)**2).mean(1))
    keep=rms>np.percentile(rms,92)*.15
    x*=.16/np.sqrt(np.mean(rms[keep]**2))
    lo=sosfiltfilt(butter(3,4600,fs=S,output='sos'),x)
    hi=x-lo
    env=maximum_filter1d(np.maximum(1e-10,uniform_filter1d(hi*hi,441))**.5,441)
    x=np.tanh(lo+hi*uniform_filter1d(np.minimum(1.,(.207/env)**.84),441))*.97
    l,r,gaps=pauses(x)
    for a,b in reversed(gaps):
        if b-a>int(S*.485):
            d=(b-a)-round(S*.46)
            p=a+int(S*.22)
            fade=np.linspace(0,1,440)
            x=np.r_[x[:p],x[p:p+440]*(1-fade)+x[p+d:p+d+440]*fade,x[p+d+440:]]
    l,r,_=pauses(x)
    trimmed=np.pad(x,(4410,4410))[l+4410-2205:r+4410+3528].copy()
    trimmed[:500]*=np.linspace(0,1,500)
    trimmed[-1100:]*=np.linspace(1,0,1100)
    return trimmed
def assemble():
    gaps=[]; segments=[]; pos=0
    for i,row in enumerate(shots):
        x=clip(i)
        d=.19 if not i else float(row.get('pause',.465))
        assert .17<=d<=.49
        z=np.zeros(round(S*(d-(.13 if i else .05))))
        pos+=len(z)
        segments.extend([z,x])
        gaps.append(dict(origin=float(pos/S),start=float(pos/S+.05),last=float((pos+len(x))/S-.08)))
        pos+=len(x)
    frames=int(np.ceil((pos/S+.32)*spec['fps']))
    if frames/spec['fps']-gaps[-1]['last']>.495:frames-=1
    voiced=np.concatenate(segments)
    out=np.pad(voiced,(0,round(frames*S/spec['fps'])-pos))
    return out,gaps,frames
if __name__=='__main__':
    y,c,f=assemble()
    wavfile.write(BUILD/'VO.wav',S,np.rint(y*32767).astype('int16'))
    print('seconds',f/spec['fps'],'max gap',max(b-a for a,b in pauses(y)[2])/S)
    for i,g in enumerate(c):
        print(i+1,'%.3f to %.3f'%(g['start'],g['last']),[(round(a/S,2),round(b/S,2)) for a,b in pauses(clip(i))[2]])
