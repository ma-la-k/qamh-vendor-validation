import os, json, time, logging
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import ValidationError
from .schema import SupplierExtraction

load_dotenv()
CONFIG=json.loads(Path("config.json").read_text(encoding="utf-8"))
CLIENT=Groq(api_key=os.getenv("GROQ_API_KEY"), timeout=CONFIG.get("timeout",45))

def extract_registration(text, prompt_version="extract_v2"):
    prompt=Path(f"prompts/{prompt_version}.txt").read_text(encoding="utf-8")
    started=time.time()
    response=CLIENT.chat.completions.create(
        model=CONFIG["model"],
        temperature=0,
        response_format={"type":"json_object"},
        messages=[{"role":"system","content":prompt+"\nReturn all schema keys. Use null for missing strings and [] for lists."},{"role":"user","content":text}]
    )
    raw=response.choices[0].message.content
    data=SupplierExtraction.model_validate_json(raw)
    usage=response.usage
    return data.model_dump(), {"input_tokens":getattr(usage,"prompt_tokens",0),"output_tokens":getattr(usage,"completion_tokens",0),"latency_ms":int((time.time()-started)*1000),"model":CONFIG["model"]}
