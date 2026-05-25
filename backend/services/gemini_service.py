import time
import httpx
import os
from .mock_service import generate_mock_response

async def query_gemini(prompt: str, api_key: str = None, force_simulation: bool = False):
    start_time = time.time()
    
    # Ambil key dari argumen, GEMINI_API_KEY, atau OPENROUTER_API_KEY
    key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    
    # Jika dipaksa simulasi atau API Key tidak ada, gunakan layanan simulasi
    if force_simulation or not key or key.strip() == "":
        response_text = await generate_mock_response(prompt, "gemini")
        latency = time.time() - start_time
        return {
            "model": "Gemini 1.5 Flash (Simulated)",
            "response": response_text,
            "latency": round(latency, 2),
            "is_mock": True
        }

    # Jika key diawali dengan AIzaSy, gunakan Google Gemini API langsung
    if key.strip().startswith("AIzaSy"):
        model_candidates = [
            "gemini-2.5-flash",
            "gemini-2.0-flash"
        ]
        
        for model_id in model_candidates:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={key.strip()}"
            payload = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }]
            }
            try:
                async with httpx.AsyncClient(timeout=20.0) as client:
                    response = await client.post(url, json=payload)
                    if response.status_code == 200:
                        data = response.json()
                        response_text = data["candidates"][0]["content"]["parts"][0]["text"]
                        latency = time.time() - start_time
                        return {
                            "model": f"Gemini ({model_id})",
                            "response": response_text,
                            "latency": round(latency, 2),
                            "is_mock": False
                        }
            except Exception as e:
                # Lanjutkan ke kandidat berikutnya
                continue
                
        # Jika semua kandidat gagal, gunakan simulasi
        mock_text = await generate_mock_response(prompt, "gemini")
        latency = time.time() - start_time
        return {
            "model": "Gemini (Direct Failed)",
            "response": mock_text,
            "latency": round(latency, 2),
            "is_mock": True
        }
        
    # Endpoint OpenRouter API (Fallback jika bukan native Gemini key)
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {key}",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "AI Aggregator Hub"
    }
    model_candidates = [
        "google/gemini-2.0-flash-001",
        "google/gemini-1.5-flash"
    ]
    
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            for model_id in model_candidates:
                payload = {
                    "model": model_id,
                    "messages": [{"role": "user", "content": prompt}]
                }
                response = await client.post(url, json=payload, headers=headers)

                if response.status_code == 200:
                    data = response.json()
                    response_text = data["choices"][0]["message"]["content"]
                    latency = time.time() - start_time
                    return {
                        "model": "Gemini Flash (via OpenRouter)",
                        "response": response_text,
                        "latency": round(latency, 2),
                        "is_mock": False
                    }

            mock_text = await generate_mock_response(prompt, "gemini")
            latency = time.time() - start_time
            return {
                "model": "Gemini Flash (OpenRouter Failed)",
                "response": mock_text,
                "latency": round(latency, 2),
                "is_mock": True
            }
    except Exception as e:
        mock_text = await generate_mock_response(prompt, "gemini")
        latency = time.time() - start_time
        return {
            "model": "Gemini Flash (Error)",
            "response": mock_text,
            "latency": round(latency, 2),
            "is_mock": True
        }
