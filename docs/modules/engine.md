# Engine dan portabilitas

## Modul

- engine/workflows memilih tahap berdasarkan permintaan.
- engine/state menyimpan revisi dan dependensi artefak.
- engine/validation memeriksa schema, timeline, referensi dan path.
- engine/design dan engine/motion membangun layout serta timeline.
- engine/production mengisolasi adapter HyperFrames dan handoff Canva.
- engine/quality memeriksa hasil render dan membatasi revisi.
- engine/release memeriksa gerbang rilis.

## Entry point

- scripts/doctor.py memeriksa runtime.
- scripts/setup.py menyiapkan environment Python secara opsional.
- scripts/validate.py memvalidasi artefak JSON.
- scripts/produce.py membangun source dan menjalankan render.
- scripts/audit_video.py dan scripts/revise_video.py memeriksa hasil.
- scripts/release_check.py memeriksa gerbang rilis.

## Dependensi

Python 3.14 digunakan untuk engine. Node dan HyperFrames dikunci melalui
package-lock.json. FFmpeg dan browser diperlukan untuk render. Cache,
virtual environment dan hasil proyek diabaikan Git. Lihat
[panduan media](media-production.md) dan [bukti M4](../evidence/m4.md).

## Pengujian

Tes unit berjalan tanpa akun eksternal. CI menguji render dan audit pada
Linux, macOS dan Windows. Integrasi Hermes offline memakai versi yang tercatat
di [bukti M5](../evidence/m5.md). Hermes 0.19.0 pada Python 3.14 masih eksperimental.
