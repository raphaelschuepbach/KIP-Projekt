import os
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
MODEL_PATH = os.getenv("MODEL_PATH", "models/")
