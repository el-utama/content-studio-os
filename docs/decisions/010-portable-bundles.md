# ADR 010 — Paket sumber portabel

Status: accepted

Paket dibangun dari blob pada HEAD Git. File yang belum dikomit tidak masuk
paket. Daftar path dibatasi ke sumber proyek dan file runtime lokal ditolak.
Manifest mencatat commit dan SHA-256 tiap file. Ekstraksi memverifikasi isi
dan membutuhkan direktori baru.

Workflow paket menguji hasil ekstraksi dan menyimpan artefak kandidat di
GitHub Actions. Paket tidak menyertakan interpreter, Hermes, browser,
kredensial atau hasil proyek. Runtime dan dependensi dipasang pada mesin tujuan.

Checksum membantu memeriksa integritas. Identitas penerbit memerlukan sumber
checksum yang terpercaya. Filter path tidak menjamin bebas rahasia dalam isi
file. Rilis publik tetap mengikuti gerbang V1 dan persetujuan pemilik repo.

Lihat [panduan deploy](../release/deployment.md).
