
import asyncio
from collections import Counter

from fastapi import (
    FastAPI,
    Request,
    Depends,
    WebSocket,
    WebSocketDisconnect
)
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from backend.data_access.repository import engine, Base, get_db
from backend.data_access import models
from backend.data_access.models import (
    Kamar,
    Penghuni,
    Pembayaran,
    Keluhan
)
from backend.api.routes import router
from backend.websocket.manager import manager
from backend.ai_evaluator.evaluator import evaluasi_keluhan

# IMPORT AUDIT LOG
from backend.audit_log.tracker import LogEntry, audit_tracker


# ==========================================
# KONFIGURASI APLIKASI
# ==========================================

app = FastAPI(
    title="KosManage API",
    description="Sistem Manajemen Kos Berbasis Web",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory="backend/static"),
    name="static"
)

templates = Jinja2Templates(directory="backend/templates")


# Membuat tabel database
Base.metadata.create_all(bind=engine)

# Menghubungkan API
app.include_router(router)


# ==========================================
# AUDIT LOG MIDDLEWARE
# ==========================================

@app.middleware("http")
async def audit_log_middleware(request: Request, call_next):

    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code

        return response

    finally:
        ip_address = (
            request.client.host
            if request.client
            else "Unknown"
        )

        entry = LogEntry(
            ip_address=ip_address,
            endpoint=request.url.path,
            status_code=status_code
        )

        audit_tracker.record_log(entry)


# ==========================================
# ENDPOINT LAPORAN AUDIT LOG
# ==========================================

@app.get("/audit-log")
def laporan_audit_log():
    return audit_tracker.get_report()


# ==========================================
# HALAMAN UTAMA
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Selamat Datang di KosManage",
        "application": "KosManage",
        "status": "Berhasil dijalankan"
    }


# ==========================================
# PEMERIKSAAN KONDISI APLIKASI
# ==========================================

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "KosManage"
    }


# ==========================================
# DASHBOARD PEMILIK KOS
# ==========================================

@app.get("/dashboard")
def dashboard(
    request: Request,
    db: Session = Depends(get_db)
):

    # Mengambil data dari database
    daftar_kamar = db.query(Kamar).all()
    daftar_penghuni = db.query(Penghuni).all()
    daftar_pembayaran = db.query(Pembayaran).all()
    semua_keluhan = db.query(Keluhan).all()

    # Menghitung statistik kamar
    total_kamar = len(daftar_kamar)

    kamar_tersedia = sum(
        1 for kamar in daftar_kamar
        if (kamar.status or "").lower() == "tersedia"
    )

    kamar_terisi = sum(
        1 for kamar in daftar_kamar
        if (kamar.status or "").lower() == "terisi"
    )

    # Menghitung statistik penghuni
    total_penghuni = len(daftar_penghuni)

    # Menghitung statistik pembayaran
    total_pembayaran = len(daftar_pembayaran)

    # Menghitung statistik keluhan
    total_keluhan = len(semua_keluhan)

    # Mengelompokkan status keluhan
    status_selesai = [
        "selesai",
        "sudah diperbaiki",
        "sudah diselesaikan"
    ]

    keluhan_selesai = sum(
        1 for keluhan in semua_keluhan
        if (keluhan.status or "").lower() in status_selesai
    )

    keluhan_belum_selesai = (
        total_keluhan - keluhan_selesai
    )

    # ======================================
    # KLASIFIKASI KELUHAN DENGAN AI EVALUATOR
    # ======================================

    penghuni_map = {
        penghuni.id: penghuni.nama
        for penghuni in daftar_penghuni
    }

    hitung_kategori = Counter()
    daftar_keluhan_terbaru = []

    # Urutkan keluhan berdasarkan ID terbaru
    keluhan_urut = sorted(
        semua_keluhan,
        key=lambda item: item.id,
        reverse=True
    )

    for keluhan in keluhan_urut:

        # Evaluasi keluhan
        hasil_ai = evaluasi_keluhan(
            keluhan.isi_keluhan
        )

        kategori = hasil_ai["kategori"]
        prioritas = hasil_ai["prioritas"]

        # Menghitung jumlah setiap kategori
        hitung_kategori[kategori] += 1

        # Mengambil nama penghuni
        nama_penghuni = penghuni_map.get(
            keluhan.id_penghuni,
            "Tidak diketahui"
        )

        # Menyesuaikan status keluhan
        status = keluhan.status or "Belum Diproses"

        if status.lower() in status_selesai:
            status = "Selesai"

        # Menyiapkan data tabel keluhan terbaru
        daftar_keluhan_terbaru.append({
            "id": keluhan.id,
            "nama_penghuni": nama_penghuni,
            "isi_keluhan": keluhan.isi_keluhan,
            "kategori": kategori,
            "prioritas": prioritas,
            "status": status,
            "tanggal": keluhan.tanggal
        })

    # Mengubah hasil kategori menjadi list
    kategori_keluhan = [
        {
            "nama": nama,
            "jumlah": jumlah
        }
        for nama, jumlah in hitung_kategori.items()
    ]

    # Mengirim data ke dashboard
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "total_kamar": total_kamar,
            "kamar_tersedia": kamar_tersedia,
            "kamar_terisi": kamar_terisi,
            "total_penghuni": total_penghuni,
            "total_pembayaran": total_pembayaran,
            "total_keluhan": total_keluhan,
            "keluhan_selesai": keluhan_selesai,
            "keluhan_belum_selesai": keluhan_belum_selesai,
            "kategori_keluhan": kategori_keluhan,
            "daftar_keluhan_terbaru": daftar_keluhan_terbaru[:5],
            "daftar_kamar": daftar_kamar
        }
    )


