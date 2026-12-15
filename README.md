# Content Studio OS

Proyek produksi konten modular untuk Hermes Agent. Video diarahkan ke HyperFrames secara default. Canva hanya digunakan jika diminta secara eksplisit.

## Status

Fondasi M1 tersedia dalam kode. Pengujian penemuan skill pada Hermes nyata masih terhambat di lingkungan pengembangan ini. Lihat [tracker](docs/tracking/tasks.json) dan [bukti M1](docs/evidence/m1-foundation.md). Riset penuh, produksi video, dan integrasi Canva masih berada di roadmap.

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
