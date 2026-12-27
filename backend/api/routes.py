
import json
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.api.schemas import KeluhanCreate
from backend.data_access.repository import get_db
from backend.data_access.models import Kamar, Penghuni, Pembayaran, Keluhan
from backend.ai_evaluator.service import get_ai_evaluation_service
from backend.retry_fallback.service import evaluasi_dengan_retry
from backend.websocket.manager import manager

router = APIRouter()


# ==================================================
# FUNGSI BANTUAN
# ==================================================

async def kirim_notifikasi(data):
    await manager.broadcast(json.dumps(data, ensure_ascii=False))


def sinkronkan_status_kamar(db: Session):
    """Status kamar mengikuti keberadaan penghuni."""
    daftar_kamar = db.query(Kamar).all()

    for kamar in daftar_kamar:
        penghuni = db.query(Penghuni).filter(
            Penghuni.id_kamar == kamar.id
        ).first()

        status_seharusnya = "Terisi" if penghuni else "Tersedia"

        if kamar.status != status_seharusnya:
            kamar.status = status_seharusnya

    db.commit()


def perbarui_status_kamar(db: Session, id_kamar: int):
    """Perbarui status satu kamar berdasarkan data penghuni."""
    kamar = db.query(Kamar).filter(Kamar.id == id_kamar).first()

    if not kamar:
        return

    penghuni = db.query(Penghuni).filter(
        Penghuni.id_kamar == id_kamar
    ).first()

    kamar.status = "Terisi" if penghuni else "Tersedia"


# ==================================================
# MANAJEMEN KAMAR
# ==================================================

@router.post("/kamar")
async def tambah_kamar(
    nomor_kamar: str,
    harga: float,
    db: Session = Depends(get_db)
):
    nomor_kamar = nomor_kamar.strip()

    if not nomor_kamar:
        raise HTTPException(400, "Nomor kamar tidak boleh kosong")

    if harga <= 0:
        raise HTTPException(400, "Harga kamar harus lebih dari nol")

    kamar_lama = db.query(Kamar).filter(
        Kamar.nomor_kamar == nomor_kamar
    ).first()

    if kamar_lama:
        raise HTTPException(400, "Nomor kamar sudah digunakan")

    kamar = Kamar(
        nomor_kamar=nomor_kamar,
        harga=harga,
        status="Tersedia"
    )

    db.add(kamar)
    db.commit()
    db.refresh(kamar)

    await kirim_notifikasi({
        "event": "kamar.baru",
        "judul": "Kamar Baru Ditambahkan",
        "aktivitas": "Admin menambahkan kamar baru",
        "nomor_kamar": kamar.nomor_kamar,
        "status": kamar.status
    })

    return {
        "message": "Kamar berhasil ditambahkan",
        "id": kamar.id,
        "nomor_kamar": kamar.nomor_kamar,
        "harga": kamar.harga,
        "status": kamar.status
    }


@router.get("/kamar")
def daftar_kamar(db: Session = Depends(get_db)):
    sinkronkan_status_kamar(db)
    return db.query(Kamar).all()


