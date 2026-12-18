# Pelacakan pekerjaan

tasks.json adalah sumber status tunggal. Roadmap adalah ringkasan milestone. Gunakan ID tugas dalam commit dan laporan audit.

## Status
- planned: belum dimulai
- in_progress: sedang dikerjakan
- blocked: ada penghalang dengan alasan tercatat
- done: acceptance terpenuhi dan bukti tercatat

Gunakan [checkpoint](../development/checkpoints.md) untuk melanjutkan tugas lintas sesi.

## Aturan
Mulai tugas jika dependensi done. Saat mengubah status, perbarui updated_at dan evidence. Untuk blocked isi blocker dan langkah pemulihan. Bukti dapat berupa path tes, laporan atau commit. Jangan menandai tes render selesai dari tes struktur saja.

Catat perubahan keputusan di docs/decisions. Ketika scope berubah, perbarui tasks.json dan roadmap pada commit yang sama. Review dampak pada tugas hilir. Dokumentasi M0 selesai melalui commit rencana ini.
