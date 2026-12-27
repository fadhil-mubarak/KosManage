
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from backend.data_access.repository import Base


class Kamar(Base):
    __tablename__ = "kamar"

    id = Column(Integer, primary_key=True, index=True)
    nomor_kamar = Column(String(20), unique=True, nullable=False)
    harga = Column(Float, nullable=False)
    status = Column(String(20), default="Tersedia")


class Penghuni(Base):
    __tablename__ = "penghuni"

    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(100), nullable=False)
    no_hp = Column(String(20))
    id_kamar = Column(Integer, ForeignKey("kamar.id"))


class Pembayaran(Base):
    __tablename__ = "pembayaran"

    id = Column(Integer, primary_key=True, index=True)
    id_penghuni = Column(Integer, ForeignKey("penghuni.id"))
    jumlah = Column(Float, nullable=False)
    tanggal = Column(String(30), nullable=False)
    status = Column(String(20), default="Belum Lunas")


class Keluhan(Base):
    __tablename__ = "keluhan"

    id = Column(Integer, primary_key=True, index=True)
    id_penghuni = Column(Integer, ForeignKey("penghuni.id"))
    isi_keluhan = Column(String(500), nullable=False)
    tanggal = Column(String(30), nullable=False)
    status = Column(String(30), default="Belum Diproses")
    token = Column(String(36), nullable=True, unique=True)
