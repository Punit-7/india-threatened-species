import os

from dotenv import load_dotenv

load_dotenv()
token = os.environ["IUCN_API_TOKEN"]
print(f"Token starts {token[:4]}..., {len(token)} characters")
