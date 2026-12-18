# Checkpoint pekerjaan

Gunakan satu file per tugas di docs/tracking/checkpoints/ dengan nama ID tugas
huruf kecil dan ekstensi .md. Salin [template](../tracking/checkpoints/TEMPLATE.md)
saat tugas dimulai. Checkpoint membantu perpindahan sesi. Tracker tetap menjadi
sumber status resmi.

## Isi dan pembaruan

Catat tugas, branch, commit dasar, status, perubahan, perintah verifikasi dan
hasilnya, blocker serta langkah berikutnya. Bedakan hasil lokal dari CI.
Perbarui setelah perubahan penting atau sebelum berhenti. Jangan mencatat token,
path home, data pelanggan atau isi rahasia. Checkpoint yang dikomit mengikuti
review biasa.

Untuk membuat draf dari status Git aktual, jalankan python scripts/checkpoint.py --task M7-01. Salin hasil ke file checkpoint tugas, lalu isi perubahan, hasil tes, blocker dan langkah berikutnya. Script tidak menulis file atau mengklaim tes telah lulus.

## Melanjutkan

Baca tracker dan checkpoint. Periksa git status, git branch --show-current dan
git worktree list. Cocokkan commit serta diff dengan catatan. Jika berbeda,
periksa kondisi aktual dan perbarui checkpoint. Jalankan tes yang relevan
sebelum menyatakan selesai. Hasil CI harus merujuk commit yang diuji.
