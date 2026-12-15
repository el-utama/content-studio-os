# Content Studio OS

Sistem produksi konten modular untuk Hermes Agent. Repository ini saat ini berisi rencana dan spesifikasi. Implementasi engine, skill, dan renderer masih direncanakan.

## Mulai membaca

- [Rencana induk](docs/plan/overview.md) menjelaskan tujuan dan batasan.
- [Arsitektur](docs/architecture/README.md) menjelaskan batas modul dan kontrak.
- [Peta modul](docs/modules/README.md) merinci tanggung jawab dan asal kemampuan.
- [Roadmap](docs/plan/roadmap.md) menjelaskan urutan pengerjaan.
- [Tracker](docs/tracking/README.md) dan [tasks.json](docs/tracking/tasks.json) menjadi sumber status pekerjaan.
- [Keputusan desain](docs/decisions/README.md) mencatat alasan pilihan utama.
- [Kriteria kualitas](docs/quality/acceptance.md) menentukan bukti penyelesaian.

## Arah proyek

Hermes menjadi agen utama. Video menggunakan HyperFrames secara default. Canva hanya digunakan atas permintaan eksplisit. Semua aset dan kode milik proyek disimpan relatif terhadap root repository. Runtime dan akses layanan tetap perlu disediakan di mesin pengguna.

## Status

Tahap perencanaan sudah didokumentasikan. Belum ada skill atau engine yang dapat dijalankan dari repo ini. Lihat tracker untuk status setiap pekerjaan.
