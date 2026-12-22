# Panduan teknis

Jalankan perintah dari direktori yang memuat package.json dan SKILL.md. Semua waktu audio dalam detik. Nomor adegan untuk pengguna mulai dari 1. Indeks frame, baris dan array mulai dari 0. Waktu berakhir tidak termasuk frame akhir.

## Data masukan

`episode/story.json` menetapkan judul, profil suara, fps dan urutan shots. Contoh di bawah menggambarkan satu objek dari daftar tersebut.

```json
{
  "sub": ["Peta BHUMI bisa bantu", "lihat lokasinya."],
  "say": ["Peta Bumi bisa bantu", "lihat lokasinya."],
  "seed": 327,
  "speed": 0.928,
  "tag": "CEK AWAL LOKASI",
  "title": ["BHUMI ATR/BPN", ""],
  "note": "Lihat titiknya",
  "image": "map",
  "zoom": [1.08, 1.24],
  "offset": -56,
  "light": false,
  "step": 2,
  "pin": [0.636, 0.57],
  "label": "Ilustrasi peta"
}
```

| Kolom | Aturan |
|---|---|
| sub dan say | Satu atau dua baris teks dengan jumlah yang sama. Pisahkan pada batas frasa. Editor mengendalikan ejaan melalui sub |
| seed dan speed | Bilangan bulat untuk seed NumPy dan faktor kecepatan TTS. Gunakan WAV yang disetujui untuk waktu yang persis sama antarperangkat |
| tag, title, note | Label, array dua judul dan catatan opsional. Isi string kosong jika tidak diperlukan. Hindari pemenggalan nama atau istilah resmi |
| image | Nama JPG tanpa ekstensi. Jangan gunakan nama lapisan head, text, note atau button. Khusus entri terakhir gunakan end. Tidak diperlukan end.jpg |
| zoom dan offset | Pasangan pembesaran awal dan akhir. Angka 1 berarti seluruh bidang. Offset positif menggeser foto ke bawah dalam satuan desain. Tinjau kedua ujung gerak |
| light dan flash | True untuk memakai gradasi atas gading atau aksen kilat masuk. Flash bersifat opsional |
| step | Nilai 1–5 untuk jumlah ruas progres yang menyala. Gunakan 0 untuk menyembunyikannya |
| pin dan label | Koordinat proporsional x dan y pada foto sebelum transformasi, dan teks kecil bila diperlukan |
| pause | Jeda sebelum klip ini, 0,17–0,49 detik. Bawaan 0,465. Suara pertama masuk pada 0,19 |
| switch | Opsional. Detik pergantian baris kedua relatif terhadap awal WAV setelah pemotongan. Geser bila Whisper keliru menempatkan singkatan |

## Narasi dan sinkronisasi

1. `scripts/voice.py` memuat Supertonic 3 melalui ONNX Runtime. Bahasa id, gaya F3, sembilan langkah. Nomor WAV mengikuti urutan. `npm run voice` membuat berkas yang belum ada. `npm run voice -- 3` memaksa rekam ulang nomor tiga. `npm run voice -- --all` mengganti seluruh nomor aktif. Simpan salinan WAV sebelum regenerasi. Jika urutan berubah, buat ulang semua klip yang berpindah.
2. `scripts/speech.py` menyiapkan PCM 16 bit mono 44.100 Hz. Filter lolos tinggi 78 Hz, penyamaan level, pengendali desis di atas 4,6 kHz dan pembatas halus menjaga warna suara. Bagian aktif dideteksi pada amplitudo 0,01. Jeda internal lebih dari 0,485 detik dipendekkan menjadi 0,46 dengan silang sekitar 10 ms di bagian hening. Tepi klip mempertahankan 50 ms awal dan 80 ms akhir. Nilai ini diperhitungkan dalam jeda sehingga tidak terjadi tambahan diam setiap sambungan.
3. `scripts/align.py` membaca hasil pemangkasan yang sama, mengambil sampel ulang pada 16 kHz dan menyelaraskan token menggunakan Whisper base multilingual dengan CTranslate2 CPU int8. Empat klip per kelompok, diselingi 300 ms khusus analisis. Teks pengenal independen dicetak dengan awalan ASR. Waktu kata pada `episode/words.json` relatif ke awal klip terpangkas. Jika satu kelompok mencapai 30 detik, kurangi ukuran kelompok dengan mengganti kedua angka 4 pada perulangan terakhir, misalnya menjadi 2.
4. `scripts/mix.py` membuat trek VO, durasi film, waktu cut dan subtitle. Gambar berganti di tengah jeda ditambah 18 ms lalu dibulatkan ke frame. Subtitle muncul hingga 103 ms lebih awal dan bertahan sampai 240 ms setelah suara, dibatasi durasi gambar. Sorotan berpindah sekitar 31 ms sebelum awal frasa kedua. Kartu akhir mempertahankan teks sampai selesai. Berkas SRT menyimpan teks dan waktu. Warna ditanam melalui lapisan grafis di MP4.
5. Cek `build/timeline.json`. Kolom first dan limit memuat nomor frame, start dan end mengatur subtitle, mid mengatur sorotan, voice dan last membatasi ucapan. Ubah story.json atau VO bila perlu, lalu buat ulang. Hindari mengoreksi hasil build secara manual.

