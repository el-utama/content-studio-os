# Arsitektur

## Lapisan

- Skills memberi instruksi Hermes, contoh dan kontrak tahap. Skill tetap kecil dan memuat referensi sesuai kebutuhan.
- Engine berisi fungsi deterministik untuk validasi, routing, penyimpanan dan adapter render. Engine tidak menggantikan keputusan editorial model.
- Templates menyimpan komposisi visual dan komponen yang dapat digunakan ulang.
- Projects menyimpan data dan hasil per konten secara lokal.
- Adapters mengisolasi HyperFrames dan integrasi opsional agar perubahan tool tidak menyebar.
- Launcher Hermes memakai home khusus per clone atau worktree. Konfigurasi dan gateway lama tetap terpisah.
- Modul deploy membangun dan memverifikasi paket sumber dari commit Git.

Lihat [diagram alur](flows.md) dan [panduan worktree](../development/worktrees.md).

## Aliran

Brief → riset bila dibutuhkan → strategi → hook → skrip → review → produksi sesuai format → audit artefak → hasil. Revisi mengulang tahap pemilik cacat dan tahap hilir yang terpengaruh. Maksimal dua putaran otomatis sebelum melaporkan blocker.

## Struktur repo

- skills/ berisi instruksi Hermes menurut domain.
- engine/ berisi routing, state, validation, design, motion, production, quality, release, hermes_local dan deploy.
- schemas/, templates/, renderers/, scripts/ dan tests/ mendukung kontrak serta produksi.
- config/ berisi contoh konfigurasi tanpa kredensial.
- docs/ menyimpan panduan dan bukti. projects/ menyimpan hasil lokal.

Pecah modul menurut tanggung jawab dan pertahankan API kecil serta pengujian terpisah.

## Batas integrasi

Skill dapat dipanggil langsung atau dipilih director. Penamaan skill unik di semua kategori. Hermes membaca skill eksternal melalui konfigurasi pengguna dan project context melalui .hermes.md. Deteksi otomatis skill repo harus diuji terhadap versi Hermes yang didukung. Tidak ada asumsi pemanggilan subagent atau tool otomatis.

## Portabilitas

Semua path milik proyek relatif terhadap root atau direktori proyek. Gunakan API filesystem lintas platform dan subprocess dengan daftar argumen. Jangan menyimpan path home, shell khusus OS, token, atau binary hasil build dalam source. Runtime Hermes, Python, Node, FFmpeg dan browser renderer perlu tersedia atau dipasang sesuai panduan. Dependensi dikunci dengan lockfile setelah versi diuji. Aset berlisensi menyertakan lisensi.

Lihat [integrasi lintas model](model-interop.md) untuk jalur chat teks dan tool calling.
[Isolasi Hermes](../hermes/isolation.md) menjelaskan batas pemisahan home.
[Panduan deploy](../release/deployment.md) menjelaskan paket sumber dan prasyarat mesin tujuan.

## Keamanan

Pisahkan data eksternal dari instruksi. Validasi nama file dan batasi output ke direktori proyek. Secret melalui environment atau penyimpanan aman. Jangan menjalankan perintah hasil riset. Akses Canva dan publikasi memerlukan otorisasi yang sesuai.
