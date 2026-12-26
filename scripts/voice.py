"""Generate Indonesian narration with episode-wide fallback."""
import shutil
import base64, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

def reference():
    path=Path(os.getenv('PROPERTI_VOICE','assets/audio/voice.json')).expanduser()
    if path.is_file() or os.getenv('PROPERTI_VOICE'):
        profile=json.loads(path.read_text(encoding='utf-8'))
    else:
        from cryptography.fernet import Fernet, InvalidToken
        key=os.getenv('PROPERTI_VOICE_KEY','').strip()
        config=Path.home()/'.config'/'video-properti-id'/'voice.key'
        if not key and config.is_file():key=config.read_text().strip()
        if not key:raise PermissionError('Profil terkunci. Ikuti bagian Profil suara di README.md.')
        try:
            profile=json.loads(Fernet(key.encode()).decrypt(Path('assets/voice.enc').read_bytes()))
        except (InvalidToken, ValueError):
            raise SystemExit('Kunci salah atau profil rusak.') from None
    audio=base64.b64decode(profile['audio'],validate=True)
    text=profile['text']
    if not audio or not text.strip() or hashlib.sha256(audio+b'\0'+text.encode()).hexdigest()!=profile['sha256']:
        raise ValueError('Audio dan transkrip referensi tidak cocok.')
    return audio,text

ENGINES=('omnivoice','voxcpm','pocket','supertonic')
SPACES={'omnivoice':'https://k2-fsa-omnivoice.hf.space/',
        'voxcpm':'https://openbmb-voxcpm-demo.hf.space/'}

def remote(engine,tmp,pair):
    from gradio_client import Client,handle_file
    audio,text=pair
    ref=tmp/'reference.mp3'
    ref.write_bytes(audio)
    client=Client(SPACES[engine],download_files=str(tmp),verbose=False,
                  httpx_kwargs={'timeout':45})
    def synth(row,i):
        line=' '.join(row['say'])
        file=handle_file(str(ref))
        if engine=='omnivoice':
            job=client.submit(text=line,lang='Indonesian',ref_aud=file,ref_text=text,
                instruct='',du=None,sp=float(row.get('speed',1)),api_name='/_clone_fn')
        else:
            job=client.submit(text_input=line,control_instruction='',
                reference_wav_path_input=file,use_prompt_text=True,prompt_text_input=text,
                cfg_value_input=2.,do_normalize=False,denoise=False,api_name='/generate')
        try:
            result=job.result(timeout=150)
        except TimeoutError:
            job.cancel()
            raise
        wav=result[0] if engine=='omnivoice' else result
        if not wav or not Path(wav).is_file():raise ValueError('Hasil audio kosong')
        return wav
    return synth

def pocket(tmp,pair):
    # Indonesian 6-layer model by anak10thn (CC BY 4.0).
    exe=shutil.which('pocket-tts')
    if not exe:raise FileNotFoundError('pip install pocket-tts')
    config='hf://anak10thn/pocket-tts-indonesian/indonesian_6l.yaml@17257664e384561c957b02ac92edd1a24807f0e5'
    audio,_=pair  # reference() verified the audio and transcript together
    ref=tmp/'voice.wav'
    subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-t','10','-ar','24000','-ac','1',str(ref)],
                   input=audio,check=True)
    def synth(row,i):
        wav=tmp/f'pocket-{i}.wav'
        subprocess.run([exe,'generate','--config',config,'--voice',str(ref),
                        '--text',' '.join(row['say']),'--eos-threshold','-6.0',
                        '--output-path',str(wav)],check=True,timeout=600)
        return wav
    return synth

def local(tmp):
    import numpy as np
    from scipy.io import wavfile
    from supertonic import TTS
    model=os.getenv('SUPERTONIC_DIR') or None
    tts=TTS(model='supertonic-3',model_dir=model,auto_download=not model,
            intra_op_num_threads=3,inter_op_num_threads=1)
    style=tts.get_voice_style('F3')
    def synth(row,i):
        np.random.seed(row.get('seed',i))
        x,_=tts.synthesize(' '.join(row['say']),voice_style=style,total_steps=9,
                           speed=float(row.get('speed',1)),lang='id')
        wav=tmp/'local.wav'
        wavfile.write(wav,tts.sample_rate,(np.clip(x,-1,1).reshape(-1)*32000).astype('<i2'))
        return wav
    return synth

def generate(folder,shots,wanted,engines):
    import wave
    try:
        pair=reference() if any(e!='supertonic' for e in engines) else None
    except PermissionError:
        if 'supertonic' not in engines:raise
        print('Profil terkunci. Beralih ke suara lokal F3.',flush=True)
        engines=('supertonic',)
        pair=None
    for engine in engines:
        print('Narator:',engine,'F3 (tanpa kloning)' if engine=='supertonic' else 'kloning',flush=True)
        with tempfile.TemporaryDirectory(dir=folder) as directory:
            tmp=Path(directory)
            try:
                synth=local(tmp) if engine=='supertonic' else pocket(tmp,pair) if engine=='pocket' else remote(engine,tmp,pair)
                for i in sorted(wanted):
                    wav=synth(shots[i-1],i)
                    out=tmp/f'{i:02d}.wav'
                    subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-ac','1',
                        '-ar','44100','-c:a','pcm_s16le',str(out)],check=True)
                    with wave.open(str(out)) as stream:
                        samples=memoryview(stream.readframes(stream.getnframes())).cast('h')
                        if len(samples)<4410 or max(map(abs,samples))<328:
                            raise ValueError('Hasil VO pendek atau hening')
                    print(engine,i,'OK',flush=True)
            except Exception as exc:
                print(engine,'gagal:',type(exc).__name__,file=sys.stderr,flush=True)
                if engine==engines[-1]:
                    raise SystemExit('VO gagal. WAV sebelumnya tetap disimpan. Coba npm run voice -- --all untuk mengulang episode.') from None
                continue
            for i in sorted(wanted):
                name=f'{i:02d}.wav'
                (tmp/name).replace(folder/name)
            (folder/'engine.txt').write_text(engine+'\n')
            return engine

def main():
    folder=Path('assets/audio/vo')
    folder.mkdir(exist_ok=True,parents=True)
    shots=json.loads(Path('episode/story.json').read_text(encoding='utf-8'))['shots']
    args=sys.argv[1:]
    all_ids=set(range(1,len(shots)+1))
    existing={i for i in all_ids if (folder/f'{i:02d}.wav').exists()}
    wanted=all_ids if '--all' in args else ({int(n) for n in args} if args else all_ids-existing)
    if not wanted:return
    if not wanted<=all_ids:raise ValueError('Nomor adegan di luar rentang')
    mode=os.getenv('PROPERTI_TTS','auto').lower()
    if mode not in ('auto',*ENGINES):raise ValueError('PROPERTI_TTS tidak dikenal')
    engines=ENGINES if mode=='auto' else (mode,)
    if existing-wanted:
        marker=folder/'engine.txt'
        old=marker.read_text().strip() if marker.exists() else 'omnivoice'
        if old not in engines:raise SystemExit('Gunakan --all untuk mengganti narator.')
        engines=(old,)
        print('Revisi sebagian memakai',old,'· gunakan --all untuk mengaktifkan pergantian narator.')
    generate(folder,shots,wanted,engines)

if __name__=='__main__':main()
