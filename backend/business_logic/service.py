
from backend.data_access.models import Kamar
from backend.business_logic.exceptions import (
    InvalidRoomError,
    InvalidStockError
)


def tambah_kamar(db, nomor_kamar, harga):
    # Validasi nama atau nomor kamar
    if not nomor_kamar or len(nomor_kamar.strip()) < 3:
        raise InvalidRoomError(
            "Nomor kamar minimal harus 3 karakter."
        )

    if harga <= 0:
        raise InvalidRoomError(
            "Harga kamar harus lebih dari 0."
        )

    kamar = Kamar(
        nomor_kamar=nomor_kamar,
        harga=harga,
        status="Tersedia"
    )

    db.add(kamar)
    db.commit()
    db.refresh(kamar)

    return kamar


def isi_kamar(db, id_kamar):
    kamar = db.query(Kamar).filter(
        Kamar.id == id_kamar
    ).first()

    if kamar is None:
        raise InvalidRoomError("Kamar tidak ditemukan.")

    if kamar.status != "Tersedia":
        raise InvalidStockError(
            "Kamar tidak tersedia atau sudah terisi."
        )

    kamar.status = "Terisi"
    db.commit()
    db.refresh(kamar)

    return kamar
