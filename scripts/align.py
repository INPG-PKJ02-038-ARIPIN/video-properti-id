"""Align the script to actual speech with multilingual Whisper. Run from repository root."""
import os
from speech import *
import ctranslate2 as ct, tokenizers
from scipy import signal
try:
    from faster_whisper.feature_extractor import FeatureExtractor
except ImportError:
    from feature_extractor import FeatureExtractor
folder=os.getenv('WHISPER_DIR')
if not folder:
    from faster_whisper.utils import download_model
    folder=download_model('base')
model=ct.models.Whisper(folder,device='cpu',compute_type='int8',intra_threads=3)
tok=tokenizers.Tokenizer.from_file(str(Path(folder)/'tokenizer.json'))
fe=FeatureExtractor()
sot=[tok.token_to_id('<|'+k+'|>') for k in ('startoftranscript','id','transcribe')]
data=[[] for _ in shots]
def run(ids):
    w=[]; tokens=[]; words=[]
    for i in ids:
        x=signal.resample_poly(clip(i),160,441)
        base=sum(map(len,w))/16000
        w.extend([x,np.zeros(4800)])
        for j,line in enumerate(shots[i]['say']):
            for word in line.split():
                words.append((word,len(tokens),i,base,j))
                tokens.extend(tok.encode(' '+word,add_special_tokens=False).ids)
    wave=np.concatenate(w)
    assert len(wave)<480000, 'Perkecil jumlah kalimat per batch'
    mel=fe(wave,padding=480000-len(wave))
    enc=model.encode(ct.StorageView.from_array(np.ascontiguousarray(mel[None,:,:])))
    aln=model.align(enc,sot,[tokens],len(wave)//160)[0]
    ix=np.asarray(aln.alignments)
    times=ix[np.r_[True,np.diff(ix[:,0])!=0],1]*.02
    for word,k,i,t,j in words:
        data[i].append(dict(word=word,start=round(max(0,times[k]-t),3),line=j))
    decoded=model.generate(enc,[sot+[tok.token_to_id('<|notimestamps|>')]],beam_size=2,max_length=210)[0]
    print('ASR',tok.decode(decoded.sequences_ids[0]),flush=True)
for i in range(0,len(shots),4):
    run(range(i,min(i+4,len(shots))))
for i,r in enumerate(data):
    print(i+1,' '.join(str(k['start'])+' '+k['word'] for k in r))
Path('episode/words.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
