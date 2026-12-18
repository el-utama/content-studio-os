# ADR 006 — Kontrak lintas model

Status: accepted

Instruksi skill Hermes menjadi sumber bersama. Tambahkan prompt portabel,
kontrak JSON dan adapter host lokal dengan daftar tool terbatas. Model tanpa
tool calling dapat menghasilkan draf untuk validasi manual.

Konsekuensinya, integrasi provider tetap menjadi tanggung jawab host. Kemampuan
mengikuti instruksi, akses data dan eksekusi bergantung pada model serta host.
Draf tidak dapat menyatakan audit selesai atau produksi telah dijalankan.
