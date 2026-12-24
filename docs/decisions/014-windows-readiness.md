# 014 Kesiapan Hermes Windows

Status: accepted

Panel membuka pemilih model Hermes dalam konsol interaktif dengan home khusus
setelah memverifikasi lokasi konfigurasi. Kredensial dikelola oleh Hermes.
Pengaturan Nous dan fallback NVIDIA menggunakan konfigurasi yang sudah memilih
Nous. Perubahan menyimpan cadangan, memeriksa revisi file, dan menghapus
fallback lama yang akan ikut digabung Hermes.

Di Windows, supervisor menempatkan proses pembantu ke Job Object sebelum
mengizinkannya memulai Hermes. PID gateway diterima setelah keanggotaan job
diperiksa. Ini mencakup executable yang menjalankan proses Python anak.
Pemulihan hanya menghentikan proses milik job tersebut.

Hermes 0.19 dan pywinpty 3 untuk Python 3.14 diuji sebagai kombinasi
eksperimental dalam CI terpisah. Override ini tidak dipasang ke Hermes pengguna.
Validasi akun dan failover langsung tetap memerlukan pemilik akun.
