# Rencana induk

## Tujuan

Membangun satu proyek Hermes untuk riset tren, strategi, hook, skrip, carousel dan video yang dapat diperiksa per tahap. Pengguna dapat meminta satu hasil kecil atau workflow lengkap.

## Hasil V1

1. Skill Hermes modular dengan entry point content-director.
2. Riset FB, Instagram dan TikTok dengan sumber bertanggal dan batas akses yang jelas.
3. Strategi, hook, skrip, CTA, adaptasi platform dan review bahasa.
4. Carousel gambar serta video HyperFrames dengan aset, timeline dan audit yang dapat ditelusuri.
5. Validator deterministik, pengujian, panduan setup lintas platform dan pelacakan proyek lokal.
6. Adapter Canva opsional yang aktif hanya atas permintaan eksplisit dan jika koneksi tersedia.
7. Diagram alur, panduan worktree, checkpoint dan verifikasi agen untuk pengembangan lintas sesi.
8. Home dan gateway Hermes terpisah per clone atau worktree, dengan uji isolasi terkontrol.
9. Gerbang rilis memeriksa artefak dan review per provider. Jalur model teks dan tool calling tersedia melalui kontrak portabel.
10. Paket sumber portabel dari commit Git, dengan manifest hash dan pengujian ekstraksi bersih.
11. CLI terpadu untuk setup, pemeriksaan dan siklus hidup gateway per repo.
12. Panel browser lokal dengan tombol dan panduan berbahasa Indonesia.

## Batasan

V1 tidak menjanjikan akses feed privat, jaminan viral, publikasi otomatis, dashboard web, atau runtime AI offline. Hermes dan layanan eksternal tetap membutuhkan instalasi serta izin pengguna. Artefak proyek berada di folder projects lokal yang diabaikan Git secara default.

## Ukuran keberhasilan

Pengguna dapat meng-clone repo, mengikuti setup untuk sistem operasi yang didukung, meminta satu hook atau workflow penuh melalui Hermes, dan memperoleh artefak yang dapat divalidasi. Jika tool tidak tersedia, sistem melaporkan blocker serta menyimpan hasil parsial. Pengujian lintas OS dan render nyata harus dibuktikan sebelum klaim dukungan penuh.

## Urutan dan perubahan

Status operasional mengikuti [roadmap](roadmap.md) dan
[tasks.json](../tracking/tasks.json). Paket kandidat dapat dipasang sesuai
[panduan deploy](../release/deployment.md). Rilis V1 masih menunggu bukti
pengujian langsung Nous dan NVIDIA serta review pada M5.

Gunakan roadmap dan tasks.json. Setiap perubahan ruang lingkup dicatat di ADR atau catatan perubahan rencana. Pekerjaan implementasi baru dimulai setelah perencanaan disepakati.
