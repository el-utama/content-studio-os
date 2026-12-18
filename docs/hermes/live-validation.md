# Validasi Hermes

## Offline

Hermes Agent 0.19.0 mendeklarasikan Python >=3.11,<3.14. Pengujian
eksperimental proyek pada Python 3.14 memakai environment terpisah dan
`pip install --ignore-requires-python hermes-agent==0.19.0`. Ini mengabaikan
batas dukungan upstream. CI menguji jalur ini untuk mendeteksi regresi.
Jangan menganggapnya sebagai dukungan resmi Hermes.
Siapkan environment proyek dan renderer sesuai panduan media. Jalankan skrip
berikut dengan interpreter environment Hermes dan interpreter proyek.

    python scripts/hermes_offline_smoke.py --project-python PATH_TO_PROJECT_PYTHON

Ganti PATH_TO_PROJECT_PYTHON dengan interpreter .venv proyek. Tambahkan
--keep untuk menyimpan hasil fixture di projects/. Pemeriksaan membaca konteks
dan skill Hermes, mendaftarkan project pada database profil sementara, lalu
menjalankan fixture hook dan video lokal. Pemeriksaan memakai API internal
Hermes dan memblokir koneksi socket pada proses pemeriksaan Hermes.
Tidak ada inferensi model dalam pengujian ini.

## Dengan model nyata

Pengujian ini mengirim prompt ke provider yang dikonfigurasi pada Hermes dan
dapat menimbulkan biaya. Pilih provider dan model yang sudah diizinkan.
Jangan memasukkan rahasia ke prompt atau laporan.

Dari root repo, jalankan launcher terisolasi berikut, lalu gunakan content-director.

    python scripts/hermes_local.py chat

Contoh permintaan uji

- Buat lima hook bahasa Indonesia tentang memeriksa label produk sebelum
  digunakan. Simpan hasil ke projects/live-check/hooks.json.
- Buat skrip video edukasi 72 detik dengan delapan scene tentang memeriksa
  label produk. Gunakan HyperFrames, simpan skrip dan source serta render ke
  projects/live-check/. Jalankan audit dan laporkan pemeriksaan yang pending.

Periksa skill yang benar-benar dimuat, validasi skrip dengan scripts/validate.py,
periksa MP4 dan jalankan scripts/audit_video.py. Tinjau setiap scene dan audio
jika ada. Catat versi Hermes, model, tanggal, path artefak, hasil dan blocker
pada laporan lokal. Hindari menyimpan token atau log percakapan sensitif.

## Bukti gerbang rilis

Setelah uji model disetujui dan diperiksa, simpan ringkasan nonrahasia
docs/evidence/m5-live.json. Field wajib mencakup hermes_version, provider,
model, checked_at berzona waktu, serta hook dan video. Masing-masing hasil
memuat status pass dan artifact_sha256 berupa daftar hash SHA-256 artefak
yang benar-benar diperiksa. Perbarui tracker berdasarkan bukti tersebut.
Jalankan scripts/release_check.py untuk memeriksa gerbang.

Untuk pilihan Nous Portal dan NVIDIA NIM, lihat [panduan provider](providers.md).