Untuk model lokal, isi `SUPERTONIC_DIR` dengan direktori yang memuat `onnx/` dan `voice_styles/`, serta `WHISPER_DIR` dengan direktori model CTranslate2 yang memuat model.bin, config.json dan tokenizer.json. Jika tidak diisi, pustaka mengunduh model saat dipakai. Paket privat bisa dirender ulang tanpa kedua model selama klip VO dan words.json tetap sesuai. Persiapkan akses jaringan dan ruang penyimpanan untuk pemasangan pertama.

## Musik dan efek

- `musicEdit` bernilai `omahku-60` memakai sambungan khusus versi OmahKu bila durasi 51,85–54 detik. Pada detik 50,635, lewati 6,6 detik menuju akor penutup menggunakan crossfade 50 ms. Untuk sumber lain kosongkan nilai itu. Gunakan master yang cukup panjang. Jika memperpanjang lagu, sambung pada akor dan ketukan yang sesuai dengan peralihan halus lalu periksa lagi ujungnya.
- Trek musik stereo disamakan ke simpangan baku 0,022 dan diturunkan pada 0,9 detik terakhir. Trek efek terpisah dari sumber musik. `[7,0,[25,30,28]]` dalam score.json berarti tiga bunyi di awal adegan ketujuh. Gunakan selisih positif untuk menggeser sesudah cut dan negatif untuk mendahuluinya. Hapus seluruh entri untuk melewatkan sebuah aksen. Untuk uji tanpa efek gunakan array kosong.
- FFmpeg membaca efek stereo, lalu SciPy membatasi frekuensi 115–10.700 Hz. Puncak energi diukur dengan jendela 35 ms. Pilih hingga 72 ms sebelum puncak dan bagian sesudahnya sepanjang 230, 135 atau 96 ms sesuai lapisan. Gain acuan −31,5, −38 dan −41 dB berdasarkan puncak RMS. Geser lapisan 23 ms, haluskan ujung, lalu batasi puncak campuran.
- Simpan VO.wav, Music.wav, FX.wav, mix.wav dan used-effects.json. Ubah nilai gain di mix.py bila aksen menutupi ucapan. Jangan normalisasi tiap efek ke puncak penuh setelah pencampuran.

## Grafis dan render

`npm run compose` menjalankan mix lalu layers. esbuild mengemas `scripts/layers.jsx`. React membuat label, judul, dua keadaan sorotan, tulisan tangan, kartu penutup dan tombol SVG. `scripts/capture.py` memuat fon lokal lewat FontFace dan menunggu decoding PNG serta document.fonts.ready di Chromium. Playwright mengambil lembar transparan skala 1,5 dan menyimpan koordinat di build/layout.json. Skrip menghentikan proses bila huruf harus diperkecil di bawah batas. Ringkas teks dahulu.

`scripts/frame.cjs` menyatukan foto, gradasi, garis animasi, pin, indikator langkah, lapisan dan transisi sesuai frame. Fungsi menggambar ini dipakai dua jalur.

