
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.data_access.repository import Base
from backend.data_access import models
from backend.presentation.routes import (
    proses_tambah_kamar,
    proses_isi_kamar
)

# Database sementara khusus pengujian
engine = create_engine("sqlite:///:memory:")
TestingSession = sessionmaker(bind=engine)

Base.metadata.create_all(bind=engine)
db = TestingSession()

print("=== PENGUJIAN MATERI 5 KOSMANAGE ===")

# 1. Menambahkan kamar valid
hasil = proses_tambah_kamar(db, "A01", 500000)
print("1. Tambah kamar valid:", hasil)

# 2. Menambahkan kamar dengan nama terlalu pendek
hasil = proses_tambah_kamar(db, "A", 500000)
print("2. Nama kamar tidak valid:", hasil)

# 3. Mengisi kamar yang tersedia
hasil = proses_isi_kamar(db, 1)
print("3. Mengisi kamar tersedia:", hasil)

# 4. Mengisi kamar yang sudah terisi
hasil = proses_isi_kamar(db, 1)
print("4. Mengisi kamar yang sudah terisi:", hasil)

db.close()
