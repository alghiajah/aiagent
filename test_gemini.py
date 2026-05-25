import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()

async def test():
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    # Try listing models
    list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}"
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(list_url)
            print("--- List Models (v1beta) ---")
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                models = response.json().get("models", [])
                print("Available models:")
                for m in models:
                    print(f" - {m.get('name')}")
            else:
                print("Error:", response.text)
    except Exception as e:
        print("List models error:", str(e))

    # Try v1/v1beta endpoint for gemini-1.5-flash
    v1beta_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
    payload = {
        "contents": [{
            "parts": [{
                "text": "Hi, tell me a short joke."
            }]
        }]
    }
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(v1beta_url, json=payload)
            print("\n--- v1beta gemini-1.5-flash ---")
            print(f"Status: {response.status_code}")
            print(response.text)
    except Exception as e:
        print("v1beta error:", str(e))

if __name__ == "__main__":
    asyncio.run(test())
