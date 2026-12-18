# Fondasi M1

## Modul

- engine.validation.schema memuat schema lokal tanpa mengambil referensi jaringan.
- engine.validation.semantics memeriksa timeline, accent, referensi payoff dan status audit.
- engine.validation.paths membatasi path artefak ke root yang dipilih.
- engine.state.store menyimpan riwayat revisi dan menandai hasil hilir yang kedaluwarsa.
- engine.environment memeriksa runtime dan menyiapkan virtual environment secara opsional.

Scene merupakan objek bersarang tanpa envelope proyek. Artefak lain memakai schema_version, project_id, dan revision. Validasi satu artefak belum membuktikan bahwa semua evidence ID ada atau bahwa aset benar-benar tersedia. Pemeriksaan referensi evidence lintas artefak tersedia melalui opsi --evidence. Pemeriksaan hasil media menggunakan [audit render](../modules/render-audit.md).

## State

ProjectStore menerima root proyek dan ID aman. save memerlukan expected_revision untuk mencegah penimpaan. Input merujuk revisi aktif yang tidak stale. Perubahan input menginvalidasi turunan. Riwayat disimpan dalam state.json dengan penulisan atomik.

Lock bersifat lokal dan gagal cepat bila ada penulis lain. Jika proses berhenti mendadak, periksa bahwa tidak ada penulis aktif sebelum menghapus .state.lock secara manual. State saat ini menyimpan payload di JSON dan ditujukan untuk artefak teks berukuran kecil.

## Batas pemeriksaan

Validator memeriksa struktur dan sebagian aturan lintas field. Kebenaran klaim, keberadaan file media, sinkronisasi audio dan kualitas visual memerlukan pemeriksaan produksi terpisah.

Untuk memeriksa referensi lintas artefak, gunakan opsi --evidence dengan satu atau beberapa file evidence JSON saat memvalidasi script. Pemeriksaan memastikan ID unik dan berasal dari proyek yang sama. Tanpa opsi ini, keberadaan evidence eksternal belum diperiksa.
