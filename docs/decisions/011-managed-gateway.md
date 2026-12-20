# ADR 011 — Supervisor gateway per repo

Status: accepted

CLI Studio mengelola satu supervisor gateway per clone melalui reservasi
direktori dan identitas instance pada .studio-runtime/. Supervisor memulai
Hermes dengan home khusus dan lingkungan yang sudah disaring.

Stop mengirim permintaan lokal ke supervisor. Supervisor menghentikan proses
anak yang dimilikinya. Linux dan macOS memakai grup proses. Windows memakai
Job Object untuk proses yang berhasil masuk ke job. Tidak ada pencarian
proses berdasarkan nama atau penghentian PID arbitrer.

State dan log diabaikan Git. Recovery hanya membersihkan reservasi lama setelah
kedua PID yang tercatat tidak aktif. Supervisor yang mati mendadak dapat
memerlukan pemeriksaan manual. Isolasi home tidak membentuk sandbox OS.
