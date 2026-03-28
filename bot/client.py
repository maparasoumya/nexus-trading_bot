import os
from dotenv import load_dotenv

load_dotenv()

def get_keys():
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")

    if not api_key or not api_secret:
        raise ValueError("API_KEY or API_SECRET missing in .env")

    return api_key, api_secret