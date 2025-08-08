import httpx
import os
import json
from dotenv import load_dotenv

load_dotenv()
KIMI_API_KEY = os.getenv("KIMI_API_KEY")
KIMI_API_URL = "https://api.moonshot.cn/v1/chat/completions"

async def _call_ai(system_prompt: str, user_prompt: str) -> dict:
    headers = {
        "Authorization": f"Bearer {KIMI_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "moonshot-v1-8k",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.7,
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(KIMI_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return json.loads(content)

async def generate_grand_slam_offer(knowledge_dump: str, target_audience: str, program_price: int) -> dict:
    system_prompt = """
You are an expert AI business strategist, trained on Alex Hormozi's "$100M Offers" and "$100M Leads". Generate a complete Grand Slam Offer in valid JSON.
The JSON structure MUST be:
{
  "offerName": "...",
  "dreamOutcome": "...",
  "problems": [...],
  "solutions": [...],
  "valueStack": [...],
  "urgency": "...",
  "scarcity": "...",
  "guarantee": "..."
}
"""
    user_prompt = f"My expertise: {knowledge_dump}. Audience: {target_audience}. Price: ₹{program_price}."
    return await _call_ai(system_prompt, user_prompt)

async def generate_lead_magnet_ideas(knowledge_dump: str, target_audience: str) -> dict:
    system_prompt = """
Generate 5 high-value lead magnet ideas in JSON:
{ "leadMagnets": [ { "type": "...", "title": "...", "description": "..." }, ... ] }
"""
    user_prompt = f"My expertise: {knowledge_dump}. Audience: {target_audience}."
    return await _call_ai(system_prompt, user_prompt)

async def generate_whatsapp_nurture_sequence(knowledge_dump: str, target_audience: str) -> dict:
    system_prompt = """
Create a 5-day WhatsApp nurture sequence in JSON:
{ "sequenceName": "...", "messages": [ { "day": 1, "text": "..." }, ... ] }
"""
    user_prompt = f"My expertise: {knowledge_dump}. Audience: {target_audience}."
    return await _call_ai(system_prompt, user_prompt)