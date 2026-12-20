# CLI Content Studio

Untuk penggunaan dengan tombol, buka [panel Studio](panel.md). Perintah di bawah tersedia untuk otomasi dan pengembangan.

Jalankan dari root repo dengan Python 3.14. CLI memakai `python scripts/studio.py`.
Setelah setup, perintah memakai interpreter .venv proyek jika tersedia.

## Persiapan

    python scripts/studio.py doctor
    python scripts/studio.py setup --renderer
    python scripts/studio.py check
    python scripts/studio.py test

Setup memasang dependensi Python, membuat home Hermes khusus dan, dengan
--renderer, memasang dependensi HyperFrames serta browser. Hermes harus sudah
tersedia. Lihat [isolasi Hermes](isolation.md) dan [batas versi](setup.md).
Untuk executable di luar PATH, letakkan opsi sebelum perintah

    python scripts/studio.py --hermes PATH_TO_HERMES check

## Gateway terkelola

Konfigurasikan provider dan platform pada home khusus sesuai
[panduan provider](providers.md) dan [isolasi](isolation.md). Gunakan token bot
dan port yang berbeda untuk setiap repo.

    python scripts/studio.py start --no-tcp
    python scripts/studio.py status
    python scripts/studio.py stop

Gunakan --no-tcp hanya jika tidak ada listener TCP. Untuk listener yang sudah
dikonfigurasi, nyatakan setiap port dengan --port, misalnya
`start --port 8643`. Pemeriksaan port bersifat sesaat dan tidak mengubah
konfigurasi Hermes.

Alias `hermes start`, `hermes status` dan `hermes stop` menjalankan
pengelolaan yang sama. Supervisor berjalan di latar belakang. Stop dapat
dijalankan dari terminal lain pada clone yang sama. Ia hanya menghentikan
proses gateway yang dibuat supervisor. Jangan menjalankan gateway manual dan
terkelola pada home yang sama.

Start menunggu readiness hingga 30 detik. Jika waktu habis, periksa status dan log.
Status phase running menunjukkan proses sudah diluncurkan. gateway_ready
menunjukkan state running yang dilaporkan Hermes dengan PID yang sesuai.
Ini belum membuktikan bot dapat mengirim pesan. Log dan state berada di
.studio-runtime/ yang diabaikan Git. Log dapat mengandung data sensitif.

Jika supervisor terputus, `stop` dapat gagal. Periksa status dan log.
`recover` membersihkan reservasi lama hanya jika kedua PID tercatat dan
keduanya sudah tidak aktif, setelah heartbeat berusia lebih dari 90 detik.
Jika kepemilikan proses tidak lengkap, periksa proses secara manual sebelum
membersihkan reservasi. CLI tidak menghentikan PID yang tidak dimilikinya.

## Chat dan produksi

    python scripts/studio.py chat
    python scripts/studio.py produce video tests/fixtures/m3/video.json projects/demo/source
    python scripts/studio.py render projects/demo/source projects/demo/preview.mp4 --fps 24
    python scripts/studio.py validate script tests/fixtures/script.json
    python scripts/studio.py bundle verify dist/content-studio-os.zip

Chat berjalan di terminal. Gateway terkelola tetap berjalan sampai stop.
Produksi media dijalankan per perintah. Video memakai HyperFrames secara
default. Canva memerlukan permintaan eksplisit dan koneksi berizin.
