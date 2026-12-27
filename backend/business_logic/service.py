
from backend.data_access import repository
from backend.business_logic.exceptions import (
    InvalidRoomError,
    InvalidStockError
)


def tambah_kamar(db, nomor_kamar, harga):
    # Validasi aturan bisnis
    if not nomor_kamar or len(nomor_kamar.strip()) < 3:
        raise InvalidRoomError(
            "Nomor kamar minimal harus 3 karakter."
        )

    if harga <= 0:
        raise InvalidRoomError(
            "Harga kamar harus lebih dari 0."
        )

    # Memanggil Data Access untuk menyimpan data
    kamar = repository.simpan_kamar(
        db,
        nomor_kamar.strip(),
        harga
    )

    return kamar


def isi_kamar(db, id_kamar):
    # Memanggil Data Access untuk mencari kamar
    kamar = repository.cari_kamar_berdasarkan_id(
        db,
        id_kamar
    )

    if kamar is None:
        raise InvalidRoomError("Kamar tidak ditemukan.")

    if kamar.status != "Tersedia":
        raise InvalidStockError(
            "Kamar tidak tersedia atau sudah terisi."
        )

    # Memanggil Data Access untuk memperbarui status
    kamar = repository.perbarui_status_kamar(
        db,
        kamar,
        "Terisi"
    )

    return kamar
