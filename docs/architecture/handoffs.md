# Handoff workflow

Director memilih mode dan membaca hasil router. Hermes menjalankan tahap melalui
skill yang tersedia. scripts/route.py hanya menghasilkan rencana.

## Paket tahap

- Brief memakai schemas/brief.schema.json. Asumsi audiens, bahasa, platform,
  tujuan dan format dicatat. Untuk permintaan sederhana cukup field relevan
  dalam konteks percakapan.
- Research record memuat id, url, published_at, checked_at, region, platform,
  source_type, source_family, observation, metrics dan limitations.
  source_type bernilai organic, paid atau external. source_family mengelompokkan
  sumber asli dan repost. Konversi record ke evidence schema sebelum disimpan.
- Strategy memuat content_id, angle, audience, objective, payoff, evidence_ids
  dan hypothesis. Simpan sebagai payload state berversi.
- Script memakai schemas/script.schema.json. Scene ID dan evidence ID stabil.
  Validasi dengan scripts/validate.py dan opsi --evidence bila tersedia.
- Review memakai schemas/audit.schema.json. Catat revisi artefak, scope,
  masalah, pemilik perbaikan dan bagian yang belum diperiksa.

## Revisi

Simpan input revision melalui ProjectStore. Perubahan input menandai turunannya
stale. Jalankan ulang tahap terdampak maksimal dua kali per masalah, lalu
laporkan blocker. Review editorial tidak membuktikan kualitas render.

## Produksi dan review

Gunakan [panduan media](../modules/media-production.md) untuk source carousel
dan video. [Audit render](../modules/render-audit.md) mengikat review pada
hash skrip dan video. Perubahan render membatalkan review visual dan audio.
Canva memerlukan permintaan eksplisit serta koneksi berizin.

## Hermes dan rilis

[Konfigurasi provider](../hermes/providers.md) berisi contoh Nous dan NVIDIA.
[Validasi Hermes](../hermes/live-validation.md) memisahkan tes offline dan
inferensi nyata. Status rilis mengikuti tracker dan [gerbang V1](../release/v1.md).