- **MP4 produksi** melalui `npm run check` dan `npm run render`. Node Canvas di render.cjs membuat sampel serta mengalirkan frame RGBA ke render.sh. FFmpeg menyandikan libx264 CRF 17, yuv420p, AAC stereo 192 kbps dan faststart. Sampul diambil sekitar detik 1,1. Gunakan `npm run qa` untuk menguji build/Properti.mp4.
- **Remotion Studio** melalui `npm run studio`. scripts/index.jsx mendaftarkan komposisi Properti, memuat aset melalui staticFile dan menahan render sampai gambar siap. Untuk satu frame gunakan perintah di bawah. Untuk semua frame gunakan `npm run remotion`, lalu `npm run qa -- build/Studio.mp4`. Perbedaan kecil pada rasterisasi dan encoder dapat terjadi. Jika perlu tentukan jalur Chromium lewat opsi CLI `--browser-executable`.

```bash
npx remotion still scripts/index.jsx Properti build/cek.png --public-dir=build/public --frame=481
```

## Pemeriksaan dan pengiriman

`scripts/qa.py` memeriksa encoding, resolusi, fps, jumlah frame dan durasi kedua stream melalui ffprobe. Ia membandingkan isi SRT dengan naskah, posisi subtitle terhadap ucapan, dan ketepatan perubahan baris kuning pada frame sebelum dan sesudah setiap pergantian. Ia memeriksa batas layar penutup, menghitung jeda VO termasuk awal dan akhir, serta membandingkan audio hasil decode dan mix.wav pada interval 10 detik. Pengukuran EBU R128 menerima −18 sampai −13 LUFS dan true peak maksimal −1 dBTP. Uji memakai tata letak dan warna contoh. Sesuaikan area piksel di qa.py jika gaya diganti.

```bash
python scripts/assets.py
npm run compose
npm run check
npm run render
npm run qa
ffmpeg -hide_banner -i build/VO.wav -af silencedetect=n=-40dB:d=0.5 -f null -
```

Perintah terakhir seharusnya tidak menghasilkan entri silence_start. Musik bisa menyamarkan jeda. Karena itu ukuran jeda selalu memakai trek VO sendiri. [Hasil acuan](hasil-qa.json) merekam 1.263 frame, 16 subtitle, 13 pergantian warna dan 40 sumber efek. Gunakan hasil aktual untuk episode baru. Periksa juga kontak gambar hasil decode `build/qa.jpg`, yang memuat satu frame per adegan dan empat titik tambahan di awal, batas merek dan akhir. Pengujian angka tidak bisa menilai kewajaran kalimat, akurasi hukum, pakaian atau posisi jari.

## Urutan pengulangan saat revisi

| Perubahan | Langkah |
|---|---|
| Foto atau layout | Compose, check, render, qa |
| Ejaan layar tanpa mengubah pengucapan atau batas frasa | Perbarui sub, compose, check, render, qa |
| Pengucapan, aktor, speed, seed | Voice untuk nomor yang berubah, align, compose, check, render, qa |
| Pembagian baris pada say | Hitung ulang align. Buat ulang VO bila kata atau tanda baca berubah |
| Jeda, posisi sorotan, skor, musik | Compose, check, render, qa |
| Jumlah atau urutan adegan | Periksa nomor foto, WAV, skor dan posisi end. Bangun ulang suara yang berubah, align, compose, check, render, qa |

Jika `Run align.py again` muncul, bandingkan say dengan words.json. Jika aset hilang, pulihkan dari arsip lengkap atau jalankan pemeriksa efek. Jika komposisi hitam, pastikan build/public, build/layout.json dan timeline.json dihasilkan pada eksekusi compose yang sama. Bila font tidak ditemukan, cek nama berkas dan izin baca TTF. Bila render tersendat, kurangi concurrency pada jalur Studio atau gunakan render produksi. Untuk arsip portabel, sertakan masukan, skrip, paket versi terkunci dan hasil uji. Tinggalkan node_modules, cache dan model di mesin lokal.
