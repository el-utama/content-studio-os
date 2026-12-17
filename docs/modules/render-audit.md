# Audit hasil render

Gunakan Python 3.14, FFmpeg dan ffprobe. Jalankan dari root repo. Direktori
keluaran harus baru atau kosong.

    python scripts/audit_video.py tests/fixtures/m3/video.json projects/demo/preview.mp4 projects/demo/audit

Kode keluar 0 berarti READY, 2 berarti review belum selesai atau ada masalah,
dan 1 berarti proses gagal. Audit menyimpan audit.json, measurements.json,
frame tiap scene dan review-template.json. Pengukuran memeriksa profil MP4,
durasi, dua sampel per scene dan level audio jika tersedia. Sampel dapat melewatkan
cacat di antara frame. Periksa video utuh, teks, gerak, transisi, dan audio.

Salin review-template.json ke file baru. Isi setiap pemeriksaan dengan pass,
fail atau pending berdasarkan hasil pemeriksaan nyata. Gunakan file tersebut
untuk audit ulang ke direktori baru.

    python scripts/audit_video.py tests/fixtures/m3/video.json projects/demo/preview.mp4 projects/demo/audit-final --review projects/demo/review.json

Review terikat SHA-256 video dan skrip. Perubahan file membatalkan review lama.
Status READY mencakup pemeriksaan yang dinyatakan dalam scope audit.

## Revisi

    python scripts/revise_video.py tests/fixtures/m3/video.json projects/demo/preview.mp4 projects/demo/repair

Perintah ini memperbaiki resolusi, codec atau container yang tidak sesuai dengan
profil melalui transkode. Input dipertahankan. Rasio gambar dipertahankan dengan
padding bila diperlukan. Setiap kandidat diaudit ulang. Maksimal dua percobaan
per masalah dalam satu run. Cacat isi, timing dan audio perlu diperbaiki melalui
sumber atau editor terkait. Transkode dapat mengubah kualitas dan framing,
sehingga review visual baru tetap diperlukan.

    python scripts/compare_reviews.py projects/demo/audit/review-template.json projects/demo/audit-final/review-template.json

Tambahkan --review untuk file review lama dan --output untuk file baru jika
ingin membawa pemeriksaan yang masih berlaku. Render yang berubah membatalkan
semua pemeriksaan scene. Pemeriksaan global dibawa hanya jika skrip dan render
sama. Pemeriksaan yang dibawa tetap perlu diverifikasi jika konteks berubah.

## Portabilitas

CI menjalankan render HyperFrames, audit frame dan smoke test revisi pada Linux,
macOS dan Windows. Setiap job mengunggah portability.json berisi versi runtime,
metadata render dan jumlah scene yang diukur. Review manual tetap pending.
Jalankan scripts/verify_portability.py pada direktori keluaran
scripts/render_smoke.py --keep untuk mereproduksi laporan lokal.
