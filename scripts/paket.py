"""Validasi keluaran video dan buat ZIP yang dapat dipindah ke komputer lain."""
from argparse import ArgumentParser
from array import array
import csv
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

VIDEO, IMAGES, VO, MUSIC, SFX, CLIPS, SCRIPT = FOLDERS = (
    "01-Video", "02-Gambar", "03-VO", "04-Backsound",
    "05-Efek-Suara", "06-Klip", "07-Naskah-dan-Caption")
TYPES = {VIDEO: [".mp4"], IMAGES: [".jpg", ".jpeg", ".png", ".webp", ".svg"],
         VO: [".wav"], MUSIC: [".wav"], SFX: [".wav", ".mp3", ".csv", ".html", ".txt"],
         CLIPS: [".mp4"], SCRIPT: [".md", ".txt", ".srt", ".json", ".pdf", ".csv"]}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def probe(file):
    data = json.loads(check_output(["ffprobe", "-v", "error", "-show_streams",
                                   "-show_format", "-of", "json", str(file)]))
    streams = {s["codec_type"]: s for s in data["streams"]}
    return streams, float(data["format"]["duration"])


def gap(vo):
    samples = array('h', check_output(["ffmpeg", "-v", "error", "-xerror", "-i", str(vo),
                                      "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]))
    current = longest = 0
    for i in range(0, len(samples)-159, 160):
        quiet = sum(x*x for x in samples[i:i+160]) < 160*(32768*.014)**2
        current = current+1 if quiet else 0
        longest = max(longest, current)
    return longest/100


def check(root):
    require(root.is_dir() and not root.is_symlink(), "Pilih folder paket hasil produksi.")
    files = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        require(not path.is_symlink() and not path.name.startswith("."), f"Periksa {rel}")
        if path.is_dir():
            continue
        allowed = path.suffix.lower() in TYPES.get(rel.parts[0], [])
        require(allowed or str(rel) in ["BACA-DULU.txt", "README.md"], f"Berkas di luar format paket {rel}")
        require(path.is_file() and path.stat().st_size, f"Berkas kosong {rel}")
        files.append(path)

    def find(folder, pattern):
        paths = sorted((root/folder).rglob(pattern))
        require(paths and all(p.is_file() for p in paths), f"Belum ada {folder}/{pattern}")
        return paths

    movies = find(VIDEO, "*.mp4")
    images = find(IMAGES, "*.*")
    lengths = []
    for file in movies:
        streams, duration = probe(file)
        v = streams.get("video", {})
        require("audio" in streams and v and v["width"]*16 == v["height"]*9, f"Cek audio dan rasio 9:16 di {file}")
        require(abs(float(streams["audio"].get("duration", duration))-duration) < .15, f"Audio terpotong di {file}")
        lengths.append(duration)
    if (root/CLIPS).exists():
        for file in find(CLIPS, "*.mp4"):
            streams, _ = probe(file)
            require("video" in streams and "audio" not in streams, f"Sediakan klip tanpa audio sumber di {file}")
    hashes = set()
    for name in [VO, MUSIC, SFX]:
        stems = find(name, "*.wav")
        require(len(stems) == 1, f"Sediakan satu WAV sepanjang video untuk {name}")
        file = stems[0]
        streams, duration = probe(file)
        require("audio" in streams and all(abs(duration-n) < .15 for n in lengths), f"Durasi tidak cocok {file}")
        pcm = check_output(["ffmpeg","-v","error","-xerror","-i",str(file),"-ar","16000","-ac","1","-f","s16le","-"])
        require(any(pcm), f"Jalur hening {name}")
        hashes.add(sha256(pcm).digest())
        if name == VO:
            quiet = gap(file)
            require(quiet <= .50, f"Jeda narasi {quiet:.2f} detik melewati batas.")
    require(len(hashes) == 3, "Periksa jalur WAV yang identik.")
    counts = []
    for sub in ["Koleksi-MP3", "Urutan-Video-MP3"]:
        parent = root/SFX/sub
        mp3s = find(Path(SFX)/sub, "*.mp3")
        with (parent/"Indeks.csv").open(encoding="utf-8-sig", newline="") as csv_file:
            rows = list(csv.reader(csv_file))[1:]
        require(sorted(r[0] for r in rows) == sorted(p.name for p in mp3s), f"Indeks tidak cocok di {sub}")
        if sub.startswith("Urutan"):
            require(all(0 <= float(r[1]) < min(lengths) for r in rows), "Waktu efek di luar durasi video.")
        counts.append(len(mp3s))
    source = find(SCRIPT, "Naskah-dan-sumber.md")[0].read_text(encoding="utf-8")
    require("https://" in source, "Lengkapi tautan sumber naskah.")
    find(SCRIPT, "Caption-per-kata.srt")
    words = json.loads(find(SCRIPT, "Caption-per-kata.json")[0].read_text(encoding="utf-8"))
    end = 0
    require(words, "Caption kosong.")
    for w in words:
        require(w["text"].strip() and end <= w["startMs"] < w["endMs"] <= min(lengths)*1000+40,
                f"Periksa urutan caption {w}")
        end = w["endMs"]
    print(f"{len(movies)} video, {len(images)} gambar, 3 WAV, {counts[0]} potongan, "
          f"{counts[1]} pemakaian efek, {len(words)} kata. Jeda terpanjang {quiet:.2f} dtk.")
    return files


def pack(root, output):
    root, output = Path(root).absolute(), Path(output).absolute()
    require(output.suffix.lower() == ".zip" and not output.resolve().is_relative_to(root.resolve()),
            "Simpan arsip .zip di luar folder paket.")
    files = check(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        with ZipFile(temp, "w", ZIP_DEFLATED, compresslevel=3) as archive:
            for file in files:
                archive.write(file, (Path(output.stem)/file.relative_to(root)).as_posix())
        with ZipFile(temp) as archive:
            require(archive.testzip() is None and len(archive.namelist()) == len(files), "ZIP rusak.")
        temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)
    print(f"{output} · {len(files)} berkas · {output.stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("zip", type=Path)
    args = parser.parse_args()
    pack(args.folder, args.zip)
