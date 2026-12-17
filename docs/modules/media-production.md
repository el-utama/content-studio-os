# Produksi media lokal

Sistem visual berada di engine/design. Layout menghasilkan SVG 1080 × 1350
untuk carousel dan 1080 × 1920 untuk video. Teks tetap dapat diedit sebagai SVG.
Warna, margin, dan ilustrasi dapat diperluas dalam modul kecil. Pilihan visual
yang tersedia tercantum di engine/design/illustrations.py. Tanpa visual,
ilustrasi abstrak digunakan. Teks yang melampaui batas ditolak.

## Prasyarat

Python 3.14, Node minimal 22.19 (disarankan 24), npm, FFmpeg dan ffprobe.
Browser HyperFrames diunduh ke .cache/hyperframes dalam repo. Runtime dan
dependensi diunduh saat setup. Versi paket dikunci di package-lock.json.
Tidak ada path OS yang disimpan dalam source. Cache, node_modules dan output
proyek diabaikan Git. Koneksi internet diperlukan saat pemasangan awal.

    python scripts/setup_renderer.py --browser

## Carousel dan video

Gunakan Python dari virtual environment proyek. Direktori tujuan harus kosong.

    python scripts/produce.py carousel tests/fixtures/m3/carousel.json projects/demo/carousel
    python scripts/produce.py video tests/fixtures/m3/video.json projects/demo/source
    python scripts/produce.py render projects/demo/source projects/demo/preview.mp4
    python scripts/render_smoke.py

Perintah render memakai kualitas looks secara default. Untuk tes cepat,
gunakan --quality draft --fps 24. Source HTML, CSS, GSAP, font dan timeline
disalin ke direktori source. Lisensi font Inter disertakan. GSAP mengikuti
lisensi paketnya. Tinjau hasil render setiap scene sebelum publikasi.

## Timing

Scene video harus berurutan tanpa jeda dan berdurasi minimal dua detik.
Tanpa audio, kata muncul bergiliran sebagai animasi dekoratif. Dengan audio
dan timestamp yang telah diperiksa terhadap rekaman, gunakan --audio dan
--cues bersamaan. Timestamp bersifat relatif terhadap awal scene dan hanya
berlaku untuk kata pada headline.

Format cues adalah objek dengan ID scene sebagai kunci. Setiap nilai berisi
array kata sesuai urutan headline, misalnya:

    {"s1": [{"word": "Cek", "start": 0.2, "end": 0.5}]}

Semua scene dan semua kata harus tercantum. ffprobe memeriksa durasi audio.
Pemeriksaan ini tidak membuktikan kesesuaian ucapan. Periksa sinkronisasi
terhadap rekaman sebelum menyatakan hasil siap terbit.

## Canva

Canva hanya dipakai atas permintaan eksplisit. Perintah berikut menyiapkan
SVG untuk diimpor melalui koneksi Canva yang berizin.

    python scripts/produce.py canva tests/fixtures/m3/carousel.json projects/demo/canva --explicit-request

Perintah ini belum membuat desain di Canva. Hermes harus memakai koneksi
Canva yang tersedia dan memeriksa desain hasil impor. Tanpa koneksi, status
tetap awaiting_authorized_connection.
