
import time

from backend.ai_evaluator.evaluator import evaluasi_keluhan


def jalankan_dengan_retry(
    fungsi,
    maksimal_percobaan=3,
    jeda_awal=1,
    fungsi_fallback=None
):
    """
    Menjalankan fungsi dengan mekanisme:
    1. Retry
    2. Exponential Backoff
    3. Fallback
    """

    for percobaan in range(1, maksimal_percobaan + 1):
        try:
            print(f"Percobaan ke-{percobaan}")

            hasil = fungsi()

            print("Proses berhasil.")
            return hasil

        except Exception as error:
            print(f"Proses gagal: {error}")

            if percobaan < maksimal_percobaan:
                waktu_tunggu = jeda_awal * (2 ** (percobaan - 1))

                print(
                    f"Mencoba kembali dalam "
                    f"{waktu_tunggu} detik..."
                )

                time.sleep(waktu_tunggu)

    print("Semua percobaan gagal.")

    if fungsi_fallback:
        print("Menjalankan proses fallback.")
        return fungsi_fallback()

    return {
        "status": "gagal",
        "message": "Proses gagal setelah beberapa percobaan."
    }


def evaluasi_fallback(isi_keluhan):
    """
    Evaluasi alternatif jika AI Evaluator gagal.
    """

    return {
        "keluhan": isi_keluhan,
        "kategori": "Umum",
        "prioritas": "Normal",
        "rekomendasi": "Keluhan diterima. Silakan periksa secara manual.",
        "status": "fallback"
    }


def evaluasi_dengan_retry(isi_keluhan):
    """
    Menghubungkan AI Evaluator dengan Retry dan Fallback.
    """

    return jalankan_dengan_retry(
        fungsi=lambda: evaluasi_keluhan(isi_keluhan),
        maksimal_percobaan=3,
        jeda_awal=1,
        fungsi_fallback=lambda: evaluasi_fallback(isi_keluhan)
    )


# Contoh pengujian Retry dan Fallback
def proses_utama():
    print("Menjalankan proses utama...")
    raise Exception("Server sementara tidak tersedia")


def proses_fallback():
    print("Menjalankan proses alternatif.")

    return {
        "status": "fallback",
        "message": "Proses alternatif berhasil dijalankan."
    }


if __name__ == "__main__":
    print("PENGUJIAN RETRY DAN FALLBACK")

    hasil = jalankan_dengan_retry(
        fungsi=proses_utama,
        maksimal_percobaan=3,
        jeda_awal=1,
        fungsi_fallback=proses_fallback
    )

    print("\nHASIL AKHIR:")
    print(hasil)

    print("\nPENGUJIAN AI EVALUATOR")

    hasil_evaluasi = evaluasi_dengan_retry(
        "Air kamar mandi tidak mengalir"
    )

    print(hasil_evaluasi)
