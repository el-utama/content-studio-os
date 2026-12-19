# Deploy lokal dengan paket portabel

Paket ini berisi kode sumber, skill, schema, template, dokumentasi dan lockfile.
Paket tidak menyertakan interpreter, Hermes, browser, kredensial atau hasil
proyek. Runtime dipasang pada mesin tujuan. Paket tidak memasang layanan sistem
atau mengubah gateway Hermes yang sudah ada.

## Ambil paket

Di GitHub Actions buka Portable bundle checks untuk commit yang diinginkan.
Unduh artefak content-studio-os dengan SHA commit yang sesuai. Artefak Actions
memerlukan akses repo dan memiliki masa simpan. ZIP unduhan GitHub berisi
content-studio-os.zip dan checksum. Periksa juga status workflow lainnya pada
commit yang sama.

Untuk membangun sendiri dari clone Git yang sudah dikomit

    python scripts/bundle.py build dist/content-studio-os.zip
    python scripts/bundle.py verify dist/content-studio-os.zip

Build membaca HEAD. Perubahan yang belum dikomit tidak masuk paket. File output
yang sudah ada tidak ditimpa. Build membutuhkan Git. Verifikasi dan ekstraksi
membutuhkan Python 3.14 beserta modul standar saja.

## Instalasi bersih

Pasang Python 3.14. Untuk video siapkan Node 24, npm, FFmpeg, ffprobe dan
akses unduhan browser. Hermes perlu tersedia pada mesin tujuan. Baca
[batas kompatibilitas Hermes](../hermes/setup.md).

Dari folder yang berisi skrip proyek untuk ekstraksi, atau dari clone terpercaya

    python scripts/bundle.py verify content-studio-os.zip --sha256 EXPECTED_SHA256
    python scripts/bundle.py unpack content-studio-os.zip studio-install --sha256 EXPECTED_SHA256

Ganti EXPECTED_SHA256 dengan hash dari sumber terpercaya. Jika belum punya
hash, verifikasi internal bisa dijalankan tanpa opsi tersebut. Hash internal dan
checksum dari unduhan yang sama tidak membuktikan identitas penerbit.
Ekstraksi memerlukan direktori tujuan baru. Manifest disimpan di dalam hasil
ekstraksi.

Masuk ke studio-install, lalu jalankan

    python scripts/setup.py --create-venv --install

Gunakan Python dari .venv/bin/python pada Linux dan macOS atau
.venv/Scripts/python.exe pada Windows untuk perintah berikut

    python scripts/check_structure.py
    python -m unittest discover -s tests
    python scripts/setup_renderer.py --browser
    python scripts/hermes_local.py init
    python scripts/hermes_local.py check
    python scripts/hermes_local.py skills list

Ikuti [panduan isolasi](../hermes/isolation.md) untuk memilih executable dan
mengatur gateway khusus. Kredensial provider disimpan lokal pada home khusus.
Lihat [panduan provider](../hermes/providers.md). Jangan menyalin home Hermes
lama ke paket.

## Penerimaan dan pemulihan

Periksa skill content-director, jalankan render smoke bila memakai video, dan
uji sesi model sesuai [panduan validasi](../hermes/live-validation.md).
Gerbang V1 tetap memerlukan bukti model dan review. Paket kandidat dapat
dipasang untuk pengujian lokal selama gerbang tersebut belum lulus.

Untuk kembali ke versi sebelumnya, ekstrak paket sebelumnya ke direktori baru
dan gunakan home khusus untuk instalasi itu. Simpan hasil proyek dan konfigurasi
lokal secara aman sebelum memindahkan data. Hentikan gateway lama sebelum
mengganti token atau listener yang akan dipakai ulang.

Deploy layanan publik, penjadwalan, dan publikasi konten memerlukan target
serta izin tersendiri.
