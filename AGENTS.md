# Panduan agen Content Studio OS

Berlaku untuk seluruh repo. Baca README.md, docs/tracking/README.md,
docs/tracking/tasks.json dan docs/architecture/flows.md sebelum mengubah kode.
Hermes juga membaca .hermes.md. Gunakan kontrak lintas model bila diperlukan.

## Mulai dan lanjutkan

- Periksa git status --short --branch, branch aktif dan git worktree list.
- Baca checkpoint tugas yang ada. Cocokkan dengan diff dan commit aktual.
- Pilih tugas dengan dependensi selesai. Gunakan [panduan worktree](docs/development/worktrees.md)
  untuk pekerjaan bersamaan. Jangan menimpa perubahan yang tidak dibuat sendiri.
- Pecah perubahan menurut tanggung jawab modul. Perbarui checkpoint sesuai
  [panduan](docs/development/checkpoints.md).

## Verifikasi

- Jalankan tes yang relevan dan python scripts/check_structure.py.
- Catat perintah dan hasil nyata. Tandai tes yang belum dijalankan.
- Klaim CI hanya berdasarkan status commit terkait. Periksa artefak nyata
  sebelum menyatakan render atau audit selesai.
- Perbarui tracker dan bukti ketika status berubah. Laporkan blocker dan langkah
  pemulihan. Jangan mengarang hasil atau akses tool.

## Batas proyek

Gunakan Python 3.14, path relatif, dan modul kecil. HyperFrames adalah default
video. Canva hanya atas permintaan eksplisit. Jangan komit rahasia atau data
pribadi. Publikasi memerlukan instruksi pengguna.
