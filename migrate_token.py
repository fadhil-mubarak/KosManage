
import sqlite3

DATABASE = "kosmanage.db"

conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

# Periksa kolom pada tabel keluhan
cursor.execute("PRAGMA table_info(keluhan)")
columns = [column[1] for column in cursor.fetchall()]

# Tambahkan kolom token jika belum tersedia
if "token" not in columns:
    cursor.execute(
        "ALTER TABLE keluhan ADD COLUMN token VARCHAR(36)"
    )
    print("Kolom token berhasil ditambahkan.")
else:
    print("Kolom token sudah tersedia.")

# Buat indeks unik untuk token
cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS
    idx_keluhan_token
    ON keluhan(token)
""")

conn.commit()
conn.close()

print("Migrasi database selesai.")
