"""Compose the edit timeline, SRT and independent sound stems."""
import subprocess
from speech import *
from scipy.signal import resample_poly
from math import gcd
fps=spec['fps']
v,times,frames=assemble()
duration=frames/fps
l,r,g=pauses(np.rint(v*32767)/32768)
if max([l,len(v)-r]+[b-a for a,b in g])>S*.2:raise ValueError('Jeda VO melebihi 200 ms')
words=json.loads(Path('episode/words.json').read_text(encoding='utf-8'))
assert len(words)==len(shots)
def stamp(t):
    ms=round(t*1000)
    return f'00:{ms//60000:02d}:{(ms//1000)%60:02d},{ms%1000:03d}'
cues=[]
srt=[]
cuts=[0]+[round(((times[i-1]['last']+times[i]['start'])/2+.018)*fps) for i in range(1,len(shots))]+[frames]
for i,(row,tm) in enumerate(zip(shots,times)):
    lines=row['sub']
    assert len(lines) in [1,2] and len(lines)==len(row['say'])
    assert [w['word'] for w in words[i]]==' '.join(row['say']).split(),f'Run align.py again, row {i+1}'
    a=cuts[i]/fps; b=cuts[i+1]/fps
    start=round(max(a,tm['start']-.103),3) if i<len(shots)-1 else round(a,3)
    end=round(min(b,tm['last']+.24),3) if i<len(shots)-1 else duration
    rel=next((p['start'] for p in words[i] if p['line']==1),0)
    mid=round(tm['origin']+row.get('switch',rel)-.031,3) if len(lines)>1 else None
    if mid is not None:assert start<mid<end
    cues.append(dict(first=cuts[i],limit=cuts[i+1],start=start,end=end,mid=mid,voice=round(tm['start'],5),last=round(tm['last'],5)))
    srt.append(f'{i+1}\n{stamp(start)} --> {stamp(end)}\n'+'\n'.join(lines)+'\n')
(BUILD/'subtitle.srt').write_text('\n'.join(srt),encoding='utf-8')
(BUILD/'timeline.json').write_text(json.dumps(dict(fps=fps,frames=frames,cues=cues),indent=2),encoding='utf-8')
# Stereo recording, separate from all spot effects. Join into the final chord on the music grid.
music=Path('assets/audio/music.wav')
custom=music.is_file()
if not custom:
    import sys
    subprocess.run([sys.executable,'scripts/music.py',str(duration)],check=True)
    music=BUILD/'instrumental.wav'
rate,m=wavfile.read(music)
m=m.astype(float)/(np.iinfo(m.dtype).max+1.) if m.dtype.kind=='i' else m.astype(float)
if m.ndim==1:m=np.repeat(m[:,None],2,axis=1)
if rate!=S:m=resample_poly(m,S//gcd(S,rate),rate//gcd(S,rate),axis=0)
if len(m)<len(v):raise ValueError('Pilih musik yang cukup panjang atau buat loop seirama dahulu.')
if custom and len(m)>=round(S*60) and spec.get('musicEdit')=='omahku-60' and 51.85<=duration<=54:
    at=round(50.635*S); hop=round(6.6*S); r=round(.05*S)
    w=.5-.5*np.cos(np.linspace(0,np.pi,r)[:,None])
    m=np.concatenate([m[:at],m[at:at+r]*(1-w)+m[at+hop:at+hop+r]*w,m[at+hop+r:]])
m=m[:len(v)]
if np.std(m)<1e-7:raise ValueError('Musik kosong')
m*=.022/(np.std(m)+1e-10)
m*=np.clip((duration-np.arange(len(v))/S)/.9,0,1)[:,None]
m[:1800]*=np.linspace(0,1,1800)[:,None]
# Score entries hold scene index (1-based), position relative to cut, and a set of layered effect IDs.
fx=np.zeros_like(m)
uses=[]
for num,delta,ids in json.loads(Path('episode/score.json').read_text()):
    anchor=cuts[num-1]/fps+delta
    for layer,k in enumerate(ids):
        file,=Path('assets/efek').glob(f'{k:02d}-*.mp3')
        y=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',str(file),'-f','f32le','-ac','2','-ar',str(S),'-']),'<f4').reshape(-1,2).astype(float)
        y=sosfiltfilt(butter(2,[115,10700],fs=S,btype='bandpass',output='sos'),y,axis=0)
        env=uniform_filter1d((y*y).mean(1),int(S*.035))
        peak=np.argmax(env)
        left=max(0,peak-int(.072*S)); right=min(len(y),peak+int([.23,.135,.096][layer]*S))
        x=y[left:right].copy()
        # Keep only the attack. Use a soft envelope so cuts cannot click.
        x*=10**([-31.5,-38,-41][layer]/20)/np.sqrt(max(env.max(),1e-9))
        f=np.arange(len(x))/S
        x*=np.minimum(1,f/.022)[:,None]*np.minimum(1,f[::-1]/.09)[:,None]
        at=round((anchor+.008+layer*.023)*S)-(peak-left)
        if at<0:x=x[-at:];at=0
        n=min(len(fx)-at,len(x));assert n>0 and np.max(abs(x))>.0001
        fx[at:at+n]+=x[:n]
        uses.append([num,k,round(at/S,4),round(n/S,4)])
(BUILD/'used-effects.json').write_text(json.dumps(uses))
def save(name,y):
    assert np.max(abs(y))<1
    wavfile.write(BUILD/(name+'.wav'),S,np.rint(y*32767).astype('int16'))
save('VO',v);save('FX',fx);save('Music',m)
mix=v[:,None]+m+fx
level=maximum_filter1d(np.abs(mix).max(1),900)
mix*=uniform_filter1d(np.minimum(1,.735/np.maximum(level,1e-7)),640)[:,None]
save('mix',mix)
print(f'{frames} frames @ {fps} fps. {duration} seconds. Effects: {len(set(x[1] for x in uses))}')