@router.put("/kamar/{kamar_id}")
async def update_kamar(
    kamar_id: int,
    nomor_kamar: str | None = None,
    harga: float | None = None,
    db: Session = Depends(get_db)
):
    kamar = db.query(Kamar).filter(
        Kamar.id == kamar_id
    ).first()

    if not kamar:
        raise HTTPException(404, "Kamar tidak ditemukan")

    if nomor_kamar is None and harga is None:
        raise HTTPException(
            400,
            "Masukkan nomor kamar atau harga yang ingin diubah"
        )

    if nomor_kamar is not None:
        nomor_kamar = nomor_kamar.strip()

        if not nomor_kamar:
            raise HTTPException(400, "Nomor kamar tidak boleh kosong")

        kamar_lama = db.query(Kamar).filter(
            Kamar.nomor_kamar == nomor_kamar,
            Kamar.id != kamar_id
        ).first()

        if kamar_lama:
            raise HTTPException(400, "Nomor kamar sudah digunakan")

        kamar.nomor_kamar = nomor_kamar

    if harga is not None:
        if harga <= 0:
            raise HTTPException(400, "Harga harus lebih dari nol")

        kamar.harga = harga

    perbarui_status_kamar(db, kamar_id)
    db.commit()
    db.refresh(kamar)

    await kirim_notifikasi({
        "event": "kamar.diperbarui",
        "judul": "Data Kamar Diperbarui",
        "aktivitas": "Admin memperbarui data kamar",
        "nomor_kamar": kamar.nomor_kamar,
        "status": kamar.status
    })

    return {
        "message": "Data kamar berhasil diperbarui",
        "id": kamar.id,
        "nomor_kamar": kamar.nomor_kamar,
        "harga": kamar.harga,
        "status": kamar.status
    }


@router.delete("/kamar/{kamar_id}")
async def hapus_kamar(
    kamar_id: int,
    db: Session = Depends(get_db)
):
    kamar = db.query(Kamar).filter(
        Kamar.id == kamar_id
    ).first()

    if not kamar:
        raise HTTPException(404, "Kamar tidak ditemukan")

    penghuni = db.query(Penghuni).filter(
        Penghuni.id_kamar == kamar_id
    ).first()

    if penghuni:
        raise HTTPException(
            409,
            "Kamar tidak dapat dihapus karena masih ditempati penghuni"
        )

    nomor_kamar = kamar.nomor_kamar
    db.delete(kamar)
    db.commit()

    await kirim_notifikasi({
        "event": "kamar.dihapus",
        "judul": "Data Kamar Dihapus",
        "aktivitas": "Admin menghapus data kamar",
        "nomor_kamar": nomor_kamar
    })

    return {
        "message": "Kamar berhasil dihapus",
        "nomor_kamar": nomor_kamar
    }


# ==================================================
# MANAJEMEN PENGHUNI
# ==================================================

@router.post("/penghuni")
async def tambah_penghuni(
    nama: str,
    no_hp: str,
    id_kamar: int,
    db: Session = Depends(get_db)
):
    nama = nama.strip()
    no_hp = no_hp.strip()

    if not nama:
        raise HTTPException(400, "Nama penghuni tidak boleh kosong")

    if not no_hp:
        raise HTTPException(400, "Nomor HP tidak boleh kosong")

    kamar = db.query(Kamar).filter(
        Kamar.id == id_kamar
    ).first()

    if not kamar:
        raise HTTPException(404, "Kamar tidak ditemukan")

    penghuni_lama = db.query(Penghuni).filter(
        Penghuni.id_kamar == id_kamar
    ).first()

    if penghuni_lama:
        raise HTTPException(400, "Kamar sudah ditempati penghuni")

    penghuni = Penghuni(
        nama=nama,
        no_hp=no_hp,
        id_kamar=id_kamar
    )

    db.add(penghuni)
    kamar.status = "Terisi"
    db.commit()
    db.refresh(penghuni)
    db.refresh(kamar)

    await kirim_notifikasi({
        "event": "penghuni.baru",
        "judul": "Penghuni Baru Terdaftar",
        "aktivitas": "Admin menambahkan penghuni baru",
        "nama_penghuni": penghuni.nama,
        "nomor_kamar": kamar.nomor_kamar
    })

    return {
        "message": "Penghuni berhasil ditambahkan",
        "id": penghuni.id,
        "nama": penghuni.nama,
        "no_hp": penghuni.no_hp,
        "id_kamar": penghuni.id_kamar,
        "status_kamar": kamar.status
    }


@router.get("/penghuni")
def daftar_penghuni(db: Session = Depends(get_db)):
    sinkronkan_status_kamar(db)
    return db.query(Penghuni).all()


