# AI Aggregator Hub & Dashboard

Proyek ini adalah sistem **REST API** berbasis **Python FastAPI** yang menyatupadukan (mengagregasi) tiga model kecerdasan buatan terkemuka: **ChatGPT (OpenAI)**, **DeepSeek**, dan **Gemini (Google)**. 

Dilengkapi dengan tampilan web **Dashboard Premium (Dark Mode)** interaktif untuk menguji performa model secara real-time, membandingkan respon secara paralel (AI Battle), melihat riwayat log dari database **SQLite**, serta memiliki **Mode Simulasi** agar proyek dapat dijalankan 100% secara gratis tanpa memerlukan saldo API key.

---

## ⚡ Fitur Utama
1. **Panggilan AI Paralel (AI Battle):** Menggunakan fitur asinkron (`asyncio.gather`) untuk menembak ketiga API AI secara bersamaan, sangat menghemat waktu tunggu dan menampilkan perbandingan kecepatan (latency) bersisian.
2. **Google Gemini Gratis:** Terintegrasi langsung dengan API Gemini 1.5 Flash menggunakan tingkat gratis (free tier) resmi dari Google AI Studio.
3. **Mode Simulasi (Mock Mode):** Memungkinkan pengujian tanpa API Key berbayar untuk ChatGPT dan DeepSeek. Menghasilkan jawaban tiruan kontekstual yang realistis.
4. **Riwayat Database SQLite:** Menyimpan semua riwayat pertanyaan, jawaban, model AI yang digunakan, dan kecepatan respon ke dalam database lokal `database.db`.
5. **Dokumentasi API Interaktif (Swagger UI):** Dokumentasi standar industri otomatis yang dapat diakses di `/docs` untuk menguji setiap endpoint langsung dari browser.
6. **Dashboard Single Page Application (SPA):** Tampilan web modern bertema gelap yang responsif dan disajikan langsung dari server FastAPI.

---

## 🛠️ Struktur Folder
```text
ai-aggregator/
├── backend/
│   ├── static/                 # File frontend dashboard
│   │   ├── css/style.css       # Desain UI premium dark-mode
│   │   ├── js/app.js           # Logika interaksi frontend & API fetch
│   │   └── index.html          # Halaman utama dashboard UI
│   ├── database.py             # Koneksi & manajemen sesi SQLite
│   ├── models.py               # Tabel database riwayat chat (SQLAlchemy)
│   ├── schemas.py              # Validasi data request/response (Pydantic)
│   ├── services/               # Logika integrasi API AI
│   │   ├── openai_service.py   # Layanan ChatGPT
│   │   ├── gemini_service.py   # Layanan Google Gemini (Free Tier)
│   │   ├── deepseek_service.py # Layanan DeepSeek
│   │   └── mock_service.py     # Generator simulasi AI
│   └── main.py                 # Titik masuk utama FastAPI
├── .env                        # Konfigurasi aktif (API Keys & Mode Simulasi)
├── requirements.txt            # Daftar pustaka Python
└── README.md                   # Panduan proyek (Dokumen ini)
```

---

## 🚀 Cara Menjalankan Proyek

### 1. Prasyarat
Pastikan komputer Anda sudah terpasang **Python 3.8 ke atas**.

### 2. Instalasi Dependensi
Buka terminal (Command Prompt / PowerShell) di folder proyek `D:\ai-aggregator`, kemudian jalankan perintah berikut untuk menginstal pustaka yang dibutuhkan:

```bash
pip install -r requirements.txt
```

### 3. Konfigurasi API Key (Opsional)
Jika Anda memiliki API Key, salin file `.env.example` menjadi `.env` lalu masukkan kunci Anda:
* Dapatkan API Key Gemini gratis di: **[Google AI Studio](https://aistudio.google.com/)**
* Jika ingin mencoba API asli, ubah nilai `FORCE_SIMULATION=true` menjadi `FORCE_SIMULATION=false` pada file `.env`.

### 4. Menjalankan Server
Jalankan perintah berikut pada terminal Anda:

```bash
uvicorn backend.main:app --reload
```

Jika server berhasil berjalan, Anda akan melihat output seperti ini:
```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### 5. Akses Aplikasi
Buka web browser dan akses alamat berikut:
* **Dashboard Utama:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
* **Dokumentasi REST API (Swagger UI):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🌐 Rancangan Endpoint REST API

| Method | Endpoint | Fungsi |
| :--- | :--- | :--- |
| **GET** | `/api/status` | Mengecek apakah model AI menggunakan API asli atau simulasi |
| **POST** | `/api/settings` | Memperbarui API key secara dinamis saat runtime |
| **POST** | `/api/chat` | Mengirim prompt ke satu AI (`chatgpt`/`gemini`/`deepseek`) |
| **POST** | `/api/compare` | Mengirim prompt ke semua AI secara bersamaan (paralel) |
| **GET** | `/api/history` | Mengambil daftar riwayat percakapan terbaru dari database SQLite |
