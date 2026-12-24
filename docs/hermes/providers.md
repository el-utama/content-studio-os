# Pilihan provider Hermes

Contoh konfigurasi tersedia di config/hermes-providers.example.yaml.
Model utama contoh memakai Nous Portal dengan ID openai/gpt-5.6-luna.
Fallback contoh memakai NVIDIA NIM dengan ID
nvidia/nemotron-3-super-120b-a12b. Periksa ketersediaan dan hak akses akun.

Untuk Windows, gunakan [wizard panel](windows-readiness.md).

## Setup terisolasi

Ikuti [panduan isolasi](isolation.md) dari root repo terlebih dahulu.

    python scripts/hermes_local.py init
    python scripts/hermes_local.py check
    python scripts/hermes_local.py model

Pilih Nous dan login melalui alur Hermes. Jika model contoh tersedia, pilih
model tersebut. Launcher mengarahkan konfigurasi ke .hermes-runtime/.

Untuk fallback, simpan NVIDIA_API_KEY pada penyimpanan kredensial lokal
Hermes khusus ini, misalnya .hermes-runtime/.env. Jangan menaruh key di
config contoh atau Git. Launcher menyaring variabel provider dari terminal.

Gabungkan bagian model dan fallback_providers dari contoh ke
.hermes-runtime/config.yaml menggunakan editor lokal. Pertahankan bagian
skills dan pengaturan yang sudah ada. File awal berbentuk JSON yang juga
valid sebagai YAML. Gunakan satu format dokumen yang valid saat mengedit.
Hapus rute fallback lama yang tidak diinginkan dari konfigurasi khusus ini.

Periksa konfigurasi sebelum menjalankan pengujian melalui
python scripts/hermes_local.py chat.

Fallback dapat mengirim konteks percakapan ke NVIDIA ketika provider utama
mengalami kegagalan yang memicu failover. Kedua layanan dapat mengenakan biaya.
Kualitas hasil dan dukungan tool perlu diperiksa pada masing-masing model.
Failover tidak otomatis menilai kualitas tulisan.

## Referensi

- [Panduan provider Hermes](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/integrations/providers.md)
- [Runtime fallback Hermes](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/developer-guide/provider-runtime.md)
- [NVIDIA Nemotron 3 Super](https://build.nvidia.com/nvidia/nemotron-3-super-120b-a12b)

Konfigurasi contoh diuji secara offline terhadap pembaca fallback Hermes
0.19.0. Autentikasi, entitlement dan inferensi langsung belum diuji.