@router.put("/penghuni/{penghuni_id}")
async def update_penghuni(
    penghuni_id: int,
    nama: str | None = None,
    no_hp: str | None = None,
    id_kamar: int | None = None,
    db: Session = Depends(get_db)
):
    penghuni = db.query(Penghuni).filter(
        Penghuni.id == penghuni_id
    ).first()

    if not penghuni:
        raise HTTPException(404, "Penghuni tidak ditemukan")

    if nama is None and no_hp is None and id_kamar is None:
        raise HTTPException(400, "Masukkan data yang ingin diperbarui")

    if nama is not None:
        nama = nama.strip()
        if not nama:
            raise HTTPException(400, "Nama tidak boleh kosong")
        penghuni.nama = nama

    if no_hp is not None:
        no_hp = no_hp.strip()
        if not no_hp:
            raise HTTPException(400, "Nomor HP tidak boleh kosong")
        penghuni.no_hp = no_hp

    if id_kamar is not None and id_kamar != penghuni.id_kamar:
        kamar_baru = db.query(Kamar).filter(
            Kamar.id == id_kamar
        ).first()

        if not kamar_baru:
            raise HTTPException(404, "Kamar tujuan tidak ditemukan")

        penghuni_lain = db.query(Penghuni).filter(
            Penghuni.id_kamar == id_kamar,
            Penghuni.id != penghuni_id
        ).first()

        if penghuni_lain:
            raise HTTPException(400, "Kamar tujuan sudah ditempati")

        id_kamar_lama = penghuni.id_kamar
        penghuni.id_kamar = id_kamar

        perbarui_status_kamar(db, id_kamar_lama)
        perbarui_status_kamar(db, id_kamar)

    db.commit()
    db.refresh(penghuni)

    kamar = db.query(Kamar).filter(
        Kamar.id == penghuni.id_kamar
    ).first()

    await kirim_notifikasi({
        "event": "penghuni.diperbarui",
        "judul": "Data Penghuni Diperbarui",
        "aktivitas": "Admin memperbarui data penghuni",
        "nama_penghuni": penghuni.nama,
        "nomor_kamar": kamar.nomor_kamar if kamar else None
    })

    return {
        "message": "Data penghuni berhasil diperbarui",
        "id": penghuni.id,
        "nama": penghuni.nama,
        "no_hp": penghuni.no_hp,
        "id_kamar": penghuni.id_kamar
    }


@router.delete("/penghuni/{penghuni_id}")
async def hapus_penghuni(
    penghuni_id: int,
    db: Session = Depends(get_db)
):
    penghuni = db.query(Penghuni).filter(
        Penghuni.id == penghuni_id
    ).first()

    if not penghuni:
        raise HTTPException(404, "Penghuni tidak ditemukan")

    pembayaran = db.query(Pembayaran).filter(
        Pembayaran.id_penghuni == penghuni_id
    ).first()

    if pembayaran:
        raise HTTPException(
            409,
            "Penghuni tidak dapat dihapus karena memiliki riwayat pembayaran"
        )

    keluhan = db.query(Keluhan).filter(
        Keluhan.id_penghuni == penghuni_id
    ).first()

    if keluhan:
        raise HTTPException(
            409,
            "Penghuni tidak dapat dihapus karena memiliki riwayat keluhan"
        )

    nama_penghuni = penghuni.nama
    id_kamar = penghuni.id_kamar

    db.delete(penghuni)
    perbarui_status_kamar(db, id_kamar)
    db.commit()

    kamar = db.query(Kamar).filter(
        Kamar.id == id_kamar
    ).first()

    await kirim_notifikasi({
        "event": "penghuni.dihapus",
        "judul": "Penghuni Dihapus",
        "aktivitas": "Admin menghapus data penghuni",
        "nama_penghuni": nama_penghuni,
        "nomor_kamar": kamar.nomor_kamar if kamar else None
    })

    return {
        "message": "Penghuni berhasil dihapus",
        "id": penghuni_id,
        "nama": nama_penghuni,
        "status_kamar": kamar.status if kamar else None
    }


