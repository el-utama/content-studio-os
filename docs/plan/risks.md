# Risiko dan mitigasi

| Risiko | Mitigasi | Bukti |
| --- | --- | --- |
| Perubahan CLI HyperFrames | Adapter terisolasi dan pin versi | Smoke test versi tercatat |
| Hermes tidak menemukan skill | Uji external_dirs dan konflik nama | Hasil skills list |
| Feed platform terbatas | Bukti parsial dan sumber bertanggal | Fixture akses terbatas |
| Render berbeda antar OS | Font berlisensi, lockfile, matriks OS | Laporan render tiap OS |
| Kualitas visual lolos palsu | Review frame dan audio artefak final | Laporan per scene |
| Secret masuk repo publik | .gitignore, filter path paket, review isi sumber | Review dan tes |
| Skill membesar | Referensi per topik dan kontrak kecil | Review batas modul |
| Biaya layanan | Tidak memanggil layanan berbayar tanpa otorisasi sesuai konteks | Catatan konfigurasi |

Hermes Agent 0.19.0 membatasi Python di bawah 3.14. Proyek menggunakan 3.14
dengan uji kompatibilitas eksperimental. Lihat [ADR Python](../decisions/005-python.md).

Fallback provider dapat mengirim konteks percakapan ke layanan kedua.
Periksa akses dan biaya sebelum mengaktifkan [konfigurasi provider](../hermes/providers.md).

Filter path paket tidak memeriksa seluruh isi file untuk rahasia. Tinjau sumber sebelum commit. Batas isolasi gateway dijelaskan di [panduan Hermes](../hermes/isolation.md).
