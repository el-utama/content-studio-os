# Bukti fondasi M1

## Lingkungan pengujian

Linux, Python 3.12.16. Node 24.24.0 serta FFmpeg dan ffprobe 7.1.6 tersedia. Hermes dan HyperFrames tidak ditemukan pada PATH.

## Hasil

- check_structure.py lulus pemeriksaan tautan lokal, metadata skill dan graf tugas.
- unittest discover -s tests -v lulus 20 tes, termasuk schema, fixture invalid, timeline, referensi, state, konflik revisi, lock, dan CLI.
- validate.py menerima fixture script yang valid.
- setup.py tanpa opsi menghasilkan contoh konfigurasi tanpa mengubah Hermes.
- setup.py --create-venv berhasil membuat environment lokal. Instalasi dependensi melalui pip belum diuji pada environment baru.
- check_hermes.py mengembalikan blocked karena executable Hermes tidak tersedia.
- Pada saat laporan awal, CI disiapkan untuk Windows, macOS, Linux dan Python 3.11/3.12. Kebijakan berikutnya beralih ke Python 3.14. Lihat python314.md untuk hasil terbaru.

## Tindak lanjut

Pada mesin dengan Hermes, ikuti docs/hermes/setup.md, jalankan check_hermes.py dan buka kedua skill untuk memastikan sumbernya dari clone ini. Catat versi Hermes dan hasilnya sebelum M1-02 ditandai done. Jalankan CI dan perbaiki kegagalan yang ditemukan.

Pengujian ini mencakup fondasi. Render HyperFrames dan desain Canva belum diuji.

## Pembaruan 2026-12-16

Status penemuan skill Hermes telah diverifikasi. Lihat [bukti Hermes](hermes-019.md).
