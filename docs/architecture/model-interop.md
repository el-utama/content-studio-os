# Integrasi model independen

Skill Hermes tetap menjadi sumber instruksi. Model lain dapat memakai instruksi
yang sama melalui prompt portabel, termasuk model tanpa tool calling. Hasil
berbentuk JSON untuk diperiksa oleh host. Kemampuan ini tidak menjamin semua
model mengikuti instruksi dengan benar atau semua aplikasi dapat memasang plugin.

## Tiga cara penggunaan

| Kemampuan host | Jalur |
| --- | --- |
| Hermes dengan skill dan tool | Gunakan skill Hermes dan konfigurasi di panduan Hermes. |
| Agent dengan tool calling | Muat definisi dari tool_host, lalu hubungkan panggilan ke host lokal. |
| Chat teks saja | Siapkan prompt, salin ke model, simpan respons JSON, lalu validasi lokal. |

Model teks dapat membuat draf. Riset aktual, pembacaan file tambahan, render,
dan publikasi memerlukan host dengan akses yang sesuai. Jika tugas memerlukan
akses yang tidak tersedia, respons harus berstatus blocked dengan alasan.
Validasi struktur tidak membuktikan fakta, mutu editorial, hak aset, atau
kualitas visual. Pemeriksaan manusia dan audit hasil tetap diperlukan.

## Jalur chat teks

Dari root repo dengan Python 3.14 dan dependensi requirements.lock terpasang

    python scripts/portable.py catalog
    python scripts/portable.py prepare --skill hook-lab --input examples/portable/hook-request.json

Salin seluruh output ke model. Simpan JSON jawaban tanpa pagar Markdown sebagai
projects/hook-response.json. Buat folder projects bila belum ada.

    python scripts/portable.py validate --skill hook-lab --response projects/hook-response.json
    python scripts/portable.py extract --skill hook-lab --response projects/hook-response.json

Gunakan contoh examples/portable/hook-response.json untuk menguji tanpa model.
Tambahkan --reference docs/editorial/guide.md pada prepare jika konteks
dibutuhkan. Opsi dapat diulang. Hanya file teks dalam repo yang dipilih secara
eksplisit yang disertakan. Periksa isi prompt sebelum mengirim ke layanan luar.

Kontrak default untuk hook-lab adalah hooks, audience-brief adalah brief, dan
script-studio adalah script. Skill lain memakai text untuk draf naratif.
Pilih kontrak lain dengan --contract pada prepare, validate, dan extract secara
konsisten. Kontrak brief, evidence, scene, script, production dan audit memakai
schema repo. Gunakan --artifact-root saat validasi path artefak memerlukan root
lain. Extract mengembalikan payload valid. Exit 2 berarti respons valid tetapi
blocked, sedangkan exit 1 berarti input tidak valid atau terjadi kesalahan.

## Kontrak respons

Respons memuat protocol 1.0, skill, contract, status, payload dan blockers.
Status draft membutuhkan payload yang sesuai schema dan blockers kosong. Status
blocked membutuhkan payload null dan setidaknya satu alasan. Draf audit hanya
boleh DRAFT atau BLOCKED. Draf produksi tidak boleh mengklaim file atau versi
tool hasil eksekusi. Pemeriksaan semantik tambahan diterapkan oleh validator.

## Host dengan tool calling

    python scripts/tool_host.py definitions

Output berupa nama, deskripsi dan JSON Schema parameters. Sesuaikan bentuk
pembungkusnya dengan API model yang digunakan. Host menerima satu objek JSON
melalui stdin, misalnya

    {"name":"route","arguments":{"mode":"quick"}}

Jalankan objek tersebut melalui python scripts/tool_host.py call. Host perlu
mengirim stdout, stderr dan exit_code kembali ke model. Panggilan hanya menuju
daftar yang diizinkan di config/portable-tools.json. Tidak ada eksekusi shell
atau publikasi. Tool penulisan memerlukan flag --allow-write dari host setelah
otorisasi pengguna. Input file harus berupa JSON di repo dan tujuan penulisan
berada di projects/. Runtime dan dependensi produksi tetap diperlukan.

Adapter provider dan autentikasi berada di host. Kontrak ini tidak bergantung
pada Nous, NVIDIA, Hermes, atau API tertentu. Model yang tidak mendukung tool
calling dapat memakai jalur chat teks. Model yang tidak mampu menghasilkan JSON
valid memerlukan koreksi manual atau percobaan ulang terbatas.

## Video dan Canva

Video tetap memakai HyperFrames secara default. Tool build_video membuat source
setelah dependensi renderer terpasang. Render dan audit mengikuti panduan
produksi media. Canva tetap membutuhkan permintaan eksplisit dan akses yang
sesuai. Model tidak boleh mengaku telah menghasilkan atau memeriksa media
hanya berdasarkan draf teks.
