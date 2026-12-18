# Kontrak data

Schema JSON berversi tersedia di schemas/ dengan fixture valid dan invalid. Brief, Evidence, Script, Production dan Audit memakai schema_version, project_id dan revision. Scene adalah objek bersarang. Strategy disimpan sebagai payload state. Perubahan breaking memerlukan migrasi dan pengujian.

| Artefak | Field utama |
| --- | --- |
| Brief | topic, audience, stance, goal, platforms, languages, format, constraints, duration_seconds nullable |
| Evidence | id, url, published_at nullable, checked_at, region, platform, observation, metrics nullable, limitations |
| Strategy | content_id, angle, core_message, payoff, evidence_ids, objective, cta_intent |
| Script | content_id, language, scenes, claim_evidence_map, hook, payoff_scene |
| Scene | id, role, headline, accents, body, narration nullable, start/end nullable, visual, motion, asset_ids |
| Production | route, tool_version, source_path, output_path nullable, asset_rights, blockers |
| Audit | artifact_revision, scope, status, issues, unverified, checked_at |

## Aturan

ID stabil dalam proyek. Path artefak relatif terhadap direktori proyek. Tanggal menggunakan ISO 8601 dengan zona waktu ketika relevan. Gambar statis boleh tanpa durasi. Untuk video, start/end berurutan dan total sesuai durasi. Accents harus cocok dengan headline. Klaim faktual terhubung ke sumber atau ditandai belum terverifikasi.

## Status

DRAFT, REVIEWED, NEEDS_REVISION, BLOCKED, READY. READY berlaku hanya untuk scope dan revisi artefak yang benar-benar diperiksa. Perubahan input menginvalidasi review hilir yang terdampak. Status tahap disimpan bersama input revision dan output revision.

## Handoff

Director meneruskan referensi artefak dan ringkasan, bukan seluruh riwayat. Modul menerima input minimum, menghasilkan artefak atau laporan blocker. Retry dibatasi dua kali untuk cacat yang sama. Modul tidak mengarang bukti saat sumber tidak tersedia.