# ==================================================
# MANAJEMEN PEMBAYARAN
# ==================================================

@router.post("/pembayaran")
def tambah_pembayaran(
    id_penghuni: int,
    jumlah: float,
    tanggal: str,
    status: str = "Lunas",
    db: Session = Depends(get_db)
):
    penghuni = db.query(Penghuni).filter(
        Penghuni.id == id_penghuni
    ).first()

    if not penghuni:
        raise HTTPException(404, "Penghuni tidak ditemukan")

    if jumlah <= 0:
        raise HTTPException(400, "Jumlah pembayaran harus lebih dari nol")

    if status.strip().lower() not in ["lunas", "belum lunas"]:
        raise HTTPException(400, "Status pembayaran tidak valid")

    status_bersih = (
        "Lunas" if status.strip().lower() == "lunas" else "Belum Lunas"
    )

    pembayaran = Pembayaran(
        id_penghuni=id_penghuni,
        jumlah=jumlah,
        tanggal=tanggal,
        status=status_bersih
    )

    db.add(pembayaran)
    db.commit()
    db.refresh(pembayaran)

    return {
        "message": "Pembayaran berhasil dicatat",
        "id": pembayaran.id,
        "id_penghuni": pembayaran.id_penghuni,
        "jumlah": pembayaran.jumlah,
        "tanggal": pembayaran.tanggal,
        "status": pembayaran.status
    }


@router.get("/pembayaran")
def daftar_pembayaran(db: Session = Depends(get_db)):
    return db.query(Pembayaran).all()


@router.put("/pembayaran/{pembayaran_id}")
def update_pembayaran(
    pembayaran_id: int,
    jumlah: float | None = None,
    tanggal: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db)
):
    pembayaran = db.query(Pembayaran).filter(
        Pembayaran.id == pembayaran_id
    ).first()

    if not pembayaran:
        raise HTTPException(404, "Pembayaran tidak ditemukan")

    if jumlah is None and tanggal is None and status is None:
        raise HTTPException(400, "Tidak ada data yang diperbarui")

    if jumlah is not None:
        if jumlah <= 0:
            raise HTTPException(400, "Jumlah harus lebih dari nol")
        pembayaran.jumlah = jumlah

    if tanggal is not None:
        if not tanggal.strip():
            raise HTTPException(400, "Tanggal tidak boleh kosong")
        pembayaran.tanggal = tanggal.strip()

    if status is not None:
        status_bersih = status.strip().lower()

        if status_bersih not in ["lunas", "belum lunas"]:
            raise HTTPException(400, "Status tidak valid")

        pembayaran.status = (
            "Lunas" if status_bersih == "lunas" else "Belum Lunas"
        )

    db.commit()
    db.refresh(pembayaran)

    return {
        "message": "Pembayaran berhasil diperbarui",
        "id": pembayaran.id,
        "id_penghuni": pembayaran.id_penghuni,
        "jumlah": pembayaran.jumlah,
        "tanggal": pembayaran.tanggal,
        "status": pembayaran.status
    }


@router.delete("/pembayaran/{pembayaran_id}")
def hapus_pembayaran(
    pembayaran_id: int,
    db: Session = Depends(get_db)
):
    pembayaran = db.query(Pembayaran).filter(
        Pembayaran.id == pembayaran_id
    ).first()

    if not pembayaran:
        raise HTTPException(404, "Pembayaran tidak ditemukan")

    db.delete(pembayaran)
    db.commit()

    return {
        "message": "Pembayaran berhasil dihapus",
        "id": pembayaran_id
    }


# ==================================================
# MANAJEMEN KELUHAN
# AI EVALUATOR + RETRY + FALLBACK + WEBSOCKET
# ==================================================

