# KosManage
### Sistem Manajemen Kos Berbasis Web dengan Integrasi AI Evaluator dan Monitoring Real-Time

KosManage merupakan aplikasi berbasis web yang dirancang untuk membantu pengelolaan rumah kos secara lebih terstruktur dan efisien. Sistem ini menyediakan pengelolaan data kamar, penghuni, pembayaran, dan keluhan, serta dilengkapi dengan evaluasi keluhan berbasis AI dan monitoring aktivitas secara real-time.

## Fitur Utama

- **Dashboard:** Menampilkan informasi utama pengelolaan kos.
- **Manajemen Kamar:** Mengelola data kamar dan status ketersediaannya.
- **Manajemen Penghuni:** Mengelola data penghuni kos.
- **Manajemen Pembayaran:** Mengelola pencatatan pembayaran kos.
- **Manajemen Keluhan:** Mencatat dan mengelola keluhan penghuni.
- **AI Evaluator:** Membantu mengklasifikasikan kategori, prioritas, dan rekomendasi penanganan keluhan.
- **Real-Time Monitoring:** Mengirimkan notifikasi aktivitas menggunakan WebSocket.
- **Audit Log:** Mencatat aktivitas dan permintaan sistem.
- **Retry dan Fallback:** Menangani kegagalan proses dengan percobaan ulang dan mekanisme alternatif.
- **CSR dan SSR:** Menyediakan contoh implementasi Client-Side Rendering dan Server-Side Rendering.

## Teknologi yang Digunakan

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- HTML, CSS, dan JavaScript
- WebSocket
- Java
- Git dan GitHub

## Struktur Proyek

```text
KosManage/
├── backend/
│   ├── ai_evaluator/
│   ├── api/
│   ├── audit_log/
│   ├── business_logic/
│   ├── data_access/
│   ├── presentation/
│   ├── retry_fallback/
│   ├── static/
│   ├── templates/
│   ├── websocket/
│   └── main.py
├── java-module/
├── .env.example
├── .gitignore
├── migrate_token.py
├── test_materi5.py
├── README.md
└── requirements.txt
```

## Persyaratan Sistem

- Python 3.13 atau versi yang kompatibel.
- pip.
- Visual Studio Code atau editor kode lainnya.
- Git.

## Instalasi dan Menjalankan Proyek

### 1. Clone Repository

```bash
git clone https://github.com/fadhil-mubarak/KosManage.git
cd KosManage
```

### 2. Membuat Virtual Environment

```bash
python -m venv .venv
```

### 3. Mengaktifkan Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Menginstal Dependensi

```bash
pip install -r requirements.txt
```

### 5. Menyiapkan Environment

Salin `.env.example` menjadi `.env`, kemudian sesuaikan konfigurasi lokal yang diperlukan.

### 6. Menjalankan Aplikasi

```bash
uvicorn backend.main:app --reload
```

Aplikasi dapat diakses melalui:

- Halaman utama: http://127.0.0.1:8000
- Dokumentasi API: http://127.0.0.1:8000/docs
- Halaman CSR: http://127.0.0.1:8000/csr
- Halaman SSR: http://127.0.0.1:8000/ssr

## Pengujian

Proyek ini mencakup pengujian beberapa komponen, antara lain:

- Audit log.
- Prinsip SOLID menggunakan Java.
- Validasi data menggunakan Pydantic.
- AI Evaluator.
- Retry dan Fallback.
- WebSocket.
- Client-Side Rendering dan Server-Side Rendering.
- Pengukuran performa menggunakan Lighthouse.

## Versi Proyek

**Versi:** v1.0.0

## Repository

https://github.com/fadhil-mubarak/KosManage

## Pengembang

Proyek ini dikembangkan sebagai bagian dari kegiatan praktikum dan tugas akhir proyek mata kuliah.

**Catatan:** Konfigurasi `.env` dan database lokal tidak disertakan dalam repository. Gunakan `.env.example` sebagai acuan konfigurasi lingkungan masing-masing.