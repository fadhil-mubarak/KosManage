
import json
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from backend.api.schemas import KeluhanCreate
from backend.data_access.repository import get_db
from backend.data_access.models import (
    Kamar,
    Penghuni,
    Pembayaran,
    Keluhan
)

from backend.ai_evaluator.evaluator import evaluasi_keluhan
from backend.retry_fallback.service import evaluasi_dengan_retry
from backend.websocket.manager import manager


router = APIRouter()


# =========================
# FUNGSI NOTIFIKASI WEBSOCKET
# =========================

async def kirim_notifikasi(data):
    await manager.broadcast(
        json.dumps(data, ensure_ascii=False)
    )


# =========================
# MANAJEMEN KAMAR
# =========================

@router.post("/kamar")
async def tambah_kamar(
    nomor_kamar: str,
    harga: float,
    db: Session = Depends(get_db)
):
    if not nomor_kamar.strip():
        raise HTTPException(
            status_code=400,
            detail="Nomor kamar tidak boleh kosong"
        )

    if harga <= 0:
        raise HTTPException(
            status_code=400,
            detail="Harga kamar harus lebih dari nol"
        )

    kamar_lama = db.query(Kamar).filter(
        Kamar.nomor_kamar == nomor_kamar.strip()
    ).first()

    if kamar_lama:
        raise HTTPException(
            status_code=400,
            detail="Nomor kamar sudah digunakan"
        )

    kamar = Kamar(
        nomor_kamar=nomor_kamar.strip(),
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
    return db.query(Kamar).all()


# =========================
# MANAJEMEN PENGHUNI
# =========================

@router.post("/penghuni")
async def tambah_penghuni(
    nama: str,
    no_hp: str,
    id_kamar: int,
    db: Session = Depends(get_db)
):
    if not nama.strip():
        raise HTTPException(
            status_code=400,
            detail="Nama penghuni tidak boleh kosong"
        )

    kamar = db.query(Kamar).filter(
        Kamar.id == id_kamar
    ).first()

    if not kamar:
        raise HTTPException(
            status_code=404,
            detail="Kamar tidak ditemukan"
        )

    penghuni_lama = db.query(Penghuni).filter(
        Penghuni.id_kamar == id_kamar
    ).first()

    if penghuni_lama or kamar.status.strip().lower() != "tersedia":
        raise HTTPException(
            status_code=400,
            detail="Kamar sudah terisi"
        )

    penghuni = Penghuni(
        nama=nama.strip(),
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
    return db.query(Penghuni).all()


# =========================
# MANAJEMEN PEMBAYARAN
# =========================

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
        raise HTTPException(
            status_code=404,
            detail="Penghuni tidak ditemukan"
        )

    if jumlah <= 0:
        raise HTTPException(
            status_code=400,
            detail="Jumlah pembayaran harus lebih dari nol"
        )

    pembayaran = Pembayaran(
        id_penghuni=id_penghuni,
        jumlah=jumlah,
        tanggal=tanggal,
        status=status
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


# =========================
# MANAJEMEN KELUHAN
# AI EVALUATOR + RETRY + FALLBACK
# + NOTIFIKASI WEBSOCKET
# =========================

@router.post("/keluhan")
async def tambah_keluhan(
    id_penghuni: int,
    isi_keluhan: str,
    tanggal: str,
    db: Session = Depends(get_db)
):
    penghuni = db.query(Penghuni).filter(
        Penghuni.id == id_penghuni
    ).first()

    if not penghuni:
        raise HTTPException(
            status_code=404,
            detail="Penghuni tidak ditemukan"
        )

    if not isi_keluhan.strip():
        raise HTTPException(
            status_code=400,
            detail="Isi keluhan tidak boleh kosong"
        )

    keluhan = Keluhan(
        id_penghuni=id_penghuni,
        isi_keluhan=isi_keluhan.strip(),
        tanggal=tanggal
    )

    db.add(keluhan)
    db.commit()
    db.refresh(keluhan)

    hasil_evaluasi = evaluasi_dengan_retry(
        keluhan.isi_keluhan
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
def daftar_keluhan(db: Session = Depends(get_db)):
    data_keluhan = db.query(Keluhan).all()

    hasil = []

    for keluhan in data_keluhan:
        penghuni = db.query(Penghuni).filter(
            Penghuni.id == keluhan.id_penghuni
        ).first()

        evaluasi = evaluasi_keluhan(
            keluhan.isi_keluhan
        )

        hasil.append({
            "id": keluhan.id,
            "id_penghuni": keluhan.id_penghuni,
            "nama_penghuni": (
                penghuni.nama if penghuni else "Tidak diketahui"
            ),
            "isi_keluhan": keluhan.isi_keluhan,
            "tanggal": keluhan.tanggal,
            "status": keluhan.status,
            "evaluasi": evaluasi
        })

    return hasil


# =========================
# UPDATE STATUS KELUHAN
# + NOTIFIKASI REAL-TIME
# =========================

@router.put("/keluhan/{keluhan_id}")
async def update_status_keluhan(
    keluhan_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    status_valid = [
        "Belum Diproses",
        "Diproses",
        "Selesai"
    ]

    if status.strip().lower() not in [
        item.lower() for item in status_valid
    ]:
        raise HTTPException(
            status_code=400,
            detail="Status harus Belum Diproses, Diproses, atau Selesai"
        )

    keluhan = db.query(Keluhan).filter(
        Keluhan.id == keluhan_id
    ).first()

    if not keluhan:
        raise HTTPException(
            status_code=404,
            detail="Keluhan tidak ditemukan"
        )

    status_sebelumnya = keluhan.status

    keluhan.status = next(
        item for item in status_valid
        if item.lower() == status.strip().lower()
    )

    db.commit()
    db.refresh(keluhan)

    penghuni = db.query(Penghuni).filter(
        Penghuni.id == keluhan.id_penghuni
    ).first()

    nama_penghuni = (
        penghuni.nama if penghuni else "Tidak diketahui"
    )

    hasil_evaluasi = evaluasi_keluhan(
        keluhan.isi_keluhan
    )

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


# ==========================================
# MATERI 6 - REST API DAN PYDANTIC
# REGISTRASI KELUHAN
# ==========================================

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
        raise HTTPException(
            status_code=404,
            detail="Penghuni tidak ditemukan"
        )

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
