# Roadmap

Urutan di bawah mengikuti dependensi tasks.json. Setiap milestone selesai setelah bukti penerimaan tersedia.

| Milestone | Hasil | Gerbang |
| --- | --- | --- |
| M0 | Rencana dan ADR | Dokumen serta tracker dapat ditelusuri |
| M1 | Fondasi Hermes dan kontrak | Skill ditemukan, schema dan validator lulus |
| M2 | Riset dan penulisan | Quick, radar, full dan revisi lolos fixture |
| M3 | Produksi | Template dan adapter menghasilkan source serta render nyata |
| M4 | Audit dan portabilitas | Audit artefak final dan matriks OS terdokumentasi |
| M5 | Rilis V1 | Panduan instalasi diuji dan semua blocker ditutup |
| M6 | Integrasi lintas model | Kontrak prompt dan host diuji dengan fixture |
| M7 | Kontrol pengembangan | Diagram, worktree dan checkpoint memiliki panduan serta tes |
| M8 | Isolasi Hermes | Launcher memverifikasi home dan membatasi gateway |
| M9 | Bukti rilis dan uji gateway | Gerbang memeriksa artefak per run dan dua gateway diuji terkontrol |
| M10 | Paket deploy | Paket commit diverifikasi dan instalasi bersih diuji |
| M11 | CLI Studio | Start, status dan stop gateway terkelola diuji |
| M12 | Panel lokal | Tombol, akses lokal dan launcher visual diuji |
| M13 | Desktop Windows | Paket EXE, ekstraksi dan peluncuran diuji di CI Windows |
| M14 | Kesiapan Hermes Windows | Dua gateway native diuji; validasi provider menunggu pemilik |

M3 membutuhkan runtime render. Bila tidak tersedia, tandai blocked dengan bukti dan lanjutkan pekerjaan independen. Dashboard, penjadwalan otomatis dan model offline berada di luar V1.

## Status

M0 sampai M4 selesai berdasarkan tracker dan bukti CI. M5 masih blocked
menunggu validasi model nyata dan review hasil. Kandidat saat ini 1.0.0rc1.
M6 dan M7 menambah integrasi model serta kontrol pengembangan. Lihat [bukti M7](../evidence/m7.md).
Lihat [bukti M5](../evidence/m5.md) dan [gerbang rilis](../release/v1.md).

M8 dan M9 mencatat pengujian isolasi serta pemeriksaan bukti. M5 tetap menunggu
uji model nyata dan review hasil. Lihat [bukti M9](../evidence/m9.md).

M10 menyiapkan paket kandidat lokal. Lihat [panduan deploy](../release/deployment.md).

M11 mencakup [CLI Studio](../hermes/studio-cli.md) dan supervisor per repo.

M12 menyediakan [panel lokal](../hermes/panel.md) untuk penggunaan harian.

M13 menambahkan [paket desktop Windows](../hermes/windows-11.md). Verifikasi Windows 11 fisik dicatat terpisah.

M14 menyediakan [wizard Windows](../hermes/windows-readiness.md). Lihat [bukti M14](../evidence/m14.md).
