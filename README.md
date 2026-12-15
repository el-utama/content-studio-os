# Content Studio OS

Proyek produksi konten modular untuk Hermes Agent. Video diarahkan ke HyperFrames secara default. Canva hanya digunakan jika diminta secara eksplisit.

## Status

Enam tugas M1 selesai. Penemuan dan pembacaan skill telah diuji dengan
Hermes Agent 0.19.0 pada Python 3.14. Lihat [tracker](docs/tracking/tasks.json),
[bukti Python](docs/evidence/python314.md) dan [bukti Hermes](docs/evidence/hermes-019.md).
Riset penuh, produksi video dan integrasi Canva masih berada di roadmap.
Hasil CI lintas OS belum terverifikasi.

## Mulai lokal

Gunakan Python 3.14 dari root repository. Versi lain belum didukung.

    python scripts/doctor.py
    python scripts/setup.py
    python scripts/setup.py --create-venv --install

Aktifkan interpreter virtual environment sesuai OS. Gabungkan konfigurasi external_dirs yang dicetak ke konfigurasi Hermes. Lihat [panduan Hermes](docs/hermes/setup.md) untuk detail.

    python scripts/check_structure.py
    python -m unittest discover -s tests -v
    python scripts/validate.py script tests/fixtures/script.json
    python scripts/check_hermes.py

Setup tidak mengubah konfigurasi Hermes. Dependensi Python dipasang ke .venv jika opsi instalasi dipilih.

## Dokumen

- [Rencana induk](docs/plan/overview.md)
- [Arsitektur](docs/architecture/README.md)
- [Fondasi M1](docs/architecture/foundation.md)
- [Kontrak data](docs/architecture/contracts.md)
- [Peta modul](docs/modules/README.md)
- [Peta migrasi](docs/modules/migration-map.md)
- [Roadmap](docs/plan/roadmap.md)
- [Tracker](docs/tracking/README.md)
- [Keputusan arsitektur](docs/decisions/README.md)
- [Kriteria kualitas](docs/quality/acceptance.md)

## Portabilitas

Kode, skill, schema dan fixture berada di repository. Runtime, akses layanan, dan dependensi terpasang tetap diperlukan pada mesin lokal. Data proyek dan hasil render disimpan di projects/ dan diabaikan Git secara default. Jangan menyimpan kredensial dalam Git.
