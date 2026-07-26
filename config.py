import os
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
SETTINGS_FILE = BASE_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "recipient_email": "sbacchus91@gmail.com",
    "sender_email": os.getenv("SENDER_EMAIL", ""),
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", 587)),
    "smtp_username": os.getenv("SMTP_USERNAME", ""),
    "smtp_password": os.getenv("SMTP_PASSWORD", ""),
    "target_roles": [
        "Solutions Architect",
        "Solutions Engineer",
        "Technical Account Manager",
        "Sales Engineer",
        "Technical Solutions Consultant",
        "Customer Solutions Engineer",
        "Forward Deployed Engineer",
        "Enterprise Solutions Architect",
        "Pre-Sales Engineer",
        "Partner Solutions Architect"
    ],
    "keywords_technical": [
        "cloud", "aws", "azure", "gcp", "architecture", "system design",
        "api", "rest", "graphql", "python", "javascript", "typescript",
        "kubernetes", "docker", "microservices", "sql", "nosql",
        "devops", "security", "saas", "infrastructure"
    ],
    "keywords_customer": [
        "client", "customer", "pre-sales", "post-sales", "presentation",
        "stakeholder", "demo", "proof of concept", "poc", "technical account",
        "relationship", "advisory", "workshop", "consulting", "discovery",
        "onboarding", "customer success", "value proposition"
    ],
    "search_frequency": "daily",  # daily, twice_daily, weekly
    "schedule_time": "08:00",
    "min_match_score": 50,
    "max_jobs_per_email": 15,
    "include_remote": True,
    "target_locations": ["New York", "NYC", "NY", "Remote (US)", "United States"],
    "allowed_regions_only": True
}


def load_settings():
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                merged = DEFAULT_SETTINGS.copy()
                merged.update(data)
                return merged
        except Exception as e:
            print(f"Error reading settings.json: {e}")
    return DEFAULT_SETTINGS.copy()

def save_settings(settings_dict):
    try:
        current = load_settings()
        current.update(settings_dict)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(current, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving settings.json: {e}")
        return False
