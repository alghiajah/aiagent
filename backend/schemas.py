from pydantic import BaseModel
from typing import Dict, Optional, List
from datetime import datetime

# Request untuk chat ke satu AI
class ChatRequest(BaseModel):
    prompt: str
    model: str  # 'chatgpt', 'deepseek', atau 'gemini'

# Response hasil chat
class ChatResponse(BaseModel):
    model: str
    response: str
    latency: float  # dalam detik
    is_mock: bool

# Request untuk membandingkan ketiga AI
class CompareRequest(BaseModel):
    prompt: str

# Response hasil perbandingan ketiga AI
class CompareResponse(BaseModel):
    prompt: str
    results: Dict[str, ChatResponse]

# Model response untuk riwayat percakapan dari DB
class HistoryResponse(BaseModel):
    id: int
    prompt: str
    model: str
    response: str
    latency: float
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2 (kompatibel dengan ORM)

# Request untuk mengubah API Key / Settings secara dinamis
class SettingsUpdateRequest(BaseModel):
    openrouter_key: Optional[str] = None
    openai_key: Optional[str] = None
    gemini_key: Optional[str] = None
    deepseek_key: Optional[str] = None
    force_simulation: Optional[bool] = None

# Response status koneksi AI saat ini
class StatusResponse(BaseModel):
    openai_status: str    # 'real' atau 'simulated'
    gemini_status: str    # 'real' atau 'simulated'
    deepseek_status: str  # 'real' atau 'simulated'
    force_simulation: bool
