# ADR 005 — Python 3.14

Status: accepted

Content Studio OS mendukung Python 3.14 saja. Versi patch mengikuti pembaruan
keamanan dan perbaikan dalam seri 3.14. pyproject.toml, .python-version, setup,
validator CLI dan matriks CI mengikuti keputusan ini.

Hermes dan tool eksternal tetap memerlukan pemeriksaan persyaratan versi masing-masing.
Environment terpisah dapat menggunakan interpreter 3.14 yang sama. Pengujian pada
versi lain tidak menjadi bagian matriks dukungan proyek.