# ==========================================
# HALAMAN MANAJEMEN KAMAR
# ==========================================

@app.get("/manajemen-kamar")
def halaman_kamar(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="kamar.html",
        context={}
    )


# ==========================================
# HALAMAN MANAJEMEN PENGHUNI
# ==========================================

@app.get("/manajemen-penghuni")
def halaman_penghuni(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="penghuni.html",
        context={}
    )


# ==========================================
# HALAMAN MANAJEMEN PEMBAYARAN
# ==========================================

@app.get("/manajemen-pembayaran")
def halaman_pembayaran(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pembayaran.html",
        context={}
    )


# ==========================================
# HALAMAN MANAJEMEN KELUHAN
# ==========================================

@app.get("/manajemen-keluhan")
def halaman_keluhan(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="keluhan.html",
        context={}
    )


# ==========================================
# WEBSOCKET REAL-TIME
# ==========================================

# Menyimpan task notifikasi otomatis
websocket_task = None


async def notifikasi_otomatis():
    """
    Mengirim pembaruan otomatis setiap 5 detik.
    """

    while True:
        await asyncio.sleep(5)

        await manager.broadcast({
            "event": "server.push",
            "judul": "Pembaruan Otomatis",
            "aktivitas": (
                "Server mengirim pembaruan otomatis "
                "ke pengguna KosManage."
            ),
            "jumlah_online": len(manager.active_connections),
            "timestamp": manager.waktu_sekarang()
        })


@app.on_event("startup")
async def mulai_notifikasi_otomatis():
    global websocket_task

    websocket_task = asyncio.create_task(
        notifikasi_otomatis()
    )


@app.on_event("shutdown")
async def hentikan_notifikasi_otomatis():
    global websocket_task

    if websocket_task is not None:
        websocket_task.cancel()

        try:
            await websocket_task
        except asyncio.CancelledError:
            pass


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await manager.connect(websocket)

    try:
        while True:
            pesan = await websocket.receive_text()

            await manager.broadcast({
                "event": "pesan.klien",
                "judul": "Pesan Pengguna",
                "aktivitas": pesan,
                "pengirim": "Pengguna",
                "jumlah_online": len(manager.active_connections),
                "timestamp": manager.waktu_sekarang()
            })

    except WebSocketDisconnect:
        await manager.disconnect(websocket)


# ==========================================
# HALAMAN CLIENT-SIDE RENDERING (CSR)
# ==========================================

@app.get("/csr")
def halaman_csr(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="csr.html",
        context={}
    )


# ==========================================
# HALAMAN SERVER-SIDE RENDERING (SSR)
# ==========================================

@app.get("/ssr")
def halaman_ssr(
    request: Request,
    db: Session = Depends(get_db)
):

    daftar_kamar = db.query(Kamar).all()

    return templates.TemplateResponse(
        request=request,
        name="ssr.html",
        context={
            "daftar_kamar": daftar_kamar
        }
    )
