# Validasi Hermes

## Offline

Hermes Agent 0.19.0 mendeklarasikan Python >=3.11,<3.14. Pengujian
eksperimental proyek pada Python 3.14 memakai environment terpisah dan
`pip install --ignore-requires-python hermes-agent==0.19.0`. Ini mengabaikan
batas dukungan upstream. CI menguji jalur ini untuk mendeteksi regresi.
Jangan menganggapnya sebagai dukungan resmi Hermes.
Siapkan environment proyek dan renderer sesuai panduan media. Jalankan skrip
berikut dengan interpreter environment Hermes dan interpreter proyek.

    python scripts/hermes_offline_smoke.py --project-python PATH_TO_PROJECT_PYTHON

Ganti PATH_TO_PROJECT_PYTHON dengan interpreter .venv proyek. Tambahkan
--keep untuk menyimpan hasil fixture di projects/. Pemeriksaan membaca konteks
dan skill Hermes, mendaftarkan project pada database profil sementara, lalu
menjalankan fixture hook dan video lokal. Pemeriksaan memakai API internal
Hermes dan memblokir koneksi socket pada proses pemeriksaan Hermes.
Tidak ada inferensi model dalam pengujian ini.

## Dengan model nyata

Pengujian ini mengirim prompt ke provider yang dikonfigurasi pada Hermes dan
dapat menimbulkan biaya. Pilih provider dan model yang sudah diizinkan.
Jangan memasukkan rahasia ke prompt atau laporan.

Dari root repo, jalankan launcher terisolasi berikut, lalu gunakan content-director.

    python scripts/hermes_local.py chat

Contoh permintaan uji

- Buat lima hook bahasa Indonesia tentang memeriksa label produk sebelum
  digunakan. Simpan hasil ke projects/live-check/hooks.json.
- Buat skrip video edukasi 72 detik dengan delapan scene tentang memeriksa
  label produk. Gunakan HyperFrames, simpan skrip dan source serta render ke
  projects/live-check/. Jalankan audit dan laporkan pemeriksaan yang pending.

Periksa skill yang benar-benar dimuat, validasi skrip dengan scripts/validate.py,
periksa MP4 dan jalankan scripts/audit_video.py. Tinjau setiap scene dan audio
jika ada. Catat versi Hermes, model, tanggal, path artefak, hasil dan blocker
pada laporan lokal. Hindari menyimpan token atau log percakapan sensitif.

## Bukti gerbang rilis

Uji Nous dan NVIDIA secara terpisah pada home Hermes khusus. Pilih model
utama untuk uji pertama, lalu pilih NVIDIA dan model fallback untuk uji kedua.
Pastikan provider yang benar benar-benar menjawab setiap permintaan. Simpan
hasil hook dan video untuk masing-masing sesi. Periksa biaya dan izin akun
sebelum mengirim prompt. Pengujian terpisah ini belum membuktikan failover
otomatis saat provider utama gagal.

Salin [contoh manifest](../../examples/release/m5-live.example.json) ke
projects/release-evidence/m5-live.json. Ganti semua nilai REPLACE, waktu,
referensi sesi dan hash dengan data aktual. Contoh tidak memenuhi gerbang.
Semua path artefak relatif terhadap root dan harus berada di projects/.
Gunakan sesi berbeda untuk setiap run. Jangan simpan token atau percakapan
sensitif di artefak.

File hooks.json berisi objek dengan field hooks berupa lima string berbeda.
Review hook berupa JSON dengan field reviewer, reviewed_at berzona waktu,
artifact_sha256 dan checks. Checks harus memuat editorial, distinct dan
accuracy dengan nilai pass setelah peninjauan nyata.

Untuk setiap video jalankan audit awal dengan FFmpeg dan ffprobe tersedia.

    python scripts/audit_video.py projects/live-check/primary/script.json projects/live-check/primary/video.mp4 projects/live-check/primary/audit

Audit awal menghasilkan review-template.json dan frame sampel. Tonton video
utuh dan periksa teks, visual, timing serta audio jika ada. Salin template
sebagai video-review.json. Isi setiap pemeriksaan dengan pass hanya setelah
lulus, serta tambahkan reviewer dan reviewed_at berzona waktu. Ulangi untuk
fallback. Hash pada template mengikat review ke skrip dan video yang tepat.

Isi SHA-256 setiap file dalam manifest. Contoh perintah lintas OS dari root

    python -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('projects/live-check/primary/video.mp4').read_bytes()).hexdigest())"

Jalankan gerbang

    python scripts/release_check.py --evidence projects/release-evidence/m5-live.json

Gerbang memeriksa file, hash, model yang dinyatakan, hasil audit video dan
review. Identitas reviewer dan asal sesi tetap memerlukan verifikasi manusia.
Bukti lokal diabaikan Git. Catat ringkasan nonrahasia dan hasil CI untuk commit
yang diperiksa sebelum memperbarui tracker M5. Jangan tandai selesai jika
provider atau review belum dapat diverifikasi.

Untuk pilihan Nous Portal dan NVIDIA NIM, lihat [panduan provider](providers.md).
