# Menggunakan panel Content Studio

Untuk Windows 11, ikuti [panduan peluncur desktop](windows-11.md).

## Buka panel

Pastikan Python 3.14 dan Hermes sudah terpasang. Buka **Content Studio.pyw**
di folder repo. Browser akan menampilkan panel lokal. Jika klik ganda belum
terhubung ke Python, gunakan menu Buka dengan dan pilih Python Launcher 3.14
jika tersedia. Dukungan asosiasi file bergantung pada sistem. Kamu juga dapat
meminta Hermes membuka `scripts/studio_panel.py` dari folder proyek.

Panel hanya mendengarkan alamat loopback komputer ini. Browser memerlukan
akses ke komputer yang menjalankan panel. Menutup tab tidak menghentikan
panel. Gunakan tombol **Tutup panel** ketika selesai.

## Persiapan pertama

1. Pilih **Periksa perangkat** untuk melihat kebutuhan yang belum ditemukan.
2. Pilih **Siapkan Studio**. Biarkan pilihan HyperFrames aktif untuk produksi video. Instalasi memerlukan internet dan dapat mengunduh browser render.
3. Buka **Pengaturan gateway** jika lokasi Hermes perlu diisi. Pilih executable Hermes yang mendukung home terpisah.
4. Pilih **Periksa konfigurasi** dan **Daftarkan proyek Hermes** jika ingin mendaftarkan clone pada Hermes.

Setup membuat home khusus di repo. Login provider dan konfigurasi bot tetap
dilakukan pada Hermes khusus sesuai [panduan provider](providers.md) dan
[isolasi](isolation.md). Jangan masukkan token ke panel. Hermes 0.19 pada
Python 3.14 masih eksperimental. Lihat [batas versi](setup.md).

## Gateway

Di **Pengaturan gateway**, pilih tanpa listener TCP hanya jika memang tidak
ada listener. Jika ada, isi port yang sudah dikonfigurasi. Panel memeriksa
ketersediaan port dan tidak mengubah konfigurasi Hermes.

Pilih **Mulai gateway**. Status **Siap** menunjukkan state Hermes melaporkan
gateway berjalan dengan PID yang sesuai. Pengiriman pesan bot perlu diuji
terpisah. Pilih **Hentikan gateway** kapan pun ingin menghentikannya. Panel
dapat ditutup sementara gateway tetap berjalan. Buka panel kembali untuk
menghentikan gateway.

Jika status tidak pulih, buka **Pemulihan**. Pemulihan hanya membersihkan
reservasi lama jika kedua proses tercatat sudah tidak aktif. Jika gagal,
periksa log dan proses lokal sebelum membersihkan state secara manual.

## Hasil pemeriksaan

Bagian **Aktivitas** menampilkan hasil tindakan. Buka **Lihat rincian lokal**
jika diperlukan. Rincian dapat memuat informasi sensitif, jadi periksa sebelum
membagikannya. Log dan pengaturan panel disimpan di .studio-runtime/ yang
diabaikan Git.

Untuk percakapan dan produksi konten, gunakan Hermes Project yang sudah
terdaftar. Panel mengelola perangkat dan gateway. HyperFrames menjadi default
video. Canva hanya digunakan bila diminta secara eksplisit.
