# Diagram alur Content Studio OS

Diagram menggambarkan alur yang direncanakan. Router menghasilkan rencana,
sedangkan host atau Hermes menjalankan tahap dengan akses yang tersedia.

## Produksi konten

```mermaid
flowchart TD
    A["Brief dan tujuan"] --> B{"Perlu riset?"}
    B -->|Ya| C["Riset dan verifikasi sumber"]
    B -->|Tidak| D["Strategi dan hook"]
    C --> D
    D --> E["Skrip atau carousel"]
    E --> F{"Review editorial lulus?"}
    F -->|Tidak| E
    F -->|Ya| G{"Format"}
    G -->|Teks| H["Hasil draf"]
    G -->|Carousel| I["Produksi visual"]
    G -->|Video| J["HyperFrames"]
    I --> K["Audit hasil"]
    J --> K
    K --> L{"Bukti lengkap?"}
    L -->|Ya| M["Hasil untuk review pengguna"]
    L -->|Tidak| N["Revisi atau catat blocker"]
```

Canva digunakan hanya atas permintaan eksplisit dan dengan akses yang sesuai.
Permintaan kecil dapat berhenti pada tahap yang diminta. Diagram tidak menjanjikan
publikasi otomatis.

## Revisi

```mermaid
flowchart TD
    A["Temuan dan revisi artefak"] --> B["Tentukan tahap pemilik"]
    B --> C["Tandai hasil hilir kedaluwarsa"]
    C --> D{"Batas dua perbaikan tercapai?"}
    D -->|Tidak| E["Perbaiki dan periksa ulang"]
    E --> F{"Temuan selesai?"}
    F -->|Tidak| D
    F -->|Ya| G["Simpan bukti dan revisi"]
    D -->|Ya| H["Laporkan blocker"]
```

## Pengembangan

```mermaid
flowchart TD
    A["Baca tracker dan checkpoint"] --> B["Periksa Git dan worktree"]
    B --> C["Pilih tugas siap"]
    C --> D["Buat worktree bila diperlukan"]
    D --> E["Ubah modul dan tes"]
    E --> F{"Verifikasi lulus?"}
    F -->|Tidak| E
    F -->|Ya| G["Catat bukti dan checkpoint"]
    G --> H["Review dan integrasi"]
```

Panduan operasional tersedia di [Git worktree](../development/worktrees.md).
