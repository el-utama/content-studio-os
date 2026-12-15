# ADR 001 — Hermes sebagai host

Status: accepted

Konteks: pengguna menjalankan Hermes Agent. Skill awal berasal dari dua plugin ChatGPT yang memiliki aturan dan cakupan tumpang tindih.

Keputusan: migrasikan instruksi yang relevan ke SKILL.md Hermes dan gunakan .hermes.md sebagai konteks proyek. Dokumentasikan external_dirs sebagai opsi konfigurasi lokal. Uji resolusi skill pada versi Hermes yang didukung.

Konsekuensi: plugin ChatGPT tidak otomatis dijalankan di Hermes. Diperlukan adaptasi instruksi, tool dan pengujian penemuan skill. Tidak ada ketergantungan pada Codex.
