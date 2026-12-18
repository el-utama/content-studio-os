# Git worktree

Gunakan worktree untuk memisahkan tugas yang dikerjakan bersamaan. Setiap
worktree memiliki direktori kerja dan index sendiri. Riwayat Git dan referensi
branch tetap dibagi. Satu branch biasanya hanya dapat dibuka di satu worktree.

## Sebelum bekerja

Dari root repo, periksa status dan daftar worktree.

    git status --short --branch
    git worktree list
    python scripts/worktree.py status

Untuk tugas baru, buat rencana dengan base yang sudah tersedia secara lokal.

    python scripts/worktree.py plan --task M7-01 --base main

Perintah hanya mencetak branch, path, commit dasar dan argv. Periksa hasilnya.
Jalankan perintah Git yang tercetak jika worktree memang diperlukan. Script
menolak path atau branch yang sudah ada. Gunakan worktree yang ada bila tugas
tersebut sudah berjalan. Untuk repo di lokasi lain gunakan opsi --repo sebelum
subcommand.

## Selama bekerja

Kerjakan perubahan di direktori worktree tugas. Periksa branch dan status sebelum
menulis. Catat ID tugas dan branch di checkpoint. Jangan mengubah worktree milik
tugas lain atau menimpa perubahan yang belum dikomit.

Worktree baru tidak membawa file lokal yang diabaikan Git seperti .env, .venv,
node_modules atau projects/. Siapkan dependensi sesuai panduan repo. Kelola
kredensial melalui mekanisme aman host. Jangan menyalin rahasia ke Git.

## Integrasi dan pembersihan

Review diff dan hasil tes sebelum mengintegrasikan branch. Periksa status CI
untuk commit yang benar. Setelah perubahan disimpan dan integrasi dipastikan,
periksa status worktree lalu gunakan git worktree remove dengan path yang tepat.
Git akan menolak worktree yang masih memiliki perubahan. Jangan gunakan --force
atau menghapus branch secara otomatis. Jika ada file penting yang diabaikan Git,
simpan terlebih dahulu karena penghapusan direktori dapat menghilangkannya.

Gunakan git worktree list untuk memeriksa hasil. Jika direktori sudah terhapus
di luar Git, periksa git worktree prune --dry-run sebelum membersihkan metadata.
