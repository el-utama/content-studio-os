# ADR 003 — Portabilitas

Status: accepted

Keputusan: simpan kode, konfigurasi contoh, template, aset berlisensi dan lockfile di repo. Gunakan path relatif, API filesystem lintas platform dan subprocess tanpa shell. Setup mendeteksi runtime yang tersedia.

Konsekuensi: Hermes, Python, Node, FFmpeg, browser render dan akses layanan tetap menjadi prasyarat mesin. Portabilitas source tidak menjamin operasi offline atau binary universal. Catat hasil uji tiap OS. Jangan mengemas rahasia atau cache.
