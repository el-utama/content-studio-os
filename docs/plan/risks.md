# Risiko dan mitigasi

| Risiko | Mitigasi | Bukti |
| --- | --- | --- |
| Perubahan CLI HyperFrames | Adapter terisolasi dan pin versi | Smoke test versi tercatat |
| Hermes tidak menemukan skill | Uji external_dirs dan konflik nama | Hasil skills list |
| Feed platform terbatas | Bukti parsial dan sumber bertanggal | Fixture akses terbatas |
| Render berbeda antar OS | Font berlisensi, lockfile, matriks OS | Laporan render tiap OS |
| Kualitas visual lolos palsu | Review frame dan audio artefak final | Laporan per scene |
| Secret masuk repo publik | .gitignore, contoh env, pemeriksaan secret | Review dan tes |
| Skill membesar | Referensi per topik dan kontrak kecil | Review batas modul |
| Biaya layanan | Tidak memanggil layanan berbayar tanpa otorisasi sesuai konteks | Catatan konfigurasi |
