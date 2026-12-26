---
name: video-properti-id
description: Buat atau revisi video edukasi properti Indonesia vertikal bergaya OmahKu. Gunakan untuk naskah, prompt foto realistis per subtitle, VO OmniVoice, VoxCPM2 atau Supertonic 3, sinkronisasi Whisper, backsound bersih, efek, React, Remotion, render FFmpeg dan pemeriksaan MP4.
---

# Produksi video properti Indonesia

Bekerjalah dari akar salinan proyek. Ikuti arahan terbaru pengguna tentang topik, durasi, suara, aset, dan ruang lingkup. Jika hanya diminta naskah, berhenti setelah menyerahkan naskah dan prompt per subtitle. Jika diminta video, buat berkas MP4 yang bisa diputar dan periksa hasilnya.

## Sebelum menyunting

1. Baca [panduan instalasi](README.md), [resep produksi](references/produksi.md) dan [panduan teknis](references/teknis.md). Untuk contoh DP, lihat [catatan fakta](references/fakta-dp.md).
2. Kerjakan satu salinan per episode. Wajib sertakan backsound instrumental. Tanpa musik pilihan pengguna, compose otomatis membuat musik 92 BPM. Jangan menunggu logo atau musik. Baca [Profil suara](README.md#profil-suara). Gunakan profil suara berizin untuk kedua Space. Pilih mode otomatis dengan urutan OmniVoice, VoxCPM2, Pocket TTS Indonesia lokal jika terpasang, lalu Supertonic 3 lokal F3. Tanpa akses profil, gunakan F3. F3 tidak mengkloning suara. Jangan meminta kunci di chat. Hormati pilihan penyedia khusus pengguna. Jika revisi satu baris gagal karena penyedia, jalankan ulang seluruh episode dengan --all agar suara konsisten. Laporkan penyedia dari `assets/audio/vo/engine.txt` dan sebutkan bila suara bawaan digunakan.
3. Jalankan `python scripts/assets.py`. Jika ada berkas efek hilang, jalankan `python scripts/assets.py --fetch`. Jaga 40 MP3, Indeks.csv, Dengarkan.html dan README asli. Dengarkan pilihan lewat pemutar lokal. Pakai pustaka ini untuk episode selanjutnya. Jangan campurkan efek secara permanen ke musik acuan.
4. Catat sumber untuk klaim hukum, pembiayaan dan angka. Bedakan pemeriksaan awal, pemeriksaan resmi dan saran praktis. Periksa lagi keberlakuannya untuk lokasi dan tanggal episode.

## Buat episode

1. Mulai dengan masalah konkret dalam bahasa sehari-hari. Lanjutkan dengan tindakan yang bisa dilakukan pembeli. Akhiri dengan satu ajakan yang relevan. Pecah naskah menurut napas dan makna. Gunakan satu atau dua baris subtitle per adegan. Utamakan ucapan natural. Durasi mengikuti VO, jangan menambahkan keheningan untuk mengejar satu menit.
2. Sunting [episode/story.json](episode/story.json) sebagai sumber utama. Tulis `sub` untuk penonton dan `say` untuk sintesis. Samakan arti dan jumlah baris. Simpan singkatan baku di layar. Eja untuk suara jika perlu. Isi `title`, `tag`, `note`, `image`, `zoom`, `offset`, `step`, `light`, `speed`. Sisakan tepat satu `image: "end"` di urutan paling akhir.
3. Tulis satu prompt untuk tiap subtitle di [episode/prompts.txt](episode/prompts.txt). Hasilkan foto realistis Indonesia. Pertahankan wajah, pakaian, rumah dan waktu pengambilan. Pria berpakaian rapi, berlengan panjang, bercelana panjang. Perempuan wajib berkerudung menutup rambut, leher dan dada, berbaju longgar tertutup, memakai manset handsock serta sarung tangan yang menutup tangan dan jari. Periksa juga orang di latar, kaca dan layar. Hilangkan teks terbaca, identitas pribadi dan merek rekaan. Simpan tiap foto 9:16 di `assets/photos/<image>.jpg`. Sisakan bidang polos 15% atas dan 15% bawah untuk logo di semua adegan termasuk transisi. Gunakan 70% tengah untuk semua konten. Tanpa PNG, penutup menampilkan judul.
4. Untuk episode baru jalankan `npm run voice -- --all`, kemudian `npm run align`. Bandingkan transkripsi otomatis dan ucapan dengan naskah. Periksa kata penting, nominal, intonasi dan singkatan. Ulangi hanya baris bermasalah dengan nomor urut mulai dari 1, misalnya `npm run voice -- 3 11`. Jalankan align lagi sesudah suara berubah. Selaraskan ulang WAV lama karena pemangkasan hening mengubah waktu kata.
5. Atur [episode/score.json](episode/score.json). Setiap entri berisi nomor adegan, selisih detik dari potongan gambar, dan satu sampai tiga ID efek. Pertahankan efek kecil agar suku kata dan tanda baca tetap terdengar. Jaga jeda VO maksimal 0,2 detik termasuk awal, akhir dan dalam kalimat. Bawaan 0,17 detik. Perkecil jeda bila dua adegan menyambung satu pertanyaan.
6. Jalankan `npm run compose`, lalu `npm run check`. Lihat `build/contact.jpg`. Periksa wajah, tangan, dokumen, judul, ejaan, warna subtitle dan tepi foto. Periksa gerak dengan `npm run studio` atau render uji. Jika mengubah foto atau teks, jalankan compose lagi.
7. Jalankan `npm run render` lalu `npm run qa`. Baca `build/qa.json` dan lihat `build/qa.jpg` dari MP4 asli. Jika ada kegagalan, perbaiki sumber, hitung waktu lagi bila perlu, render dan uji ulang. Periksa manual pengucapan, peralihan antarfoto, skor, ujung musik, kontras pada layar ponsel dan kedua bidang kosong serta keberadaan musik di bawah narasi.

## Serahkan

Berikan MP4 H.264/AAC 1080 × 1920, subtitle SRT, sampul dan bila diperlukan arsip sumber dengan trek terpisah. Sebutkan durasi, jeda maksimum terukur dan penyimpangan yang masih ada. Bedakan file yang sudah diperiksa dari contoh. Simpan logo, VO, musik dan hasil klien di paket lokal. Terbitkan hanya materi yang diminta dan diizinkan. Jaga riwayat Git dan aset asli jika pengguna meminta pembaruan repo.
