# ADR 012 — Panel lokal

Status: accepted

Panel memakai server HTTP loopback dan aset HTML, CSS serta JavaScript lokal.
Tidak ada dependensi frontend eksternal. Launcher .pyw membuka browser dengan
Python 3.14 jika asosiasi file tersedia.

Tindakan dibatasi ke daftar operasi Studio. Permintaan API memakai token acak
per sesi, pemeriksaan Host dan Origin untuk tindakan, serta batas ukuran input.
Token provider tidak diminta. Setup dan pemeriksaan berjalan sebagai pekerjaan
lokal dengan log yang diabaikan Git.

Gateway tetap dikelola supervisor per repo. Menutup panel tidak menghentikan
gateway. Model, bot dan autentikasi dikelola melalui home Hermes khusus.
