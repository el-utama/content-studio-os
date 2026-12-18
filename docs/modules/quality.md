# Kualitas

## Modul
- editorial-audit memeriksa klaim, hook, payoff, CTA dan bahasa.
- engine/design memeriksa kontras dan batas layout. Review visual memakai hasil render.
- render-auditor dan engine/quality memeriksa metadata, frame setiap scene dan audio bila ada.
- revision-coordinator mengarahkan perbaikan dan invalidasi review.
- publishing-readiness menggabungkan bukti untuk revisi artefak yang tepat.
- performance-audit menganalisis data aktual dan merancang eksperimen.

## Kontrak
Audit mencatat scope, revision, issue, severity, owner, fix dan unverified. Skor editorial merupakan penilaian, bukan metrik performa. Rasio membutuhkan penyebut yang sah.

## Penerimaan
Hard blocker mencegah READY. Review teks tidak membuktikan visual. Jika frame tidak dapat diperiksa, tandai belum terverifikasi. Eksperimen menyebut baseline, variabel dan KPI.

## Asal
quality-gate dan performance-audit dari SosMed Hook, publishing-readiness dari Editorial Carousel Studio. Pemeriksaan visual dan render dipisah agar dapat diuji.
