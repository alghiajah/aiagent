from sqlalchemy import Column, Integer, String, Text, Float, DateTime
from datetime import datetime
from .database import Base

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    prompt = Column(Text, nullable=False)
    model = Column(String(50), nullable=False)  # 'chatgpt', 'deepseek', 'gemini'
    response = Column(Text, nullable=False)
    latency = Column(Float, nullable=False)      # Kecepatan respon AI dalam detik
    created_at = Column(DateTime, default=datetime.utcnow)
