import requests
import hashlib

REMOTEOK_URL = "https://remoteok.com/api"

def fetch_remoteok_jobs():
    jobs = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(REMOTEOK_URL, headers=headers, timeout=12)
        if resp.status_code == 200:
            data = resp.json()
            # First element is legal disclaimer/info object
            items = [item for item in data if isinstance(item, dict) and "position" in item]
            for item in items:
                title = item.get("position", "")
                company = item.get("company", "RemoteOK")
                url = item.get("url", item.get("apply_url", ""))
                if not url and item.get("id"):
                    url = f"https://remoteok.com/remote-jobs/{item.get('id')}"
                
                description = item.get("description", "")
                tags = item.get("tags", [])
                full_desc = f"{description} Tags: {', '.join(tags)}"
                
                job_id = hashlib.md5(f"remoteok_{url}_{title}".encode('utf-8')).hexdigest()
                
                jobs.append({
                    "id": job_id,
                    "title": title,
                    "company": company,
                    "location": "Remote",
                    "url": url,
                    "source": "RemoteOK",
                    "description": full_desc,
                    "published_date": item.get("date", "")
                })
    except Exception as e:
        print(f"Error fetching from RemoteOK: {e}")
        
    return jobs
