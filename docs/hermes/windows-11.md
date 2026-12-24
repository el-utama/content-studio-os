# Content Studio di Windows 11

Paket desktop menyediakan **Content Studio.exe** untuk membuka panel tanpa
terminal. Paket dibuat oleh workflow Windows. Python 3.14 tetap diperlukan
untuk menjalankan engine. Hermes harus tersedia sebagai executable yang dapat
dijalankan langsung di Windows dan mendukung home terpisah.

## Unduh dan buka

1. Buka tab **Actions** di GitHub, lalu pilih **Windows desktop package** dan
   proses yang berhasil untuk commit yang ingin digunakan.
2. Unduh artefak **content-studio-windows**. Ekstrak arsip unduhan GitHub, lalu
   ekstrak **content-studio-windows.zip** seluruhnya ke folder pilihan.
3. Buka folder **Content Studio** dan klik ganda **Content Studio.exe**.
4. Di panel, pilih **Buat shortcut Desktop** jika ingin akses cepat. Shortcut
   yang sudah ada tidak ditimpa.
5. Pilih **Periksa perangkat**, lalu **Siapkan Studio**. Biarkan HyperFrames
   aktif untuk video. Setup memerlukan internet dan dapat mengunduh browser.
6. Ikuti [wizard kesiapan Windows](windows-readiness.md) untuk login, model,
   fallback dan tes gateway. Atur lokasi Hermes bila belum ditemukan. Ikuti panduan
   [isolasi](isolation.md) dan [provider](providers.md), lalu periksa konfigurasi
   dan mulai gateway dari panel.

Simpan seluruh isi folder bersama. Jika folder dipindahkan, buat ulang
shortcut agar menunjuk ke lokasi baru. Jika Python 3.14 belum ditemukan,
peluncur menawarkan halaman unduhan resmi Python.

## Kebutuhan perangkat

- Python 3.14 untuk engine dan lingkungan proyek.
- Hermes dengan executable lokal dan dukungan home terpisah. Instalasi Hermes
  0.19 pada Python 3.14 masih eksperimental. Lihat [batas versi](setup.md).
- Node.js dan npm untuk HyperFrames, serta FFmpeg dan FFprobe untuk produksi
  media. Panel menampilkan hasil deteksi. Versi dan kebutuhan render dijelaskan
  di [panduan media](../modules/media-production.md).

Paket tidak memasang aplikasi sistem atau mengubah Hermes lama secara otomatis.
Hermes yang hanya tersedia di WSL belum tercakup oleh peluncur Windows ini.
Gunakan [panduan panel](panel.md) di lingkungan tempat Hermes berjalan.

## Keamanan dan verifikasi

Artefak menyertakan checksum SHA-256 ZIP dan manifest hash peluncur. Unduh dari
workflow repository yang dipercaya. Peluncur belum ditandatangani secara digital
sehingga Windows dapat menampilkan peringatan reputasi. Periksa sumber dan
checksum sebelum menjalankan. Ikuti kebijakan keamanan perangkatmu.

CI membangun dan menguji peluncur di Windows Server. Pengujian klik ganda,
shortcut Desktop asli, dan SmartScreen pada Windows 11 fisik tetap perlu
dilakukan di perangkat pengguna.
