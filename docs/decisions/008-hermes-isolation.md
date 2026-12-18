# ADR 008 — Home Hermes per clone

Status: accepted

Launcher repo memilih HERMES_HOME di .hermes-runtime/ yang diabaikan Git.
Konfigurasi awal memakai direktori skill relatif. Launcher menyaring variabel
lingkungan warisan dan memeriksa path konfigurasi yang dilaporkan Hermes.

Gateway berjalan di foreground dengan pemeriksaan port yang dinyatakan
pengguna. Token bot dan port tetap perlu dikonfigurasi secara terpisah.
Pemisahan home membantu mencegah konflik state. Batas keamanan OS tetap
memerlukan akun atau container terpisah.
