"""Verify the delivered MP4 against the narration and timeline. Run without -O."""
import math,sys,subprocess,re
from fractions import Fraction
from PIL import Image
from scipy.signal import correlate
from speech import *
if not __debug__:raise SystemExit('Run python without -O')
file=sys.argv[1] if len(sys.argv)>1 else 'build/Properti.mp4'
def read(cmd):
    return subprocess.check_output(cmd)
def ff(args):
    return read(['ffmpeg','-v','error','-xerror','-threads','3','-i',file]+args+['-'])
probe=json.loads(read(['ffprobe','-v','error','-show_streams','-of','json',file]))
v,=[s for s in probe['streams'] if s['codec_type']=='video']
a,=[s for s in probe['streams'] if s['codec_type']=='audio']
tl=json.loads((BUILD/'timeline.json').read_text())
fps,n,c=tl['fps'],tl['frames'],tl['cues']
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(1080,1920,'h264','yuv420p')
assert Fraction(v['avg_frame_rate'])==fps and int(v['nb_frames'])==n
assert a['codec_name']=='aac' and a['channels']==2
assert all(abs(float(k['duration'])-n/fps)<.03 for k in [a,v])
assert len(c)==len(shots) and [i for i,s in enumerate(shots) if s['image']=='end']==[len(c)-1]
rate,y=wavfile.read(BUILD/'VO.wav')
assert rate==S and y.ndim==1 and abs(len(y)-round(n*S/fps))<2
l,r,g=pauses(y.astype(float)/32768)
longest=max([l,len(y)-r]+[b-a for a,b in g])/S
assert longest<=.2, longest
sr,music=wavfile.read(BUILD/'Music.wav')
assert sr==S and len(music)==len(y) and np.std(music)>10, 'Musik hilang atau senyap'
def sec(s):
    h,m,t,ms=map(int,re.split('[:,]',s))
    return h*3600+m*60+t+ms/1000
srt=(BUILD/'subtitle.srt').read_text(encoding='utf-8').strip().split('\n\n')
assert len(c)==len(srt)
last=0;shifts=[];samples=[]
for i,(row,lines,t) in enumerate(zip(shots,srt,c)):
    idx,span,*lines=lines.splitlines()
    start,end=map(sec,span.split(' --> '))
    assert str(i+1)==idx and lines==row['sub']
    assert last<=start<=t['voice']<t['last']<=end<=n/fps+.001
    assert abs(start-t['start'])<=.001 and abs(end-t['end'])<=.001
    assert t['first']==(c[i-1]['limit'] if i else 0)
    last=end
    samples.append((t['first']+t['limit'])//2)
    if len(lines)==2:
        assert start<t['mid']<end
        shifts.append((i,math.ceil(t['mid']*fps)))
cut=c[-1]['first']
pick=sorted(set(samples+[0,cut-1,cut,n-1]+[k for _,u in shifts for k in [u-1,u]]))
sel="select='"+"+".join(f"eq(n,{x})" for x in pick)+"',scale=360:640:flags=area"
raw=ff(['-an','-vf',sel,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo'])
frames=dict(zip(pick,np.frombuffer(raw,np.uint8).reshape(len(pick),640,360,3)))
for img in frames.values():
    for band in (img[:94],img[-94:]):
        assert np.std(band.astype(float),axis=(0,1)).max()<3, 'Area logo terisi'
grid=Image.new('RGB',(4*216,math.ceil((len(samples)+4)/4)*384))
for j,k in enumerate(samples+[0,cut-1,cut,n-1]):
    grid.paste(Image.fromarray(frames[k]).resize((216,384),Image.Resampling.LANCZOS),(j%4*216,j//4*384))
grid.save(BUILD/'qa.jpg',quality=94)
for i,u in shifts:
    centers=[]
    for img in [frames[u-1],frames[u]]:
        R,G,B=(img[385:455] if i==len(c)-1 else img[414:469]).transpose(2,0,1)
        ix=np.where((R>185)&(G>145)&(B<146))[0]
        assert len(ix)>4, ('missing highlight',i+1,u)
        centers.append(np.median(ix))
    assert centers[1]-centers[0]>11, ('line switch',i+1,centers)
assert np.mean(frames[cut][:320].astype(float))>np.mean(frames[cut-1][:320].astype(float))+10
sig=np.frombuffer(ff(['-vn','-ac','1','-ar',str(S),'-f','f32le']),np.float32)
rate,mix=wavfile.read(BUILD/'mix.wav')
src=mix.mean(1)/32768
offsets=[]
for ii in range(0,len(src)-S,10*S):
    jj=min(ii+S*2,len(src),len(sig))
    aa=sig[ii:jj].astype(float);bb=src[ii:jj]
    corr=correlate(aa,bb,method='fft')
    lag=int(corr.argmax()-len(bb)+1)
    assert abs(lag)<=round(S*.01) and corr.max()/np.sqrt((aa@aa)*(bb@bb))>.95
    offsets.append(lag)
stat=subprocess.run(['ffmpeg','-nostdin','-i',file,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,check=True,text=True).stderr
lufs=float(re.findall(r'I:\s+([-\d.]+) LUFS',stat)[-1])
peak=float(re.findall(r'Peak:\s+([-\d.]+) dBFS',stat)[-1])
assert -18<=lufs<=-13 and peak<=-1, (lufs,peak)
uses=json.loads((BUILD/'used-effects.json').read_text())
report=dict(frames=n,fps=fps,duration=n/fps,captions=len(c),highlights=len(shifts),last_card_s=cut/fps,
     max_gap_s=round(float(longest),6),threshold_dbfs=-40,audio_lag_samples=offsets,lufs=lufs,true_peak_dbtp=peak,
     effects=len(set(x[1] for x in uses)))
(BUILD/'qa.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
