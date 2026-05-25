import asyncio
import random

# Kumpulan jawaban simulasi berdasarkan jenis pertanyaan (keyword matching)
MOCK_RESPONSES = {
    "code": {
        "chatgpt": (
            "Tentu! Berikut adalah contoh implementasi fungsi REST API sederhana dengan Python FastAPI:\n\n"
            "```python\n"
            "from fastapi import FastAPI\n\n"
            "app = FastAPI()\n\n"
            "@app.get(\"/\")\n"
            "def read_root():\n"
            "    return {\"status\": \"running\", \"message\": \"Halo Dunia!\"}\n"
            "```\n\n"
            "**Penjelasan:**\n"
            "1. Kita mengimpor kelas `FastAPI`.\n"
            "2. Membuat instance `app`.\n"
            "3. Mendefinisikan decorator `@app.get` untuk menangani request HTTP GET pada route `/`."
        ),
        "gemini": (
            "Berikut cara membuat REST API menggunakan FastAPI di Python. Sangat cepat dan efisien!\n\n"
            "```python\n"
            "from fastapi import FastAPI\n\n"
            "app = FastAPI()\n\n"
            "@app.get(\"/\")\n"
            "async def index():\n"
            "    return {\"hello\": \"world\"}\n"
            "```\n\n"
            "Jalankan aplikasi dengan perintah: `uvicorn main:app --reload`.\n"
            "Anda bisa langsung membuka dokumentasi otomatis di `http://127.0.0.1:8000/docs`."
        ),
        "deepseek": (
            "Untuk membuat REST API dengan Python, FastAPI adalah pilihan terbaik saat ini karena mendukung asinkron secara native.\n\n"
            "```python\n"
            "from fastapi import FastAPI\n\n"
            "app = FastAPI()\n\n"
            "@app.get(\"/api\")\n"
            "async def get_api_status():\n"
            "    return {\"api_status\": \"OK\", \"engine\": \"DeepSeek Mock\"}\n"
            "```\n\n"
            "Kelebihan utama FastAPI adalah kecepatan eksekusi tinggi serta validasi data otomatis menggunakan Pydantic."
        )
    },
    "puisi": {
        "chatgpt": (
            "Di malam sunyi berhias bintang terang,\n"
            "Secangkir kopi hangat menanti pulang.\n"
            "Baris kode ditulis tanpa bimbang,\n"
            "Mimpi indah esok hari 'kan menjelang.\n\n"
            "*(Dibuat dengan penuh perasaan oleh ChatGPT)*"
        ),
        "gemini": (
            "Cahaya mentari menyapa pagi,\n"
            "Semangat baru membakar hati.\n"
            "Teknologi maju tiada henti,\n"
            "Mengiringi langkah kita berkreasi.\n\n"
            "*(Dibuat secara ekspresif oleh Gemini)*"
        ),
        "deepseek": (
            "Layar monitor memancarkan cahaya,\n"
            "Pikiran mengembara menembus semesta.\n"
            "Algoritma terurai menyusun kata,\n"
            "Menciptakan karya indah tak terhingga.\n\n"
            "*(Dibuat secara puitis oleh DeepSeek)*"
        )
    },
    "umum": {
        "chatgpt": (
            "Kecerdasan Buatan (AI) adalah teknologi yang mensimulasikan kecerdasan manusia ke dalam mesin. "
            "ChatGPT dikembangkan oleh OpenAI menggunakan arsitektur GPT (Generative Pre-trained Transformer) "
            "yang sangat andal dalam memahami konteks percakapan manusia dan memberikan jawaban yang relevan."
        ),
        "gemini": (
            "Gemini adalah model kecerdasan buatan paling canggih dari Google. Gemini dirancang secara 'multimodal' sejak awal, "
            "artinya ia dapat memahami, mengoperasikan, dan menggabungkan berbagai jenis informasi termasuk teks, kode, gambar, audio, dan video secara bersamaan."
        ),
        "deepseek": (
            "DeepSeek adalah model bahasa besar (LLM) mutakhir yang dikembangkan oleh tim peneliti asal Tiongkok. "
            "DeepSeek terkenal dengan efisiensi komputasinya yang tinggi, performa penalaran logika matematika yang kuat, "
            "serta harga layanan API yang sangat ekonomis dibanding kompetitor lainnya."
        )
    }
}

async def generate_mock_response(prompt: str, model: str) -> str:
    """
    Menghasilkan jawaban simulasi berdasarkan kata kunci dalam prompt.
    Menambahkan delay acak agar terasa seperti memanggil API sungguhan.
    """
    prompt_lower = prompt.lower()
    
    # Deteksi jenis pertanyaan berdasarkan kata kunci
    if any(k in prompt_lower for k in ["kode", "coding", "program", "python", "html", "fastapi", "function"]):
        category = "code"
    elif any(k in prompt_lower for k in ["puisi", "sajak", "pantun", "nyanyian"]):
        category = "puisi"
    else:
        category = "umum"

    # Tentukan delay simulasi (Gemini paling cepat, DeepSeek paling lambat)
    if model == "gemini":
        delay = random.uniform(0.6, 1.2)
    elif model == "chatgpt":
        delay = random.uniform(1.2, 2.2)
    else: # deepseek
        delay = random.uniform(1.8, 3.2)
        
    await asyncio.sleep(delay)

    # Ambil respon spesifik jika ada, atau buat jawaban dinamis generik
    model_key = model.lower()
    if model_key not in ["chatgpt", "gemini", "deepseek"]:
        model_key = "gemini"

    response_text = MOCK_RESPONSES[category][model_key]
    
    # Jika pertanyaannya di luar keyword, buat respon generik yang menggabungkan prompt pengguna
    if category == "umum" and len(prompt) > 3:
        response_text = (
            f"[Mode Simulasi - {model.upper()}]\n\n"
            f"Anda bertanya: \"{prompt}\"\n\n"
            f"Ini adalah respon simulasi dari {model}. Layanan ini berjalan tanpa koneksi internet/API Key berbayar. "
            f"Untuk mengaktifkan jawaban asli dari AI, silakan masukkan API Key yang valid pada menu Pengaturan di Dashboard."
        )

    return response_text
