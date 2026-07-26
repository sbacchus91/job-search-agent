import requests
import hashlib

ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"

def fetch_arbeitnow_jobs():
    jobs = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        resp = requests.get(ARBEITNOW_URL, headers=headers, timeout=12)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("data", [])
            for item in items:
                title = item.get("title", "")
                company = item.get("company_name", "Arbeitnow")
                url = item.get("url", "")
                location = item.get("location", "Remote / Various")
                description = item.get("description", "")
                tags = item.get("tags", [])
                full_desc = f"{description} Tags: {', '.join(tags)}"
                
                job_id = hashlib.md5(f"arbeitnow_{url}_{title}".encode('utf-8')).hexdigest()
                
                jobs.append({
                    "id": job_id,
                    "title": title,
                    "company": company,
                    "location": location,
                    "url": url,
                    "source": "Arbeitnow",
                    "description": full_desc,
                    "published_date": item.get("created_at", "")
                })
    except Exception as e:
        print(f"Error fetching from Arbeitnow: {e}")
        
    return jobs
