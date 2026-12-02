
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(dotenv_path=env_path, override=True)

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY was not loaded from .env")

print("API Key loaded successfully!")

client = Groq(api_key=api_key)

models = client.models.list()

print("\nAvailable Groq models:")
for model in models.data:
    print(model.id)
