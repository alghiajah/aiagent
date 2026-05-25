import time
import httpx
import os
from .mock_service import generate_mock_response

async def query_openai(prompt: str, api_key: str = None, force_simulation: bool = False):
    start_time = time.time()
    
    # Ambil key dari argumen, OPENAI_API_KEY, atau OPENROUTER_API_KEY
    key = api_key or os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    
    # Jika dipaksa simulasi atau API Key tidak ada, gunakan layanan simulasi
    if force_simulation or not key or key.strip() == "":
        response_text = await generate_mock_response(prompt, "chatgpt")
        latency = time.time() - start_time
        return {
            "model": "ChatGPT (gpt-4o-mini) (Simulated)",
            "response": response_text,
            "latency": round(latency, 2),
            "is_mock": True
        }
        
    # Tentukan apakah ini key OpenAI asli atau OpenRouter
    key_clean = key.strip()
    is_direct_openai = key_clean.startswith("sk-") and not key_clean.startswith("sk-or-")
    
    if is_direct_openai:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key_clean}"
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        model_name = "ChatGPT (gpt-4o-mini)"
    else:
        # Endpoint OpenRouter API
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key_clean}",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "AI Aggregator Hub"
        }
        payload = {
            "model": "openai/gpt-4o-mini",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        model_name = "ChatGPT (gpt-4o-mini via OpenRouter)"
    
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                response_text = data["choices"][0]["message"]["content"]
                latency = time.time() - start_time
                return {
                    "model": model_name,
                    "response": response_text,
                    "latency": round(latency, 2),
                    "is_mock": False
                }
            else:
                print(f"OpenAI API error: Status {response.status_code}, Response: {response.text}")
                mock_text = await generate_mock_response(prompt, "chatgpt")
                latency = time.time() - start_time
                return {
                    "model": f"{model_name} (Failed)",
                    "response": mock_text,
                    "latency": round(latency, 2),
                    "is_mock": True
                }
    except Exception as e:
        print(f"OpenAI API Exception: {e}")
        mock_text = await generate_mock_response(prompt, "chatgpt")
        latency = time.time() - start_time
        return {
            "model": f"{model_name} (Error)",
            "response": mock_text,
            "latency": round(latency, 2),
            "is_mock": True
        }
