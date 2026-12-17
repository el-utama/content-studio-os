# Verifikasi Hermes Agent

## Lingkungan

Linux, CPython 3.14.11, Hermes Agent 0.19.0 dari paket PyPI
hermes-agent dalam virtual environment terisolasi. HERMES_HOME diarahkan
ke direktori pengujian terpisah. external_dirs menunjuk ke skills repo.

## Hasil

- hermes --version menampilkan Hermes Agent 0.19.0 dan Python 3.14.11.
- hermes skills list menampilkan content-director dan hook-lab sebagai enabled.
- scripts/check_hermes.py lulus.
- scripts/verify_hermes_source.py dijalankan dengan interpreter environment
  Hermes dan mengembalikan content_matches true untuk kedua skill.
- Isi dari skill_view dicocokkan dengan SKILL.md pada repo.

## Reproduksi

Konfigurasikan external_dirs mengikuti docs/hermes/setup.md. Jalankan
check_hermes.py dengan hermes pada PATH. Untuk pemeriksaan isi, jalankan
verify_hermes_source.py dengan interpreter Python milik environment Hermes
3.14. Skrip ini memakai API internal Hermes skill_view dan dapat memerlukan
penyesuaian bila API berubah.

## Batas

Pengujian memverifikasi penemuan dan pembacaan skill. Respons model, akses
layanan eksternal, dan produksi video belum diuji. Tidak diperlukan API key
untuk pemeriksaan ini. Hasil CI lintas OS tetap perlu diperiksa.

## Catatan kompatibilitas

Metadata Hermes Agent 0.19.0 menetapkan Python >=3.11,<3.14. Pengujian 3.14
menggunakan override Requires-Python dalam environment terisolasi.
Lihat [bukti M5](m5.md) untuk batas pengujian.
