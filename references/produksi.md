# Dari percakapan ke video

## 1. Temukan satu keputusan yang ingin dibantu

Untuk episode ini keputusan pembeli ialah apakah ia harus langsung mengirim DP. Bentuk pembuka sebagai ucapan penjual. Tunjukkan reaksi pembeli dan biarkan satu pertanyaan singkat memberi ruang untuk penonton berpikir. Sebutkan manfaat yang jelas, yaitu lima pemeriksaan yang bisa dilakukan sebelum transfer.

| Waktu gambar dalam detik | Tujuan | Gerak dan suara |
|---|---|---|
| 0,000–4,667 | “Transfer DP dulu, ya. Suratnya menyusul.” lalu “Kamu berani?” | Dekati wajah penjual, potong ke reaksi pembeli. Ucapkan tawaran dengan santai dan pertanyaan dengan intonasi naik. |
| 4,667–8,458 | Janji lima hal | Potong ke kunci. Beri ruang bernapas pada kalimat pengantar. |
| 8,458–16,250 | Identitas penjual dan kuasa | Dokumen dari atas, lalu kembali ke kedua tokoh. Nyalakan satu ruas indikator. |
| 16,250–22,375 | Letak dan batas | Sudut rendah lalu layar tablet. Pin bereaksi tepat pada area yang disorot. |
| 22,375–32,208 | Pemeriksaan PPAT | Gambar lebar kantor, berkas dan pertanyaan pembeli. Tahan sesaat setelah “hak tanggungan?”. |
| 32,208–41,458 | Izin bangunan dan PBB | Susun gambar rencana di depan rumah. Potong ke map pembayaran saat hitungan kelima. |
| 41,458–49,708 | Risiko penolakan KPR | Sambung pertanyaan di dua gambar dengan jeda 0,25 detik, lalu fokus ke tindakan menulis. |
| 49,708–52,625 | Ajakan berbagi | Gunakan satu kartu dengan logo asli. Masukkan tombol setelah 0,55 detik, tutup dengan akor akhir. |

Untuk video lain, susun alur baru sesuai masalah pembeli. Jangan memaksakan lima poin pada topik yang tidak membutuhkan daftar. Gunakan `step: 0` untuk menonaktifkan indikator pada adegan non-daftar. Jika jumlah butir berubah, ubah jumlah ruas dan titik awal di `scripts/frame.cjs` agar tetap terpusat.

## 2. Dari naskah ke urutan gambar

Tulis satu pertanyaan atau tindakan per kelompok subtitle. Satu kelompok menjadi satu adegan dan satu WAV. Jaga frasa utuh saat membagi dua baris. Bacakan sebelum sintesis. Misalnya “Peta BHUMI bisa bantu” disambung “lihat lokasinya.” Logo tidak dipakai sebagai pembuka atau tanda air.

[Prompt per adegan](../episode/prompts.txt) menyebut tokoh, tempat, arah kamera, aksi, benda utama dan ruang untuk huruf. Gunakan generator gambar AI yang mampu membuat foto realistis. Pertahankan foto acuan pembeli berkemeja sage, penjual batik berkacamata dan petugas berkemeja putih. Lighting pagi dengan pantulan jati, daun hijau serta dinding krem mengikat adegan teras dengan kantor. Hindari kulit plastik, filter berat, kolase di video final, kartun, angka fiktif yang tampak resmi, teks buatan model dan tanda air. Tampilkan ilustrasi lokasi sebagai ilustrasi. Gunakan peta simulasi tanpa alamat asli.

Untuk gambar terpisah, hasilkan satu JPG 9:16 per prompt dan simpan sesuai nama `image`. Jika memakai tiga foto dalam satu lembar seperti produksi ini, tambahkan instruksi berikut pada setiap kelompok.

> Hasilkan satu lembar lanskap 16:9 berisi tepat tiga foto potret berdampingan, masing-masing sepertiga lebar dan setinggi kanvas. Batas vertikal lurus tanpa margin, spasi atau garis. Ketiga foto berdiri sendiri. Tokoh dan pencahayaan tetap konsisten. Sisakan ruang untuk judul di bagian atas dan subtitle di bagian bawah. Urutan kiri, tengah dan kanan mengikuti tiga prompt yang disediakan.

Ambil nama gambar dari kolom di dalam kurung siku pada berkas prompt. Lima lembar episode DP dikelompokkan berdasarkan tokoh dan lokasi, lalu dipotong dengan perintah berikut. Sesuaikan nama berkas sumber. Jangan menjalankan langkah ini bila menggunakan foto contoh yang sudah jadi.

```bash
bash scripts/panels.sh pembuka.png seller buyer keys
bash scripts/panels.sh dokumen.png id plan tax
bash scripts/panels.sh lokasi.png agreement boundary map
bash scripts/panels.sh kantor.png ppat review phone
bash scripts/panels.sh penutup.png sign return ask
```

Periksa ulang foto utuh dan hasil pangkas. Perhatikan tangan, jari, pantulan, rambut, pakaian, batas panel dan posisi objek. Bila ada yang keliru, buat ulang panel itu dengan tokoh acuan yang sama. Pada contoh ini semua tokoh yang tampak adalah pria. Untuk perempuan, ikuti syarat kerudung, busana longgar, manset handsock dan sarung tangan di SKILL.md. Letakkan subjek pada sepertiga tengah. Geser gambar secara vertikal dengan `offset` bila wajah beradu dengan judul. Jangan regangkan logo atau minta model gambar membuat ulang logo.

