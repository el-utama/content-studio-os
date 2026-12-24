# 013 Peluncur desktop Windows

Status: accepted

Paket Windows dibangun di runner Windows menggunakan PyInstaller. Peluncur
windowed mencari Python 3.14 dan membuka panel lokal dari folder sumber.
Engine tetap berupa modul Python di repo. Paket menyertakan sumber dari commit
Git yang diverifikasi serta hash peluncur. Paket tidak menyertakan kredensial,
runtime Hermes, atau environment virtual.

Proses panel menyembunyikan jendela konsol anak. Shortcut Desktop dibuat
atas tindakan pengguna dan tidak menimpa shortcut yang sudah ada. Instalasi
dependensi tetap melalui tombol setup. Home gateway tetap terpisah per folder.

CI Windows menguji ekstraksi, pembukaan panel, dan pembuatan shortcut pada
folder sementara. Runner Windows Server tidak menggantikan pengujian perangkat
Windows 11. Penandatanganan kode belum tersedia.
