
from backend.business_logic.service import (
    tambah_kamar,
    isi_kamar
)
from backend.business_logic.exceptions import KosManageError


def proses_tambah_kamar(db, nomor_kamar, harga):
    try:
        kamar = tambah_kamar(db, nomor_kamar, harga)
        return {
            "berhasil": True,
            "pesan": "Kamar berhasil ditambahkan.",
            "data": kamar.nomor_kamar
        }
    except KosManageError as error:
        return {
            "berhasil": False,
            "pesan": str(error)
        }


def proses_isi_kamar(db, id_kamar):
    try:
        kamar = isi_kamar(db, id_kamar)
        return {
            "berhasil": True,
            "pesan": "Status kamar berhasil diperbarui.",
            "data": kamar.nomor_kamar
        }
    except KosManageError as error:
        return {
            "berhasil": False,
            "pesan": str(error)
        }
