# Desain dan produksi

## Modul
- visual-director menentukan sistem warna, tipografi, grid dan aset.
- carousel-designer membuat komposisi per halaman.
- motion-designer menentukan timeline, highlight dan durasi hold.
- video-backend-router memeriksa kemampuan runtime.
- hyperframes-production menghasilkan source dan MP4 bila renderer tersedia.
- canva-production bersifat opsional dengan koneksi dan permintaan eksplisit.

## Kontrak
Skrip tervalidasi masuk. Source komposisi dan hasil render disimpan melalui scripts/produce.py. Audit hasil menggunakan scripts/audit_video.py. Waktu transisi masuk dalam durasi scene. Highlight suara membutuhkan timestamp audio nyata. Tanpa audio, reveal kata bersifat dekoratif. Simpan source yang dapat diedit.

## Penerimaan
Verifikasi jumlah scene, durasi, dimensi, keterbacaan, margin dan setiap frame representatif. Render gagal mencatat alasan dan source yang tersedia. Jangan berpindah ke Canva otomatis.

## Asal
carousel-visual-designer, video-motion-designer, video-backend-router, hyperframes-production, canva-carousel-production dan publish-ready-content-workflow dari Editorial Carousel Studio.
