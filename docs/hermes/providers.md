# Pilihan provider Hermes

Contoh konfigurasi tersedia di config/hermes-providers.example.yaml.
Model utama menggunakan Nous Portal dengan ID openai/gpt-5.6-luna.
Fallback contoh menggunakan NVIDIA NIM dengan ID
nvidia/nemotron-3-super-120b-a12b. Periksa ketersediaan dan hak akses akun.

Jika memakai launcher terisolasi, jalankan pemilihan model melalui
python scripts/hermes_local.py model. Lihat [isolasi](isolation.md).

## Setup

1. Jalankan hermes model untuk masuk ke Nous Portal dan memilih model yang
   tersedia. OAuth dikelola Hermes.
2. Siapkan NVIDIA_API_KEY di environment atau penyimpanan kredensial lokal
   Hermes sesuai panduan NVIDIA. Jangan menyimpan key di repo.
3. Gabungkan bagian model dan fallback_providers dari contoh ke config.yaml
   profil Hermes. Pertahankan pengaturan skills dan konfigurasi lain.
   Hapus base_url atau api_key lama pada bagian model jika mengarah ke
   provider lain. Periksa fallback lama agar tidak ada rute tambahan.
4. Periksa konfigurasi dengan hermes fallback list. Jalankan uji model setelah
   kedua akun siap dan pengiriman prompt ke kedua layanan disetujui.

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
