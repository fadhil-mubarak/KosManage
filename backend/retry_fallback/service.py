
import json
import time

from datetime import datetime
from pathlib import Path

from backend.ai_evaluator.service import get_ai_evaluation_service


# ==========================================
# KONFIGURASI LOG JSON
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "retry_fallback.jsonl"


# ==========================================
# FUNGSI PENCATATAN LOG
# ==========================================

def catat_log(
    layanan,
    percobaan,
    status,
    fallback_aktif=False,
    pesan=None
):
    """
    Menyimpan aktivitas Retry dan Fallback
    dalam format JSON Lines.
    """

    data_log = {
        "waktu": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
        "layanan": layanan,
        "percobaan": percobaan,
        "status": status,
        "fallback_aktif": fallback_aktif,
        "pesan": pesan
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(
            json.dumps(data_log, ensure_ascii=False) + "\n"
        )


# ==========================================
# MEKANISME RETRY DAN FALLBACK
# ==========================================

def jalankan_dengan_retry(
    fungsi,
    maksimal_percobaan=4,
    jeda_awal=1,
    fungsi_fallback=None,
    nama_layanan="retry_fallback"
):
    """
    Menjalankan fungsi dengan mekanisme:

    1. Retry maksimal 3 kali setelah percobaan awal.
    2. Exponential Backoff.
    3. Fallback jika seluruh percobaan gagal.

    maksimal_percobaan=4 berarti:
    1 percobaan awal + 3 retry.
    """

    for percobaan in range(1, maksimal_percobaan + 1):

        try:
            print(f"Percobaan ke-{percobaan}")

            hasil = fungsi()

            print("Proses berhasil.")

            catat_log(
                layanan=nama_layanan,
                percobaan=percobaan,
                status="berhasil",
                fallback_aktif=False,
                pesan="Proses berhasil dijalankan."
            )

            return hasil

        except Exception as error:

            print(f"Proses gagal: {error}")

            catat_log(
                layanan=nama_layanan,
                percobaan=percobaan,
                status="gagal",
                fallback_aktif=False,
                pesan=str(error)
            )

            if percobaan < maksimal_percobaan:

                waktu_tunggu = jeda_awal * (
                    2 ** (percobaan - 1)
                )

                print(
                    f"Mencoba kembali dalam "
                    f"{waktu_tunggu} detik..."
                )

                time.sleep(waktu_tunggu)

    print("Semua percobaan gagal.")

    # ======================================
    # MENJALANKAN FALLBACK
    # ======================================

    if fungsi_fallback:

        print("Menjalankan proses fallback.")

        try:
            hasil_fallback = fungsi_fallback()

            catat_log(
                layanan=nama_layanan,
                percobaan=maksimal_percobaan,
                status="fallback_berhasil",
                fallback_aktif=True,
                pesan="Fallback berhasil dijalankan."
            )

            return hasil_fallback

        except Exception as error:

            catat_log(
                layanan=nama_layanan,
                percobaan=maksimal_percobaan,
                status="fallback_gagal",
                fallback_aktif=True,
                pesan=str(error)
            )

            return {
                "status": "gagal",
                "message": "Proses utama dan fallback gagal."
            }

    return {
        "status": "gagal",
        "message": "Proses gagal setelah beberapa percobaan."
    }


# ==========================================
# FUNGSI FALLBACK AI EVALUATOR
# ==========================================

def evaluasi_fallback(isi_keluhan):
    """
    Evaluasi alternatif jika AI Evaluator gagal.
    """

    return {
        "keluhan": isi_keluhan,
        "kategori": "Umum",
        "prioritas": "Normal",
        "rekomendasi": (
            "Keluhan diterima. Silakan periksa secara manual."
        ),
        "grading": {
            "grade": "D",
            "similarity_score": 0.0,
            "notes": "Evaluasi menggunakan mekanisme fallback."
        },
        "status": "fallback"
    }


# ==========================================
# INTEGRASI AI EVALUATOR DENGAN RETRY
# ==========================================

def evaluasi_dengan_retry(isi_keluhan, evaluator_service=None):
    """
    Menghubungkan AI Evaluation Service
    dengan mekanisme Retry dan Fallback.

    evaluator_service dapat diberikan melalui
    Dependency Injection.
    """

    if evaluator_service is None:
        evaluator_service = get_ai_evaluation_service()

    return jalankan_dengan_retry(
        fungsi=lambda: evaluator_service.evaluate(isi_keluhan),
        maksimal_percobaan=4,
        jeda_awal=1,
        fungsi_fallback=lambda: evaluasi_fallback(isi_keluhan),
        nama_layanan="AI Evaluator"
    )


# ==========================================
# CONTOH PENGUJIAN RETRY DAN FALLBACK
# ==========================================

def proses_utama():
    print("Menjalankan proses utama...")

    raise Exception(
        "Server sementara tidak tersedia"
    )


def proses_fallback():
    print("Menjalankan proses alternatif.")

    return {
        "status": "fallback",
        "message": "Proses alternatif berhasil dijalankan."
    }


# ==========================================
# PENGUJIAN GAGAL SEMENTARA KEMUDIAN BERHASIL
# ==========================================

jumlah_percobaan_uji = 0


def proses_gagal_sementara():
    global jumlah_percobaan_uji

    jumlah_percobaan_uji += 1

    print("Menjalankan proses sementara...")

    if jumlah_percobaan_uji < 3:
        raise Exception(
            "Server sementara tidak tersedia"
        )

    return {
        "status": "berhasil",
        "message": "Proses berhasil setelah retry."
    }


# ==========================================
# EKSEKUSI PENGUJIAN
# ==========================================

if __name__ == "__main__":

    # Pengujian 1: Semua percobaan gagal
    print("PENGUJIAN RETRY DAN FALLBACK")

    hasil = jalankan_dengan_retry(
        fungsi=proses_utama,
        maksimal_percobaan=4,
        jeda_awal=1,
        fungsi_fallback=proses_fallback,
        nama_layanan="Pengujian Retry"
    )

    print("\nHASIL AKHIR:")
    print(hasil)

    # Pengujian 2: AI Evaluator berhasil
    print("\nPENGUJIAN AI EVALUATOR")

    hasil_evaluasi = evaluasi_dengan_retry(
        "Air kamar mandi tidak mengalir"
    )

    print(hasil_evaluasi)

    # Pengujian 3: Gagal sementara kemudian berhasil
    print(
        "\nPENGUJIAN GAGAL SEMENTARA "
        "KEMUDIAN BERHASIL"
    )

    jumlah_percobaan_uji = 0

    hasil_retry = jalankan_dengan_retry(
        fungsi=proses_gagal_sementara,
        maksimal_percobaan=4,
        jeda_awal=1,
        fungsi_fallback=proses_fallback,
        nama_layanan="Pengujian Gagal Sementara"
    )

    print("\nHASIL RETRY:")
    print(hasil_retry)

    # Lokasi log
    print("\nLOKASI LOG JSON:")
    print(LOG_FILE)
