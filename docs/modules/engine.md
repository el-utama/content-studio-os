# Engine dan portabilitas

## Modul
- routing memilih tahap berdasarkan kontrak.
- state menyimpan revision dan dependensi artefak.
- validation memeriksa schema, timeline, accent dan aset.
- adapters/hyperframes membangun dan menjalankan renderer melalui argumen terstruktur.
- adapters/canva mengisolasi koneksi opsional.
- reporting menyusun laporan dan blocker.

## Entry point target
scripts/doctor.py memeriksa runtime. scripts/setup.py menyiapkan dependensi yang disetujui. scripts/validate.py memvalidasi proyek. scripts/render.py memanggil adapter. Nama ini rencana dan belum dapat dijalankan.

## Dependensi
Python dipilih untuk utilitas lintas OS. Node dan HyperFrames dikunci setelah verifikasi versi. FFmpeg dan browser merupakan runtime mesin. Gunakan package lock dan pemeriksaan versi. Cache, virtual environment dan hasil render tidak dikomit. Setup tidak memasang paket global atau mengubah konfigurasi Hermes tanpa persetujuan.

## Pengujian
Unit test per fungsi, integration test dengan adapter palsu, smoke test HyperFrames nyata bila tersedia. Matriks Windows, macOS dan Linux memeriksa path dengan spasi, encoding dan subprocess. Catat OS yang benar-benar diuji.
