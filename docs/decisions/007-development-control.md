# ADR 007 — Kontrol pengembangan

Status: accepted

Simpan diagram Mermaid, panduan Git worktree dan checkpoint di repo. AGENTS.md
menjadi panduan lintas agen. Tracker tetap menjadi sumber status resmi.

Helper worktree hanya membaca Git dan mencetak rencana perintah. Pembuatan dan
pembersihan dilakukan melalui Git setelah kondisi aktual diperiksa. Worktree
memisahkan direktori kerja, sementara referensi Git tetap dibagi.

Verifikasi lokal dan CI dicatat terpisah. Instruksi agen membantu mengurangi
klaim tanpa bukti. Kepatuhan tetap bergantung pada host dan model.
