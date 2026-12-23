"""Bundle authorized audio and transcript without overwriting an existing profile."""
import base64,hashlib,json,sys
from pathlib import Path
if len(sys.argv)!=3:raise SystemExit('python scripts/profile.py rekaman.mp3 transkrip.txt')
audio=Path(sys.argv[1]).read_bytes()
text=Path(sys.argv[2]).read_text(encoding='utf-8-sig').strip()
if not audio or not text:raise SystemExit('Audio dan teks wajib lengkap')
profile=dict(audio=base64.b64encode(audio).decode(),text=text,
             sha256=hashlib.sha256(audio+b'\0'+text.encode()).hexdigest())
dest=Path('assets/audio/voice.json')
dest.parent.mkdir(parents=True,exist_ok=True)
with dest.open('x',encoding='utf-8') as f:json.dump(profile,f,ensure_ascii=False)
dest.chmod(0o600)
