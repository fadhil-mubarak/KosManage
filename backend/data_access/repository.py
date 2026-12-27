
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./kosmanage.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# DATA ACCESS: operasi database untuk Kamar

def simpan_kamar(db, nomor_kamar, harga):
    from backend.data_access.models import Kamar

    kamar = Kamar(
        nomor_kamar=nomor_kamar,
        harga=harga,
        status="Tersedia"
    )

    try:
        db.add(kamar)
        db.commit()
        db.refresh(kamar)
        return kamar
    except Exception:
        db.rollback()
        raise


def cari_kamar_berdasarkan_id(db, id_kamar):
    from backend.data_access.models import Kamar

    return db.query(Kamar).filter(
        Kamar.id == id_kamar
    ).first()


def perbarui_status_kamar(db, kamar, status_baru):
    kamar.status = status_baru

    try:
        db.commit()
        db.refresh(kamar)
        return kamar
    except Exception:
        db.rollback()
        raise
