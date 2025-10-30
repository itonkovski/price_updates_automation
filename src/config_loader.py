import json
from pathlib import Path

CONFIG_PATH = Path("config/venues.json")

def load_venues_config():
    """📂 Load venue credentials from config/venues.json"""
    try:
        with open(CONFIG_PATH) as f:
            config = json.load(f)
        venues = config.get("venues", [])
        print(f"📂 Loaded {len(venues)} venues from config")
        return venues
    except Exception as e:
        print(f"❌ Failed to load config: {e}")
        raise
