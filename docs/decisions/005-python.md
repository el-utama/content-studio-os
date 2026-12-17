# ADR 005 — Python 3.14

Status: accepted

Content Studio OS mendukung Python 3.14 saja. Versi patch mengikuti pembaruan
keamanan dan perbaikan dalam seri 3.14. pyproject.toml, .python-version, setup,
validator CLI dan matriks CI mengikuti keputusan ini.

Hermes dan tool eksternal tetap memerlukan pemeriksaan persyaratan versi masing-masing.
Environment terpisah dapat menggunakan interpreter 3.14 yang sama. Pengujian pada
versi lain tidak menjadi bagian matriks dukungan proyek.

## Kompatibilitas Hermes

Hermes Agent 0.19.0 mendeklarasikan Python >=3.11,<3.14. Runtime proyek tetap
3.14 sesuai keputusan pemilik. Pengujian API skill pada Hermes 3.14 memakai
override batas versi di environment terisolasi. Ini jalur eksperimental.
Dukungan resmi memerlukan versi Hermes yang menerima Python 3.14.
