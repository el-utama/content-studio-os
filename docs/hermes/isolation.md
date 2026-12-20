# Hermes terpisah untuk Content Studio OS

Launcher memilih .hermes-runtime/ di root clone sebagai HERMES_HOME untuk
proses anak. Folder ini diabaikan Git. Hermes portable yang sudah ada tidak
diubah. Setiap clone dan worktree memiliki home sendiri.

## Persiapan

Gunakan Python 3.14 untuk launcher. Hermes harus sudah tersedia sebagai
executable. Jika hermes tidak ada di PATH, letakkan opsi --hermes PATH sebelum
subcommand. Gunakan executable Hermes portable yang memang mendukung
HERMES_HOME. Launcher memeriksa path konfigurasi sebelum menjalankan perintah.

    python scripts/hermes_local.py init
    python scripts/hermes_local.py check
    python scripts/hermes_local.py model
    python scripts/hermes_local.py skills list
    python scripts/hermes_local.py project create
    python scripts/hermes_local.py project show

Contoh dengan executable eksplisit

    python scripts/hermes_local.py --hermes PATH_TO_HERMES check

Init membuat config.yaml baru dengan skills.external_dirs relatif ke home.
Init tidak menimpa home yang sudah ada. Model membuka pemilihan dan login
Hermes pada home khusus. Project create mendaftarkan clone pada profil ini.
Untuk penggunaan harian jalankan

    python scripts/hermes_local.py chat

## Gateway

Konfigurasikan platform dan kredensial bot khusus pada home tersebut sesuai
panduan Hermes. Simpan kredensial hanya di penyimpanan lokal yang aman.
Gunakan token bot berbeda untuk setiap gateway. Jika API server atau webhook
aktif, atur port berbeda di konfigurasi Hermes khusus ini.

Setelah konfigurasi, pilih perintah yang sesuai

    python scripts/hermes_local.py gateway status
    python scripts/hermes_local.py gateway run --port 8643

Ulangi --port untuk setiap listener TCP yang dikonfigurasi. Angka tersebut
hanya diperiksa ketersediaannya pada loopback IPv4. Launcher tidak mengubah
port konfigurasi. Pemeriksaan bersifat sesaat dan tidak mendeteksi konflik
token bot. Jika tidak ada listener TCP yang dikonfigurasi, gunakan

    python scripts/hermes_local.py gateway run --no-tcp

Gateway berjalan di foreground. Hentikan dengan Ctrl+C di terminalnya.
Launcher tidak memasang layanan sistem, mengganti gateway yang berjalan,
atau menerima argumen profile dan force.

## Batas isolasi

Launcher menolak home tanpa marker, symlink dan junction di dalam home,
serta profil tambahan saat memulai gateway. Ia tidak mewariskan variabel
provider atau token bot dari terminal. Konfigurasi dan kredensial dapat
dimuat Hermes dari home khusus. Periksa juga kebijakan secret atau managed
scope tingkat mesin pada instalasi Hermes kamu.

Pemisahan ini mengurangi konflik konfigurasi dan state. Proses dengan akses
filesystem yang sama masih dapat membaca folder lain. Untuk batas keamanan
lebih kuat, gunakan akun OS atau container terpisah. Jangan menyalin folder
.hermes-runtime/ ke Git, sinkronisasi publik, atau backup yang tidak aman.
Hak akses Windows mengikuti ACL folder induk.

Launcher memeriksa path yang dilaporkan CLI. Wrapper portable yang mengubah
perilaku khusus saat gateway berjalan perlu diperiksa sendiri. Jika check
gagal, jangan lanjutkan gateway. Gunakan executable yang menghormati
HERMES_HOME atau sesuaikan wrapper portable secara terpisah.

## Kompatibilitas

Launcher diuji dengan Hermes 0.19.0 dalam lingkungan uji eksperimental Python
3.14. Versi tersebut membatasi dukungan resmi Python di bawah 3.14.
Launcher tidak memasang atau mengubah runtime Hermes. Lihat
[batas versi](setup.md) dan [provider](providers.md).


## Uji dua gateway nyata

Dengan Python proyek 3.14 dan interpreter Hermes 0.19.0 pada environment uji,
jalankan

    python scripts/hermes_gateway_smoke.py --hermes-python PATH_TO_HERMES_PYTHON

Pengujian memulai dua proses gateway Hermes pada home sementara yang berbeda,
memeriksa PID dan state masing-masing, serta memastikan home default simulasi
tidak berubah. Proses dihentikan saat pengujian selesai. Tidak ada token bot,
platform pesan atau inferensi provider yang diuji.

Hook audit Python menolak koneksi socket, DNS eksternal dan proses anak dalam
gateway uji. Hook ini membantu membatasi pengujian dan tidak menggantikan
sandbox OS. Uji CI berjalan pada Linux. Konflik token bot nyata dan listener
produksi tetap perlu diperiksa pada konfigurasi masing-masing.

Untuk gateway latar belakang yang dapat dihentikan dari terminal lain, gunakan
[CLI Studio](studio-cli.md). Perintah gateway run lama tetap berjalan di foreground.
