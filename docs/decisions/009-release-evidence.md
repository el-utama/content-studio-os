# ADR 009 — Bukti rilis per provider

Status: accepted

Gerbang V1 membutuhkan dua run yang dinyatakan live, satu untuk model Nous
dan satu untuk NVIDIA. Setiap run merujuk file lokal dengan SHA-256, review
hook serta review video yang terikat pada revisi skrip dan render.

Gerbang mengulang pengukuran video dan menolak blocker atau review pending.
Identitas reviewer dan asal sesi merupakan pernyataan yang perlu diperiksa
manusia. Model yang disetujui tercantum di engine/release/gate.py. Perubahan
model memerlukan peninjauan kebijakan dan pembaruan contoh konfigurasi.

Pengujian gateway memakai dua home sementara tanpa token. Uji ini tidak
membuktikan pengiriman pesan, failover atau inferensi langsung.
