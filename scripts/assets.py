"""Check retained original sound files and restore missing files on demand."""
import argparse, json, hashlib, sys
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
args=argparse.ArgumentParser()
args.add_argument('--fetch',action='store_true',help='Ambil berkas asli yang belum ada dari commit acuan')
args=args.parse_args()
root=Path(__file__).resolve().parents[1]
ref=json.loads((root/'references/effects.json').read_text(encoding='utf-8'))
folder=root/'assets/efek'
folder.mkdir(exist_ok=True,parents=True)
files=ref['files']
assert len([k for k in files if k.endswith('.mp3')])==40
def sha(data):return hashlib.sha256(data).hexdigest()
errors=[]
for name,val in files.items():
    p=folder/name
    if not p.exists() and args.fetch:
        url='https://raw.githubusercontent.com/INPG-PKJ02-038-ARIPIN/video-properti-id/'+ref['commit']+'/assets/efek/'+quote(name)
        with urlopen(url,timeout=40) as f:
            data=f.read()
        if sha(data)!=val:sys.exit('Unduhan berbeda dari asli '+name)
        with p.open('xb') as f:f.write(data)
    if not p.is_file():errors.append('Belum diunduh '+name)
    elif sha(p.read_bytes())!=val:errors.append('Isi berubah, simpan salinan dan periksa '+name)
for p in folder.glob('*.mp3'):
    if p.name not in files:errors.append('Pindahkan audio tambahan ke folder kerja lain '+p.name)
if errors:sys.exit('\n'.join(errors))
print('Terverifikasi 40 MP3, indeks, pemutar lokal dan README')
