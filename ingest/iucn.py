"""One small helper to call the IUCN Red List API politely."""
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL = "https://api.iucnredlist.org/api/v4"
TOKEN = os.environ["IUCN_API_TOKEN"]  # KeyError at once if missing, not a 403 later
PAUSE_SECONDS = 0.6

def get(path, params=None):
    """GET one API path. Retry upto 3 times if the sever is busy."""
    
    for attempt in range(1,4):
        time.sleep(PAUSE_SECONDS)
        response = requests.get(
            f"{BASE_URL}/{path}",
            params=params,
            headers={"Authorization": TOKEN, "Accept": "application/json"},
            timeout=60,
        )
    
        if response.status_code in (429, 500, 502, 503, 504):
            print(f" busy ({response.status_code}), waiting {10 * attempt} seconds")
            time.sleep(10 * attempt)
            continue
        response.raise_for_status()
        return response
    raise RuntimeError(f"Gave up on {path} after 3 attempts.")
