Wicraft MCP | status_wicraft | hanya baca
Untuk VPS Linux pribadi dengan Docker Compose. Gunakan direktori privat.
1. Ekstrak paket. Jalankan umask 077 lalu cp .env.example .env
2. Gunakan nano .env di VPS untuk mengisi ALSTORE_SERVER_ID (8 karakter ID server) dan ALSTORE_API_KEY. Jangan unggah .env.
3. Jalankan docker compose up -d --build lalu docker compose logs --tail=20
4. Layanan hanya mendengarkan http://127.0.0.1:8765/mcp di VPS.
   Jangan membuka port 8765 ke internet. Proses lokal bisa membaca status.
5. Di ChatGPT web pilih Plugin > + > Add custom MCP server > Tunnel jika tersedia.
   Ikuti petunjuk Secure MCP Tunnel pada akun untuk menjalankan klien di VPS
   dengan tujuan lokal di langkah 4. Simpan kredensial tunnel secara privat.
   Jika Tunnel tidak tersedia, jangan buka port. Diperlukan gateway HTTPS dengan autentikasi.
6. Buat dan instal plugin pribadi Wicraft. Uji dengan "Gunakan status_wicraft".
   Jika 403, cek izin dan IP keluar VPS di panel. Hentikan dengan docker compose down.
Uji pengembang sebelum menjalankan layanan: pip install -r requirements.txt
python test_wicraft.py lalu python test_http.py (port 8765 harus kosong).
