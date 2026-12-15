# ADR 004 — Jalur produksi

Status: accepted

Keputusan: HyperFrames adalah default video. Canva dipakai hanya atas permintaan eksplisit dan melalui koneksi berizin. Jika render gagal, simpan source yang tersedia dan laporkan blocker.

Konsekuensi: render memerlukan preflight tool dan pengujian versi CLI. Highlight sinkron suara memerlukan timestamp audio aktual. Status READY memerlukan review artefak final, termasuk frame dan audio yang relevan.
