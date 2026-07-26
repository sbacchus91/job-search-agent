import requests
from bs4 import BeautifulSoup
import hashlib
import urllib.parse
from config import load_settings

def fetch_search_jobs():
    """
    Scrapes targeted search job lists for specific role terms using public search endpoints.
    """
    settings = load_settings()
    roles = settings.get("target_roles", ["Solutions Architect", "Solutions Engineer", "Technical Account Manager"])
    
    jobs = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    # We query targeted endpoints for top roles
    for role in roles[:4]:  # Top target roles
        try:
            query = f"{role} remote software"
            encoded_query = urllib.parse.quote(query)
            
            # Example API: Remotive public API for specific query
            remotive_url = f"https://remotive.com/api/remote-jobs?search={encoded_query}"
            resp = requests.get(remotive_url, headers=headers, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                items = data.get("jobs", [])
                for item in items:
                    t = item.get("title", "")
                    c = item.get("company_name", "Remotive")
                    u = item.get("url", "")
                    l = item.get("candidate_required_location", "Remote")
                    d = item.get("description", "")
                    
                    job_id = hashlib.md5(f"remotive_{u}_{t}".encode('utf-8')).hexdigest()
                    
                    jobs.append({
                        "id": job_id,
                        "title": t,
                        "company": c,
                        "location": l,
                        "url": u,
                        "source": "Remotive API",
                        "description": d,
                        "published_date": item.get("publication_date", "")
                    })
        except Exception as e:
            print(f"Error querying search API for {role}: {e}")
            
    return jobs
