# ADR 002 — Batas modul

Status: accepted

Keputusan: pisahkan skill editorial, engine deterministik, adapter, template dan data proyek. Gunakan kontrak data berversi serta ID stabil. Satu modul memiliki satu tanggung jawab utama dan tes lokal.

Konsekuensi: jumlah file bertambah. Director memuat referensi sesuai kebutuhan. Ukuran file menjadi indikator review, bukan batas mutlak. Hindari abstraksi sebelum ada kebutuhan nyata.
