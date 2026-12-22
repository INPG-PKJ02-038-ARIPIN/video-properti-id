"""Buat VO mentah, satu berkas per baris naskah. Jalankan dari akar repositori."""
import os,sys,json,wave
from pathlib import Path
import numpy as np
from supertonic import TTS

folder=Path('assets/audio/vo')
folder.mkdir(exist_ok=True,parents=True)
model_dir=os.environ.get('SUPERTONIC_DIR') or None
tts=TTS(model='supertonic-3',model_dir=model_dir,auto_download=not bool(model_dir),intra_op_num_threads=3,inter_op_num_threads=1)
spec=json.loads(Path('episode/story.json').read_text(encoding='utf-8'))
actor=tts.get_voice_style(spec['voice'])
for n,row in enumerate(spec['shots'],1):
 target=folder/f'{n:02d}.wav'
 if target.exists() and str(n) not in sys.argv[1:] and '--all' not in sys.argv:continue
 np.random.seed(row['seed'])
 x,_=tts.synthesize(' '.join(row['say']),voice_style=actor,total_steps=9,speed=row['speed'],lang='id')
 with wave.open(str(target),'wb') as f:
  f.setparams((1,2,tts.sample_rate,0,'NONE','NONE'))
  f.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes())
 print(n,row['say'],round(x.size/tts.sample_rate,2),flush=True)
