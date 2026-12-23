"""Generate Indonesian narration using the paired OmniVoice reference."""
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
        if not key:raise SystemExit('Profil terkunci. Ikuti bagian Profil suara di README.md.')
        try:
            profile=json.loads(Fernet(key.encode()).decrypt(Path('assets/voice.enc').read_bytes()))
        except (InvalidToken, ValueError):
            raise SystemExit('Kunci salah atau profil rusak.') from None
    audio=base64.b64decode(profile['audio'],validate=True)
    text=profile['text']
    if not audio or not text.strip() or hashlib.sha256(audio+b'\0'+text.encode()).hexdigest()!=profile['sha256']:
        raise ValueError('Audio dan transkrip referensi tidak cocok.')
    return audio,text

def main():
    from gradio_client import Client,handle_file
    folder=Path('assets/audio/vo')
    folder.mkdir(exist_ok=True,parents=True)
    shots=json.loads(Path('episode/story.json').read_text(encoding='utf-8'))['shots']
    args=sys.argv[1:]
    wanted=set(range(1,len(shots)+1)) if '--all' in args else {int(n) for n in args}
    if not args:wanted={i for i in range(1,len(shots)+1) if not (folder/f'{i:02d}.wav').exists()}
    if not wanted:return
    if min(wanted)<1 or max(wanted)>len(shots):raise ValueError('Nomor adegan di luar rentang')
    audio,text=reference()
    with tempfile.TemporaryDirectory() as tmp:
        ref=Path(tmp)/'reference.mp3'
        ref.write_bytes(audio)
        client=Client('https://k2-fsa-omnivoice.hf.space/',download_files=tmp,verbose=False)
        for i in sorted(wanted):
            row=shots[i-1]
            wav,status=client.predict(text=' '.join(row['say']),lang='Indonesian',
                ref_aud=handle_file(str(ref)),ref_text=text,instruct="",du=None,sp=float(row.get('speed',1)),
                api_name='/_clone_fn')
            if not wav:raise RuntimeError(f'OmniVoice adegan {i}: {status}')
            out=folder/f'{i:02d}.tmp.wav'
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-ac','1','-ar','44100','-c:a','pcm_s16le',str(out)],check=True)
            if out.stat().st_size<8820:raise ValueError('Hasil VO terlalu pendek')
            out.replace(folder/f'{i:02d}.wav')
            print('OmniVoice',i,status,flush=True)
if __name__=='__main__':main()
