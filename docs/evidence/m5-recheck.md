# Pemeriksaan ulang M5

Tanggal 18 Desember 2026. Basis kode 345c96d1314abeee2b76a7a5d3f714f938823434.

## Hasil lokal

Hermes offline smoke lulus pada Python 3.14. Skill content-director,
workflow-router, hook-lab, hyperframes-production, render-auditor dan
revision-coordinator dimuat. Project terdaftar pada profil sementara.

Fixture menghasilkan lima hook dan video 72 detik dengan delapan scene.
Metadata video menunjukkan H.264, 1080 × 1920 dan 24 fps. SHA-256 video
9601fe1b1fddb4dba83f90a2dad7083453bdb37f3886a4ab879f5cb4a4689758.
Artefak disimpan lokal di projects/ dan tidak dikomit.

Sampel gambar delapan scene diperiksa secara visual. Teks terbaca pada sampel
dan ilustrasi sesuai topik label. Tata letak berulang dan narasi sangat
singkat. Perbandingan frame awal dengan frame 0,5 detik setelah awal setiap
scene menunjukkan perubahan pada delapan scene. Pemeriksaan ini belum mencakup
kualitas gerak sepanjang video. Fixture tidak memiliki audio. Audit tetap
DRAFT dengan review editorial, visual, teks dan timing yang belum dituntaskan.

## Batas pengujian

Fixture memakai hook dan skrip tetap. Hermes tidak melakukan inferensi model
dalam pengujian ini. Lingkungan pengujian tidak memiliki kredensial Nous atau
NVIDIA NIM yang tersedia. Login dan akses model perlu disiapkan di profil
Hermes milik pengguna. Jangan memasukkan token ke repo atau percakapan.

Uji langsung dengan model utama dan fallback masih diperlukan. Ikuti
[panduan validasi](../hermes/live-validation.md) dan
[panduan provider](../hermes/providers.md). Periksa hasil nyata sebelum
mengisi bukti gerbang rilis. M5 tetap blocked.

## CI

Pada pemeriksaan ini Foundation dan Hermes offline lulus untuk commit basis.
Media Windows dan Linux lulus. Job media macOS sebelumnya dibatalkan dan telah
diminta ulang di [run media](https://github.com/el-utama/content-studio-os/actions/runs/50290341007).
Saat pemeriksaan job macOS masih mengantre. Periksa hasil terakhir pada run
tersebut sebelum menyatakan matriks media lengkap.
