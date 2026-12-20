# Setup Hermes lokal

Untuk Hermes portable yang sudah digunakan, mulai dari
[panduan isolasi](isolation.md). Launcher memilih home khusus tanpa mengubah
profil Hermes lama.

## Prasyarat

Python 3.14, Hermes Agent yang sudah dikonfigurasi, dan akses untuk memasang dependensi Python. Node, FFmpeg dan browser render diperlukan pada tahap produksi video. Lokasi dan versi tool perlu diperiksa di mesin masing-masing.

## Langkah

Jalankan dari root repository.

    python scripts/doctor.py
    python scripts/setup.py

Setup tanpa opsi menampilkan langkah launcher Hermes dan tidak mengubah konfigurasi. Untuk membuat virtual environment lokal dan memasang dependensi terkunci melalui pip:

    python scripts/setup.py --create-venv --install

Gunakan interpreter di .venv untuk perintah validasi dan tes. Lokasinya .venv/bin/python di macOS dan Linux, serta .venv/Scripts/python.exe di Windows.

Untuk instalasi portable terpisah, gunakan launcher berikut. Init menyiapkan external_dirs dalam home khusus. Setup tidak mengubah konfigurasi Hermes.

    python scripts/hermes_local.py init
    python scripts/hermes_local.py check
    python scripts/hermes_local.py skills list

Periksa konflik nama skill dengan skill lokal yang memiliki prioritas lebih tinggi. Pemeriksaan otomatis hanya mencari nama pada daftar. Buka content-director dan hook-lab di Hermes untuk memastikan sumbernya berasal dari clone ini.

## Tes fondasi

    python scripts/check_structure.py
    python -m unittest discover -s tests -v
    python scripts/validate.py script tests/fixtures/script.json

Di Windows, ganti python dengan interpreter virtual environment jika diperlukan. Lihat panduan media untuk setup renderer dan koneksi Canva opsional.

Gunakan interpreter Python 3.14 yang sama untuk environment engine dan setup
Hermes jika versi Hermes yang dipasang mendukungnya. Ikuti prosedur instalasi
Hermes untuk environment-nya sendiri. Jangan mengubah environment Hermes yang
sudah berjalan tanpa memeriksa persyaratan versinya.

Pemeriksaan isi skill melalui scripts/verify_hermes_source.py memakai API internal Hermes dan memerlukan environment Python Hermes dengan HERMES_HOME yang tepat. Untuk penggunaan harian, periksa daftar melalui launcher di atas. Lihat [hasil verifikasi](../evidence/hermes-019.md).

## Hermes Project

Hermes 0.19 menyediakan registrasi project per profil. Dari root clone,
jalankan jika ingin menghubungkan folder dengan project Hermes.

    python scripts/hermes_local.py init
    python scripts/hermes_local.py project create
    python scripts/hermes_local.py project show

Registrasi tersimpan di profil Hermes. Setelah clone di mesin lain, daftarkan
folder pada profil mesin tersebut. Skill dan kode tetap berasal dari repo.
Lihat [validasi Hermes](live-validation.md) untuk pemeriksaan offline dan model.

## Batas versi Hermes

Proyek menggunakan Python 3.14. Metadata Hermes Agent 0.19.0 membatasi Python
ke >=3.11,<3.14. Uji 3.14 di CI memakai override eksperimental dalam environment
terpisah. Instalasi standar Hermes pada 3.14 ditolak pip. Lihat
[validasi Hermes](live-validation.md) sebelum memilih runtime.

## Provider utama dan fallback

Lihat [konfigurasi Nous dan NVIDIA NIM](providers.md) untuk contoh yang dapat
digabung ke profil Hermes. Repo tidak mengubah autentikasi atau provider aktif.