@router.post("/keluhan")
async def tambah_keluhan(
    id_penghuni: int,
    isi_keluhan: str,
    tanggal: str,
    db: Session = Depends(get_db),
    ai_service=Depends(get_ai_evaluation_service)
):
    penghuni = db.query(Penghuni).filter(
        Penghuni.id == id_penghuni
    ).first()

    if not penghuni:
        raise HTTPException(404, "Penghuni tidak ditemukan")

    isi_keluhan = isi_keluhan.strip()

    if not isi_keluhan:
        raise HTTPException(400, "Isi keluhan tidak boleh kosong")

    keluhan = Keluhan(
        id_penghuni=id_penghuni,
        isi_keluhan=isi_keluhan,
        tanggal=tanggal
    )

    db.add(keluhan)
    db.commit()
    db.refresh(keluhan)

    hasil_evaluasi = evaluasi_dengan_retry(
        keluhan.isi_keluhan,
        evaluator_service=ai_service
    )

    await kirim_notifikasi({
        "event": "keluhan.baru",
        "judul": "Keluhan Baru",
        "pengirim": penghuni.nama,
        "nama_penghuni": penghuni.nama,
        "id_penghuni": penghuni.id,
        "id_keluhan": keluhan.id,
        "isi_keluhan": keluhan.isi_keluhan,
        "tanggal": keluhan.tanggal,
        "status": keluhan.status,
        "kategori": hasil_evaluasi.get("kategori"),
        "prioritas": hasil_evaluasi.get("prioritas"),
        "rekomendasi": hasil_evaluasi.get("rekomendasi")
    })

    return {
        "message": "Keluhan berhasil dicatat dan dievaluasi",
        "id": keluhan.id,
        "id_penghuni": keluhan.id_penghuni,
        "isi_keluhan": keluhan.isi_keluhan,
        "tanggal": keluhan.tanggal,
        "status": keluhan.status,
        "evaluasi": hasil_evaluasi
    }


@router.get("/keluhan")
def daftar_keluhan(
    db: Session = Depends(get_db),
    ai_service=Depends(get_ai_evaluation_service)
):
    data_keluhan = db.query(Keluhan).all()
    hasil = []

    for keluhan in data_keluhan:
        penghuni = db.query(Penghuni).filter(
            Penghuni.id == keluhan.id_penghuni
        ).first()

        evaluasi = ai_service.evaluate(keluhan.isi_keluhan)

        hasil.append({
            "id": keluhan.id,
            "id_penghuni": keluhan.id_penghuni,
            "nama_penghuni": penghuni.nama if penghuni else "Tidak diketahui",
            "isi_keluhan": keluhan.isi_keluhan,
            "tanggal": keluhan.tanggal,
            "status": keluhan.status,
            "evaluasi": evaluasi
        })

    return hasil


