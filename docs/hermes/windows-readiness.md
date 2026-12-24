# Kesiapan Windows

Panel Studio menyediakan alur konfigurasi pada home Hermes khusus clone ini.
Mulai dengan [panduan Windows 11](windows-11.md) dan pilih **Siapkan Studio**.

## Login dan model

1. Isi lokasi executable Hermes Windows di pengaturan gateway jika diperlukan.
   Pilih **Periksa perangkat** untuk melihat versi dan status kompatibilitas.
2. Hentikan gateway Studio jika sedang berjalan. Pilih **Buka pemilihan model
   Hermes**. Jendela interaktif Hermes terbuka dengan home Studio. Pilih NVIDIA
   dan masukkan kredensial melalui Hermes bila ingin memakai fallback.
3. Buka pemilihan model lagi, pilih Nous dan login melalui alur Hermes.
   Pilih model yang tersedia untuk akunmu. Tutup jendela Hermes setelah selesai.
4. Buka **Atur Nous dan fallback NVIDIA**, pilih **Muat pengaturan model**.
   Isi ID model sesuai akses akun. Aktifkan fallback bila kamu mengizinkan
   konteks dikirim ke NVIDIA. Simpan setelah membaca konfirmasi.
5. Gunakan **Buka chat Studio** untuk pengujian interaktif. Permintaan model
   dapat menimbulkan biaya. Periksa provider yang benar-benar menjawab.

Panel tidak meminta atau menampilkan token. Hermes menyimpan kredensial
sesuai perilakunya sendiri di home khusus. Mengganti daftar fallback membuat
cadangan config.yaml di .hermes-runtime/. File cadangan dapat memuat informasi
sensitif. Gunakan **Pulihkan cadangan terakhir** saat gateway berhenti.
Perubahan YAML melalui panel mempertahankan nilai konfigurasi lain, tetapi
komentar YAML tidak dipertahankan pada hasil simpan.

ID contoh tidak menjamin akses akun. Pemeriksaan versi menandai versi lain
sebagai belum diverifikasi. Hermes 0.19.0 memakai Python 3.14 secara eksperimental
karena metadata paket membatasi versi di bawah 3.14. CI Windows memakai
override tambahan pywinpty 3.0.5 di environment uji karena batas paket Hermes
mengecualikan versi tersebut. Kombinasi ini memerlukan pengujian kompatibilitas
dan tidak mengubah instalasi Hermes milik pengguna.

## Gateway dan konflik

Atur port sesuai konfigurasi Hermes atau pilih tanpa TCP jika tidak ada
listener. Gunakan token bot berbeda dari gateway Hermes lain. **Uji gateway
terkelola** memulai gateway sungguhan dan menghentikannya setelah pemeriksaan.
Tindakan ini dapat terhubung ke platform pesan yang dikonfigurasi. Panel
menolak tes saat gateway terkelola sudah aktif.

Pemeriksaan home dan port membantu mencegah konflik. Pemeriksaan port bersifat
sesaat dan tidak mendeteksi token bot yang dipakai di tempat lain. Uji dengan
akun dan bot nyata tetap memerlukan persetujuan serta konfigurasi pemilik.

## Pemulihan

Jika setup gagal, lihat rincian lokal dan ulangi **Siapkan Studio** setelah
memperbaiki prasyarat. Jika konfigurasi model perlu dikembalikan, gunakan
cadangan terakhir saat gateway berhenti. Untuk supervisor yang terhenti,
gunakan pemulihan gateway yang sudah tersedia. Jangan menghapus home Hermes
lain. Lihat [isolasi](isolation.md) untuk batas perlindungan.

Pengujian CI Windows memakai dua home sementara tanpa token pengguna.
Autentikasi, inferensi berbayar, dan failover dengan akun nyata memerlukan
validasi lokal. Dua permintaan provider yang berhasil belum membuktikan
failover otomatis saat provider utama gagal.
