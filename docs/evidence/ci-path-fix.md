# Perbaikan CI path lintas OS

## Run yang gagal

[Foundation checks #3](https://github.com/el-utama/content-studio-os/actions/runs/49603170588)
pada commit 5400ec8743cd517f74c524773d906c9361a0ad0c.

Linux lulus. Windows dan macOS gagal pada test_paths. Fungsi
resolve_artifact mengembalikan path yang sudah dinormalisasi. Path temporary
directory dapat memakai alias sistem, sehingga perbandingan dengan path
yang belum dinormalisasi gagal.

## Perbaikan

Ekspektasi tes dinormalisasi dengan Path.resolve(). Ditambahkan tes root
dengan komponen '..' dan tes penolakan symlink yang keluar dari root.
Tes symlink dilewati jika OS atau izin tidak mendukung pembuatannya.

## Verifikasi

Pada Linux dengan CPython 3.14.11, 23 tes lulus dan pemeriksaan struktur
lulus. Hasil Windows dan macOS perlu dikonfirmasi melalui run CI baru.