## 3. Gaya dan gerak

Gunakan kanvas 720 × 1280 satuan, diekspor pada skala 1,5. Susun judul pada bidang gradasi atas, subjek di tengah dan subtitle berkontras tinggi di bawah. Gunakan latar kaya warna di adegan orang dan bidang krem di banyak adegan dokumen agar ritme visual bervariasi.

| Elemen | Pengaturan |
|---|---|
| Warna | Hijau tua #003B33, gading #FFF8E2, kuning #FFD154 dan merah bata #9B3C23 |
| Label kecil | Manrope 800 ukuran 24, jarak huruf 3,2. Gunakan untuk nomor langkah atau konteks |
| Judul | DM Serif Display 65–76, maksimal dua baris. Utamakan frasa yang melengkapi ucapan |
| Catatan | Caveat 700 ukuran 42, miring −3°. Satu baris. Boleh dikosongkan |
| Subtitle | Manrope 800 ukuran 36, jarak baris 47, pusat di y=958. Batasi lebar 613. Baris aktif kuning, baris lain putih |
| Penutup | PNG asli utuh di latar putih, bidang melengkung hijau, subtitle 45 dan tombol kuning bergambar pesawat kertas |

Foto bergerak perlahan dari ukuran awal ke ukuran akhir. Gunakan pembesaran sekitar 6–12% per adegan dan variasikan dengan gerak mundur. Kamera hanya berpindah sebagai satu bidang, tanpa mengubah anatomi. Kepala judul naik selama 0,31 detik, garis digambar mulai 0,24 detik dan catatan menyusul pada 0,68 detik. Aksen kilat hangat hanya di beberapa pergantian. Pin dan tombol memakai pegas Remotion. Lihat hasil dalam ukuran ponsel. Hindari teks terlalu dekat sisi kanan dan bawah tempat kontrol aplikasi sosial muncul.

## 4. Suara Indonesia

Supertonic 3 menggunakan profil F3 dan bahasa id. Pertahankan suara yang sama untuk hook berupa kutipan dan narasi. Gunakan tanda baca untuk membentuk tekanan ucapan. Uji dua atau tiga seed untuk kalimat yang terdengar datar. Di episode ini kecepatan bervariasi dari 0,895 sampai 0,943. Gunakan kata sehari-hari. “Rumah bekas” dipilih setelah pengenalan ucapan berulang kali salah menangkap kata “seken”.

| Layar | Ucapan untuk model |
|---|---|
| DP, DP-nya | de pe, de pe nya |
| KTP | ka te pe |
| BHUMI | Bumi |
| PPAT | pe pe a te |
| PBG dan IMB | pe be ge dan i em be |
| PBB dan KPR | pe be be dan ka pe er |

Simpan ejaan dan kapitalisasi layar di `sub`. Salin cara baca ke `say`. Gunakan Whisper multilingual untuk memeriksa kata dan menemukan awal baris kedua. Mesin pengenal bisa menggabungkan bunyi huruf. Periksa suaranya sebelum mengubah istilah resmi. Jika satu kata tidak jelas, ubah seed atau kecepatan baris tersebut, buat ulang WAV, hitung kembali durasi dan cocokkan penyorotan.

## 5. Musik dan efek

Gunakan salinan persis OmahKu-Musik-Bersih-60s.wav sebagai `assets/audio/music.wav`. Master berasal dari pemisahan instrumental pada video acuan. Pada pengerjaan master sebelumnya, audio stereo dipisahkan dengan model MDX melalui ONNX, sisa vokal ditekan pada pita spektrum yang didominasi ucapan, lalu efek bawaan diganti dengan potongan instrumen pada akor sepadan. Sambungan dihaluskan dengan crossfade. Versi semenit mengulang frasa 13,2 detik dengan silang 105 ms. Gunakan master yang sudah disetujui untuk pekerjaan berikutnya agar tidak menambah artefak pemisahan.

Putar [Dengarkan.html](../assets/efek/Dengarkan.html) secara lokal. Pilih bunyi pendek untuk perpindahan, kertas atau tombol. Pada contoh DP, 40 sumber MP3 mengisi 18 aksen gabungan. [Daftar pemakaian](pemakaian-efek.json) berisi urutan adegan, ID sumber, waktu masuk absolut dan panjang potongan dalam detik. Penyunting bisa mengganti kelompok atau menghapus aksen tertentu di score.json. Volume efek diatur di mix.py dan trek berdiri sendiri tersedia. Untuk episode baru pilih efek yang mendukung isi, pertahankan semua file sumber untuk pemakaian berikutnya.

## 6. Periksa dan kemas

Perhatikan jeda yang terasa lama walau sudah lulus pengukuran. Periksa sambungan ujaran pada nomor langkah, kemunculan baris kuning, akhir konsonan sebelum perpindahan, dan volume efek pada ponsel. Lihat pergantian dari gambar terakhir ke kartu merek. Jika butuh perubahan, perbarui sumber, render ulang dan sertakan hasil pengukuran terbaru. Simpan arsip dengan aset privat di jalur pengiriman kepada pemilik. Saat berpindah episode, perbarui berkas prompt, rujukan dan contoh subtitle agar tidak mengacu pada episode lama.