@router.put("/keluhan/{keluhan_id}")
async def update_status_keluhan(
    keluhan_id: int,
    status: str,
    db: Session = Depends(get_db),
    ai_service=Depends(get_ai_evaluation_service)
):
    status_valid = ["Belum Diproses", "Diproses", "Selesai"]
    status_input = status.strip().lower()

    if status_input not in [item.lower() for item in status_valid]:
        raise HTTPException(
            400,
            "Status harus Belum Diproses, Diproses, atau Selesai"
        )

    keluhan = db.query(Keluhan).filter(
        Keluhan.id == keluhan_id
    ).first()

    if not keluhan:
        raise HTTPException(404, "Keluhan tidak ditemukan")

    status_sebelumnya = keluhan.status

    keluhan.status = next(
        item for item in status_valid
        if item.lower() == status_input
    )

    db.commit()
    db.refresh(keluhan)

    penghuni = db.query(Penghuni).filter(
        Penghuni.id == keluhan.id_penghuni
    ).first()

    nama_penghuni = penghuni.nama if penghuni else "Tidak diketahui"
    hasil_evaluasi = ai_service.evaluate(keluhan.isi_keluhan)

    if keluhan.status == "Selesai":
        jenis_event = "keluhan.selesai"
        judul = "Keluhan Telah Selesai"
        aktivitas = "Keluhan penghuni telah diselesaikan"
    else:
        jenis_event = "keluhan.status_diperbarui"
        judul = "Status Keluhan Diperbarui"
        aktivitas = "Admin memperbarui status keluhan"

    await kirim_notifikasi({
        "event": jenis_event,
        "judul": judul,
        "aktivitas": aktivitas,
        "pengirim": "Admin/Pengelola",
        "nama_penghuni": nama_penghuni,
        "id_penghuni": keluhan.id_penghuni,
        "id_keluhan": keluhan.id,
        "isi_keluhan": keluhan.isi_keluhan,
        "status_sebelumnya": status_sebelumnya,
        "status_baru": keluhan.status,
        "kategori": hasil_evaluasi.get("kategori"),
        "prioritas": hasil_evaluasi.get("prioritas"),
        "rekomendasi": hasil_evaluasi.get("rekomendasi")
    })

    return {
        "message": "Status keluhan berhasil diperbarui",
        "id": keluhan.id,
        "status_sebelumnya": status_sebelumnya,
        "status": keluhan.status
    }


@router.delete("/keluhan/{keluhan_id}")
async def hapus_keluhan(
    keluhan_id: int,
    db: Session = Depends(get_db)
):
    keluhan = db.query(Keluhan).filter(
        Keluhan.id == keluhan_id
    ).first()

    if not keluhan:
        raise HTTPException(404, "Keluhan tidak ditemukan")

    id_keluhan = keluhan.id
    id_penghuni = keluhan.id_penghuni
    isi_keluhan = keluhan.isi_keluhan

    db.delete(keluhan)
    db.commit()

    await kirim_notifikasi({
        "event": "keluhan.dihapus",
        "judul": "Keluhan Dihapus",
        "aktivitas": "Admin menghapus data keluhan",
        "id_keluhan": id_keluhan,
        "id_penghuni": id_penghuni,
        "isi_keluhan": isi_keluhan
    })

    return {
        "message": "Keluhan berhasil dihapus",
        "id": id_keluhan
    }


# ==================================================
# MATERI 6 - REST API DAN PYDANTIC
# REGISTRASI KELUHAN
# ==================================================

@router.post(
    "/keluhan/registrasi",
    status_code=status.HTTP_201_CREATED
)
def registrasi_keluhan(
    data: KeluhanCreate,
    db: Session = Depends(get_db)
):
    penghuni = db.query(Penghuni).filter(
        Penghuni.id == data.id_penghuni
    ).first()

    if not penghuni:
        raise HTTPException(404, "Penghuni tidak ditemukan")

    token = str(uuid4())

    keluhan = Keluhan(
        id_penghuni=data.id_penghuni,
        isi_keluhan=data.isi_keluhan,
        tanggal=data.tanggal.isoformat(),
        token=token
    )

    db.add(keluhan)
    db.commit()
    db.refresh(keluhan)

    return {
        "message": "Keluhan berhasil didaftarkan",
        "token": keluhan.token,
        "id_keluhan": keluhan.id,
        "id_penghuni": keluhan.id_penghuni,
        "isi_keluhan": keluhan.isi_keluhan,
        "tanggal": keluhan.tanggal,
        "status": keluhan.status
    }


@router.get("/keluhan/registrasi")
def daftar_registrasi_keluhan(
    db: Session = Depends(get_db)
):
    keluhan_list = db.query(Keluhan).all()

    return [
        {
            "id_keluhan": keluhan.id,
            "id_penghuni": keluhan.id_penghuni,
            "isi_keluhan": keluhan.isi_keluhan,
            "tanggal": keluhan.tanggal,
            "status": keluhan.status,
            "token": keluhan.token
        }
        for keluhan in keluhan_list
    ]
