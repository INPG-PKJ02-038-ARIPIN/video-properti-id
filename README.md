# Video Properti ID

Skill dan proyek untuk membuat video vertikal edukasi properti Indonesia. Contohnya mengikuti calon pembeli rumah bekas dari tawaran “Transfer DP dulu, ya” sampai kesepakatan tertulis jika KPR ditolak.

**[Baca SKILL.md](SKILL.md)** · [Naskah dan prompt per adegan](episode/prompts.txt) · [Contoh SRT](episode/contoh.srt) · [Pustaka efek](assets/efek/) · [Hasil pengujian](references/hasil-qa.json)

Contoh DP memiliki 16 adegan dengan 15 foto AI realistis dan satu kartu penutup. Durasi 52,625 detik pada 24 fps. Jeda maksimum narasi 0,485 detik pada ambang −40 dBFS. Subtitle disorot per baris. Logo asli hanya muncul di penutup.

## Pakai dengan Claude, Gemini, Codex atau agen lain

Unduh seluruh direktori, termasuk aset, skrip dan referensi. Buka folder sebagai proyek dan minta agen membaca [SKILL.md](SKILL.md). Berkas CLAUDE.md, GEMINI.md dan AGENTS.md mengarah ke panduan yang sama. Untuk alat yang mendukung format Agent Skills, taruh direktori lengkap dengan nama `video-properti-id` di lokasi skill yang digunakan alat tersebut, misalnya `~/.claude/skills/video-properti-id/` untuk Claude Code. Kerjakan episode di salinan terpisah agar contoh tetap utuh. Pengguna aplikasi percakapan dapat memberikan arsip ini kepada agen yang memiliki terminal dan kemampuan mengolah media.

> Baca SKILL.md dan ikuti konsep OmahKu. Buat episode “Biaya apa saja di luar DP rumah?” Periksa sumber resmi yang relevan, buat foto per subtitle, gunakan musik bersih dan logo asli dari paket privat, lalu render dan uji video. Laporkan jeda VO terpanjang.

## Siapkan proyek

Gunakan Bash di Linux, macOS atau WSL, Node.js 22 atau 24, Python 3.11 atau 3.12, npm, FFmpeg beserta ffprobe dan encoder libx264. Sediakan Chromium. Jalankan dari akar proyek. Jika sudah mengekstrak arsip privat, langsung masuk ke foldernya dan lewati langkah clone.

```bash
git clone https://github.com/INPG-PKJ02-038-ARIPIN/video-properti-id.git
cd video-properti-id
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm ci
python -m playwright install chromium
python scripts/assets.py
```

Jika Chromium sudah tersedia di PATH, instalasi browser Playwright bisa dilewati. Untuk memasukkan biner khusus tetapkan `CHROME_PATH` ke lokasinya. Pada Linux minimal, pasang juga pustaka sistem Chromium. Untuk membuat VO baru atau menyelaraskan ulang, jalankan `python -m pip install -r requirements-voice.txt`. Model diunduh saat pertama dipakai.

## Masukan pribadi

GitHub menyimpan kode, skenario, foto contoh, font dan 40 efek asli. Logo dan rekaman milik klien berada di arsip proyek privat. Dari arsip itu, salin folder berikut ke proyek bila diperlukan.

| Jalur relatif | Yang diperlukan |
|---|---|
| `assets/brand/brand.png` | Kartu merek asli dalam PNG, dipasang proporsional |
| `assets/audio/music.wav` | Backsound bersih stereo OmahKu 60 detik |
| `assets/audio/vo/01.wav` sampai `16.wav` | Klip narasi asli untuk mengulang persis waktu contoh, mono PCM 16 bit 44,1 kHz |

Untuk episode baru atau bila WAV narasi belum tersedia, hasilkan lewat Supertonic 3 dan hitung ulang waktu. Pertahankan PNG dan musik asli pada proyek OmahKu. Periksa hak penggunaan setiap aset.

```bash
# Hanya untuk episode baru atau regenerasi penuh
npm run voice -- --all
npm run align
```

## Render ulang dari paket lengkap

```bash
npm run compose
npm run check
# Lihat build/contact.jpg sebelum melanjutkan
npm run render
npm run qa
```

Buka `build/Properti.mp4`, `build/subtitle.srt`, `build/cover.jpg`, `build/qa.jpg` dan `build/qa.json`. Trek VO.wav, Music.wav, FX.wav dan mix.wav ada di folder yang sama. Jalur produksi menggunakan lapisan React di Chromium, animasi Remotion dan Canvas, lalu FFmpeg. Komposisi Remotion alternatif menggunakan fungsi gambar yang sama. Sesudah compose, jalankan `npm run studio` atau `npm run remotion`. Lihat [panduan teknis](references/teknis.md) untuk cara memeriksa jalur alternatif.

## Panduan kerja

- [Resep penyutradaraan, foto, suara dan perubahan episode](references/produksi.md)
- [Struktur data, cara kerja setiap skrip, pengujian dan pemecahan masalah](references/teknis.md)
- [Sumber dan batas klaim episode DP](references/fakta-dp.md)
- [Indeks efek audio](assets/efek/Indeks.csv) dan [catatan penggunaan di episode ini](references/pemakaian-efek.json)

Kode mengikuti [lisensi MIT](LICENSE). Lihat berkas OFL untuk setiap font. Periksa [keterangan hak audio](assets/efek/README.md), ketentuan model suara dan [lisensi Remotion](https://www.remotion.dev/license) untuk jenis produksi Anda. Izin kode tidak mencakup otomatis merek atau rekaman pihak ketiga.
