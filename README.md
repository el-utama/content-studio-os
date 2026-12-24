# Content Studio OS

Proyek produksi konten modular untuk Hermes Agent. Video diarahkan ke HyperFrames secara default. Canva hanya digunakan jika diminta secara eksplisit.

## Status

M1, M2, produksi M3 dan audit M4 tersedia. Lihat
[tracker](docs/tracking/tasks.json), [bukti Hermes](docs/evidence/hermes-019.md)
dan [bukti M2](docs/evidence/m2.md). Pengujian model dan riset langsung
memerlukan konfigurasi tool Hermes. Lihat [bukti M3](docs/evidence/m3.md) dan [panduan media](docs/modules/media-production.md).

M5 tersedia sebagai kandidat 1.0.0rc1. Uji Hermes offline dan instalasi bersih
telah dijalankan. Uji percakapan model nyata menunggu autentikasi provider lokal.
Lihat [bukti M5](docs/evidence/m5.md) dan [panduan rilis](docs/release/v1.md).

Hermes 0.19.0 belum mendukung Python 3.14 secara resmi. Proyek tetap
menggunakan 3.14. Pengujian kompatibilitas memakai override eksperimental.
Lihat [batas versi](docs/hermes/setup.md).

Konfigurasi contoh [Nous Luna dan NVIDIA NIM](docs/hermes/providers.md)
tersedia. Autentikasi dan inferensi langsung belum diuji.

## Windows 11

Gunakan paket **Windows desktop package** dari tab Actions. Ekstrak seluruh
paket dan buka **Content Studio.exe**. Panduan langkah demi langkah, prasyarat
dan batas pengujian tersedia di [panduan Windows 11](docs/hermes/windows-11.md) dan
[wizard kesiapan](docs/hermes/windows-readiness.md).

## Buka Studio tanpa mengetik perintah

Untuk paket Windows gunakan peluncur EXE di atas. Dari source repository, buka **Content Studio.pyw** dengan Python 3.14. Panel lokal akan terbuka
di browser. Gunakan tombol untuk menyiapkan Studio, memeriksa perangkat, serta
memulai dan menghentikan gateway. Lihat [panduan panel](docs/hermes/panel.md).

Jika file tidak terbuka dengan klik ganda, gunakan menu Buka dengan untuk
memilih Python Launcher 3.14 jika tersedia. Kamu juga dapat meminta Hermes
membuka panel dari folder proyek.

## Mulai lokal

Gunakan Python 3.14 dari root repository. Versi lain belum didukung.

    python scripts/doctor.py
    python scripts/setup.py
    python scripts/setup.py --create-venv --install

Aktifkan interpreter virtual environment sesuai OS. Untuk menjaga Hermes lama tetap terpisah, ikuti [panduan isolasi](docs/hermes/isolation.md). Launcher mengatur external_dirs pada home khusus.

    python scripts/check_structure.py
    python -m unittest discover -s tests -v
    python scripts/validate.py script tests/fixtures/script.json
    python scripts/hermes_local.py init
    python scripts/hermes_local.py check
    python scripts/hermes_local.py skills list

Setup tidak mengubah konfigurasi Hermes. Dependensi Python dipasang ke .venv jika opsi instalasi dipilih.

## Hermes terpisah

Gunakan [launcher isolasi Hermes](docs/hermes/isolation.md) untuk menjaga
konfigurasi, session dan gateway Content Studio terpisah dari Hermes portable lain.
Lihat [bukti M8](docs/evidence/m8.md) untuk hasil dan batas pengujian.

## Alur dan pengembangan

Lihat [diagram alur](docs/architecture/flows.md), [Git worktree](docs/development/worktrees.md),
[checkpoint](docs/development/checkpoints.md) dan [panduan agen](AGENTS.md).

## Model selain Hermes

Gunakan skill yang sama melalui prompt JSON portabel atau adapter tool lokal.
Lihat [panduan lintas model](docs/architecture/model-interop.md). Dukungan
langsung tetap bergantung pada kemampuan host dan model.

## Audit media

Lihat [panduan audit](docs/modules/render-audit.md) dan [bukti M4](docs/evidence/m4.md).

## Routing

    python scripts/route.py quick --intent hook
    python scripts/route.py radar
    python scripts/route.py full --research --deliverable video

Router menampilkan rencana tahap untuk Hermes. Jalankan skill melalui Hermes
dengan tool dan model yang tersedia. Untuk menghasilkan media, ikuti [panduan produksi](docs/modules/media-production.md).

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

## Paket deploy

M8–M10 menambahkan home Hermes per clone, gerbang bukti per provider dan paket
sumber portabel. Uji gateway terkontrol dan CI lintas OS tersedia. Inferensi
langsung serta bot produksi masih memerlukan konfigurasi dan pengujian sendiri.
Lihat [bukti M10 dan CI](docs/evidence/m10.md).

Ikuti [panduan paket portabel](docs/release/deployment.md) untuk membangun,
memverifikasi dan memasang kandidat di mesin tujuan. Rilis V1 tetap menunggu
bukti live Nous dan NVIDIA.

## CLI terpadu

Gunakan [panduan CLI Studio](docs/hermes/studio-cli.md) untuk setup, check,
start, status dan stop gateway dari terminal mana pun pada clone yang sama.
