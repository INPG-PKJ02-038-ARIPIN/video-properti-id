# Video Properti ID

Skill dan proyek untuk membuat video vertikal edukasi properti Indonesia. Contohnya mengikuti calon pembeli rumah bekas dari tawaran “Transfer DP dulu, ya” sampai kesepakatan tertulis jika KPR ditolak.

**[Baca SKILL.md](SKILL.md)** · [Naskah dan prompt per adegan](episode/prompts.txt) · [Contoh SRT](episode/contoh.srt) · [Pustaka efek](assets/efek/) · [Hasil pengujian](references/hasil-qa.json)

Video 1080 × 1920 menyisakan bidang polos 288 piksel di atas dan bawah untuk logo. Jeda narasi maksimal 200 ms pada −40 dBFS. SRT dan laporan lama hanya arsip. Gunakan hasil render ulang untuk durasi terbaru.

## Pakai dengan Claude, Gemini, Codex atau agen lain

Unduh seluruh direktori, termasuk aset, skrip dan referensi. Buka folder sebagai proyek dan minta agen membaca [SKILL.md](SKILL.md). Berkas CLAUDE.md, GEMINI.md dan AGENTS.md mengarah ke panduan yang sama. Untuk alat yang mendukung format Agent Skills, taruh direktori lengkap dengan nama `video-properti-id` di lokasi skill yang digunakan alat tersebut, misalnya `~/.claude/skills/video-properti-id/` untuk Claude Code. Kerjakan episode di salinan terpisah agar contoh tetap utuh. Pengguna aplikasi percakapan dapat memberikan arsip ini kepada agen yang memiliki terminal dan kemampuan mengolah media.

> Baca SKILL.md dan ikuti konsep OmahKu. Buat episode “Biaya apa saja di luar DP rumah?” Periksa sumber resmi yang relevan, buat foto per subtitle, buat backsound otomatis dan sisakan ruang logo, lalu render dan uji video. Laporkan jeda VO terpanjang.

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

Jika Chromium sudah tersedia di PATH, instalasi browser Playwright bisa dilewati. Untuk memasukkan biner khusus tetapkan `CHROME_PATH` ke lokasinya. Pada Linux minimal, pasang juga pustaka sistem Chromium. Untuk membuat VO baru atau menyelaraskan ulang, jalankan `python -m pip install -r requirements-voice.txt`. Whisper diunduh saat penyelarasan pertama.

## Masukan pribadi

GitHub menyimpan kode, skenario, foto contoh, font dan 40 efek asli. Logo dan rekaman milik klien berada di arsip proyek privat. Dari arsip itu, salin folder berikut ke proyek bila diperlukan.

| Jalur relatif | Yang diperlukan |
|---|---|
| `assets/brand/brand.png` | Opsional untuk kartu penutup di tengah |
| `assets/audio/music.wav` | Opsional untuk mengganti musik otomatis dengan WAV sepanjang episode |
| `assets/audio/vo/01.wav` sampai `16.wav` | Klip narasi asli untuk mengulang persis waktu contoh, mono PCM 16 bit 44,1 kHz |

## Profil suara

Jalankan `npm run voice -- --all` untuk menghasilkan satu episode dengan narator yang konsisten. Mode otomatis mencoba penyedia berikut secara berurutan.

1. [OmniVoice](https://huggingface.co/spaces/k2-fsa/OmniVoice) memakai kloning bahasa Indonesia.
2. [VoxCPM2](https://huggingface.co/spaces/openbmb/VoxCPM-Demo) memakai rekaman dan transkrip yang sama jika OmniVoice gagal.
3. [Pocket TTS Indonesia 6L](https://huggingface.co/anak10thn/pocket-tts-indonesian) karya anak10thn ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) mendukung kloning lokal di CPU. Instal opsional dengan `pip install pocket-tts` pada lingkungan yang sama. Pilih `PROPERTI_TTS=pocket` agar audio tidak diunggah ke Space. Model diunduh pertama kali. Profil diperiksa sebagai satu pasangan dan mesin memakai sepuluh detik pertama audio. Perintah ini memerlukan FFmpeg dan profil berizin.
4. Supertonic 3 berjalan lokal dengan suara bawaan F3 bahasa Indonesia, tanpa kloning. Model diunduh pada pemakaian pertama. Gunakan `SUPERTONIC_DIR` untuk model lokal yang sudah tersedia.

Kedua Space menerima audio referensi, transkrip dan kalimat yang akan dibaca saat dipanggil. Pastikan izin mencakup kedua layanan. Untuk membatasi ke satu penyedia tanpa fallback, atur `PROPERTI_TTS` ke `omnivoice`, `voxcpm`, `pocket` atau `supertonic`. Contoh tanpa mengirim referensi ke internet adalah `PROPERTI_TTS=supertonic npm run voice -- --all`.

Jika kunci tidak tersedia dan tidak ada profil lokal, mode otomatis langsung memakai F3. Kunci salah atau profil rusak menghentikan proses. Periksa `assets/audio/vo/engine.txt` setelah berhasil. Revisi sebagian mempertahankan penyedia sebelumnya (OmniVoice untuk proyek lama tanpa penanda). Untuk mengizinkan pergantian penyedia, ulangi dengan `--all` lalu jalankan `npm run align`.

Profil bawaan sudah menggabungkan MP3 dan transkrip dalam `assets/voice.enc`. Simpan kunci sekali sebagai rahasia `PROPERTI_VOICE_KEY` di lingkungan agen atau di `~/.config/video-properti-id/voice.key` dengan izin 600. Perintah voice memakainya otomatis jika tidak ada profil lokal. Jangan menaruh kunci dalam repo, log atau instruksi publik.

Untuk profil sendiri, jalankan `python scripts/profile.py rekaman.mp3 transkrip.txt`. MP3 dan transkrip tersimpan dalam satu berkas privat `assets/audio/voice.json`. Variabel `PROPERTI_VOICE` bisa menunjuk satu profil untuk beberapa salinan. Jangan bagikan profil mentah di GitHub publik.

Tanpa musik khusus, compose membuat instrumen stereo 92 BPM dengan piano elektrik, bas dan perkusi sepanjang episode. Periksa `build/Music.wav` dan `build/mix.wav`. Selaraskan ulang WAV lama setelah pemangkasan jeda.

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
