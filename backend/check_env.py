
import os
from dotenv import load_dotenv

# Membaca konfigurasi dari file .env
load_dotenv()

# Mengambil nilai SECRET_TOKEN
secret_token = os.getenv("SECRET_TOKEN")

# Memeriksa apakah token tersedia tanpa menampilkan nilainya
if secret_token:
    print("SECRET_TOKEN berhasil dibaca.")
else:
    print("SECRET_TOKEN belum ditemukan.")
