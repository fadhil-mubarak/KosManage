
def evaluasi_keluhan(isi_keluhan):
    """
    AI Evaluator KosManage berbasis aturan (rule-based).
    Mengklasifikasikan keluhan, menentukan prioritas,
    dan memberikan rekomendasi.
    """

    teks = isi_keluhan.lower().strip()

    if not teks:
        return {
            "keluhan": isi_keluhan,
            "kategori": "Tidak Diketahui",
            "prioritas": "Normal",
            "rekomendasi": "Silakan masukkan isi keluhan."
        }

    # ======================================
    # 1. KEAMANAN
    # ======================================

    elif any(kata in teks for kata in [
        "pencurian", "maling", "dibobol",
        "keamanan", "orang asing"
    ]) or (
        "pintu" in teks and
        any(kata in teks for kata in [
            "kunci", "dikunci", "terkunci"
        ])
    ) or (
        "kunci" in teks and
        any(kata in teks for kata in [
            "rusak", "macet", "tidak bisa"
        ])
    ):
        kategori = "Keamanan"
        prioritas = "Tinggi"
        rekomendasi = (
            "Segera periksa keamanan kos, "
            "kunci pintu, dan akses masuk."
        )

    # ======================================
    # 2. UTILITAS
    # ======================================

    elif any(kata in teks for kata in [
        "air", "keran", "kran", "pompa",
        "pipa", "toilet", "wc", "saluran"
    ]):
        kategori = "Utilitas"
        prioritas = "Tinggi"
        rekomendasi = (
            "Segera periksa saluran air, pompa, "
            "pipa, dan fasilitas sanitasi."
        )

    # ======================================
    # 3. FASILITAS DAN BANGUNAN
    # ======================================

    elif any(kata in teks for kata in [
        "atap", "genteng", "plafon",
        "lantai", "dinding", "tembok",
        "kasur", "lemari", "meja", "kursi",
        "jendela", "engsel"
    ]) and any(kata in teks for kata in [
        "rusak", "bocor", "retak", "pecah",
        "roboh", "lepas", "berlubang"
    ]):
        kategori = "Fasilitas"
        prioritas = "Tinggi"
        rekomendasi = (
            "Periksa kerusakan bangunan atau fasilitas "
            "dan segera jadwalkan perbaikan."
        )

    elif any(kata in teks for kata in [
        "lampu", "listrik", "stop kontak",
        "saklar", "kabel", "kipas",
        "ac", "ventilasi"
    ]):
        kategori = "Fasilitas"
        prioritas = "Sedang"
        rekomendasi = (
            "Periksa fasilitas kamar dan instalasi listrik. "
            "Hubungi teknisi jika diperlukan."
        )

    # ======================================
    # 4. KEBERSIHAN
    # ======================================

    elif any(kata in teks for kata in [
        "sampah", "kotor", "bau",
        "bersih", "jorok", "berdebu",
        "kecoa", "tikus", "nyamuk",
        "serangga"
    ]):
        kategori = "Kebersihan"
        prioritas = "Sedang"
        rekomendasi = (
            "Jadwalkan pembersihan area kos "
            "dan lakukan pengendalian hama jika diperlukan."
        )

    # ======================================
    # 5. ADMINISTRASI
    # ======================================

    elif any(kata in teks for kata in [
        "pembayaran", "tagihan", "uang kos",
        "bukti transfer", "salah bayar",
        "belum tercatat"
    ]):
        kategori = "Administrasi"
        prioritas = "Sedang"
        rekomendasi = (
            "Periksa catatan pembayaran dan "
            "konfirmasikan transaksi dengan penghuni."
        )

    # ======================================
    # 6. KATEGORI UMUM
    # ======================================

    else:
        kategori = "Umum"
        prioritas = "Normal"
        rekomendasi = (
            "Periksa keluhan lebih lanjut dan "
            "hubungi penghuni untuk mendapatkan informasi."
        )

    return {
        "keluhan": isi_keluhan,
        "kategori": kategori,
        "prioritas": prioritas,
        "rekomendasi": rekomendasi
    }


# ======================================
# PENGUJIAN AI EVALUATOR
# ======================================

if __name__ == "__main__":

    daftar_pengujian = [
        "Lampu kamar mati",
        "Air kamar mandi tidak mengalir",
        "Atap kamar bocor",
        "Lantai kamar rusak",
        "Pintu kamar tidak bisa dikunci",
        "Sampah di area kos menumpuk",
        "Pembayaran kos belum tercatat",
        "Kamar terasa panas"
    ]

    print("=" * 55)
    print("PENGUJIAN AI EVALUATOR KOSMANAGE")
    print("=" * 55)

    for nomor, keluhan in enumerate(daftar_pengujian, start=1):
        hasil = evaluasi_keluhan(keluhan)

        print(f"\nPengujian {nomor}")
        print("Keluhan       :", hasil["keluhan"])
        print("Kategori      :", hasil["kategori"])
        print("Prioritas     :", hasil["prioritas"])
        print("Rekomendasi   :", hasil["rekomendasi"])
        print("-" * 55)
