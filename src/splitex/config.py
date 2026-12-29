import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]

load_dotenv(RAIZ / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
RUTA_DATOS = Path(os.getenv("RUTA_DATOS", RAIZ / "data" / "splitex.json"))
URL_GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai/"
MODELO = os.getenv("MODELO", "gemini-3.5-flash-lite")
URL_DIVISAS = "https://mcp.frankfurter.dev/"