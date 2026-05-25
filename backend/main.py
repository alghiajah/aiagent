import os
import asyncio
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from typing import List

# Import local modules
from .database import engine, Base, get_db
from .models import ChatHistory
from .schemas import (
    ChatRequest, ChatResponse,
    CompareRequest, CompareResponse,
    HistoryResponse, SettingsUpdateRequest, StatusResponse
)
from .services import query_openai, query_gemini, query_deepseek

# Muat environment variables dari file .env
load_dotenv()

# Buat tabel database secara otomatis jika belum ada
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Aggregator API",
    description="API untuk membandingkan ChatGPT, DeepSeek, dan Gemini secara paralel via OpenRouter.",
    version="1.0.0"
)

# Konfigurasi CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# State global aplikasi untuk menyimpan API Keys dan status simulasi
APP_SETTINGS = {
    "openrouter_key": os.getenv("OPENROUTER_API_KEY", ""),
    "openai_key": os.getenv("OPENAI_API_KEY", ""),
    "gemini_key": os.getenv("GEMINI_API_KEY", ""),
    "deepseek_key": os.getenv("DEEPSEEK_API_KEY", ""),
    "force_simulation": os.getenv("FORCE_SIMULATION", "true").lower() == "true"
}

def get_model_status(model_name: str) -> str:
    """Helper untuk cek apakah model berjalan di mode Real atau Simulasi"""
    if APP_SETTINGS["force_simulation"]:
        return "simulated"
    
    # Periksa key spesifik model, atau fallback ke openrouter_key
    key = APP_SETTINGS.get(f"{model_name}_key") or APP_SETTINGS.get("openrouter_key")
    return "real" if key and key.strip() != "" else "simulated"

@app.get("/api/status", response_model=StatusResponse)
def get_status():
    """Mendapatkan status koneksi AI saat ini"""
    return StatusResponse(
        openai_status=get_model_status("openai"),
        gemini_status=get_model_status("gemini"),
        deepseek_status=get_model_status("deepseek"),
        force_simulation=APP_SETTINGS["force_simulation"]
    )

@app.post("/api/settings", response_model=StatusResponse)
def update_settings(payload: SettingsUpdateRequest):
    """Mengubah API Key secara dinamis"""
    if payload.openrouter_key is not None:
        APP_SETTINGS["openrouter_key"] = payload.openrouter_key
    if payload.openai_key is not None:
        APP_SETTINGS["openai_key"] = payload.openai_key
    if payload.gemini_key is not None:
        APP_SETTINGS["gemini_key"] = payload.gemini_key
    if payload.deepseek_key is not None:
        APP_SETTINGS["deepseek_key"] = payload.deepseek_key
    if payload.force_simulation is not None:
        APP_SETTINGS["force_simulation"] = payload.force_simulation
        
    return get_status()

@app.post("/api/chat", response_model=ChatResponse)
async def chat_single(payload: ChatRequest, db: Session = Depends(get_db)):
    """Mengirim pertanyaan ke satu model AI tertentu dan menyimpan ke riwayat database"""
    prompt = payload.prompt
    model = payload.model.lower()
    
    if model == "chatgpt":
        result = await query_openai(
            prompt, 
            api_key=APP_SETTINGS["openai_key"] or APP_SETTINGS["openrouter_key"], 
            force_simulation=APP_SETTINGS["force_simulation"]
        )
    elif model == "gemini":
        result = await query_gemini(
            prompt, 
            api_key=APP_SETTINGS["gemini_key"] or APP_SETTINGS["openrouter_key"], 
            force_simulation=APP_SETTINGS["force_simulation"]
        )
    elif model == "deepseek":
        result = await query_deepseek(
            prompt, 
            api_key=APP_SETTINGS["deepseek_key"] or APP_SETTINGS["openrouter_key"], 
            force_simulation=APP_SETTINGS["force_simulation"]
        )
    else:
        raise HTTPException(status_code=400, detail="Model tidak valid. Pilih: chatgpt, gemini, atau deepseek.")

    # Simpan hasil obrolan ke database SQLite
    db_history = ChatHistory(
        prompt=prompt,
        model=result["model"],
        response=result["response"],
        latency=result["latency"]
    )
    db.add(db_history)
    db.commit()
    db.refresh(db_history)
    
    return ChatResponse(
        model=result["model"],
        response=result["response"],
        latency=result["latency"],
        is_mock=result["is_mock"]
    )

@app.post("/api/compare", response_model=CompareResponse)
async def chat_compare(payload: CompareRequest, db: Session = Depends(get_db)):
    """
    Mengirim pertanyaan ke ketiga model AI secara paralel.
    Menampilkan perbandingan performa asli dan latency.
    """
    prompt = payload.prompt
    
    # Jalankan pemanggilan ketiga API secara bersamaan
    tasks = [
        query_openai(prompt, api_key=APP_SETTINGS["openai_key"] or APP_SETTINGS["openrouter_key"], force_simulation=APP_SETTINGS["force_simulation"]),
        query_gemini(prompt, api_key=APP_SETTINGS["gemini_key"] or APP_SETTINGS["openrouter_key"], force_simulation=APP_SETTINGS["force_simulation"]),
        query_deepseek(prompt, api_key=APP_SETTINGS["deepseek_key"] or APP_SETTINGS["openrouter_key"], force_simulation=APP_SETTINGS["force_simulation"])
    ]
    
    results = await asyncio.gather(*tasks)
    
    gpt_res, gemini_res, deepseek_res = results
    
    # Simpan riwayat masing-masing AI ke database
    for res in results:
        db_history = ChatHistory(
            prompt=prompt,
            model=res["model"],
            response=res["response"],
            latency=res["latency"]
        )
        db.add(db_history)
    
    db.commit()
    
    return CompareResponse(
        prompt=prompt,
        results={
            "chatgpt": ChatResponse(
                model=gpt_res["model"],
                response=gpt_res["response"],
                latency=gpt_res["latency"],
                is_mock=gpt_res["is_mock"]
            ),
            "gemini": ChatResponse(
                model=gemini_res["model"],
                response=gemini_res["response"],
                latency=gemini_res["latency"],
                is_mock=gemini_res["is_mock"]
            ),
            "deepseek": ChatResponse(
                model=deepseek_res["model"],
                response=deepseek_res["response"],
                latency=deepseek_res["latency"],
                is_mock=deepseek_res["is_mock"]
            )
        }
    )

@app.get("/api/history", response_model=List[HistoryResponse])
def get_history(limit: int = 50, db: Session = Depends(get_db)):
    """Mengambil riwayat percakapan terbaru dari database"""
    history = db.query(ChatHistory).order_by(ChatHistory.created_at.desc()).limit(limit).all()
    return history

# Pastikan folder static ada sebelum melakukan mount
os.makedirs("backend/static", exist_ok=True)

# Mount folder static ke path utama ('/') agar file HTML/CSS/JS bisa langsung diakses
app.mount("/", StaticFiles(directory="backend/static", html=True), name="static")
