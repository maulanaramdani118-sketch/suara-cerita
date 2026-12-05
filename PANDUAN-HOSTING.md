# Suara Cerita — Website siap deploy

Website responsif untuk HP dan komputer. Backend Flask menghasilkan MP3 menggunakan Edge TTS.

## Agar bisa dibuka lewat internet
Website perlu di-hosting. Paket ini sudah disiapkan untuk Render.

1. Unduh dan ekstrak ZIP.
2. Upload seluruh isi folder ke repository GitHub baru.
3. Buka https://render.com melalui browser, buat akun, lalu pilih **New > Web Service**.
4. Hubungkan repository GitHub tadi.
5. Render membaca `render.yaml` atau isi pengaturan:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
6. Tekan **Deploy**. Setelah selesai, Render memberikan alamat website `https://...onrender.com`.
7. Buka alamat itu dari HP.

Catatan:
- Saya menyiapkan source code dan konfigurasi deploy, tetapi tidak bisa menerbitkan ke akun hosting milikmu tanpa akses dan persetujuan akun.
- Paket gratis hosting dapat tidur saat tidak digunakan dan perlu beberapa saat untuk aktif kembali.
- Pembuatan suara memerlukan internet dan layanan Edge TTS.
- Suara pria/perempuan Bahasa Indonesia tersedia; gaya santai/tegas/ceria dibuat dengan pengaturan pitch dan kecepatan.
