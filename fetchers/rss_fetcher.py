import requests
from bs4 import BeautifulSoup
import hashlib

RSS_FEEDS = [
    {"name": "WeWorkRemotely Management & Sales", "url": "https://weworkremotely.com/categories/remote-management-and-finance-jobs.rss"},
    {"name": "WeWorkRemotely Engineering", "url": "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss"},
    {"name": "WeWorkRemotely DevOps & Sysadmin", "url": "https://weworkremotely.com/categories/remote-devops-and-sysadmin-jobs.rss"},
    {"name": "WeWorkRemotely Customer Support", "url": "https://weworkremotely.com/categories/remote-customer-support-jobs.rss"},
]

def fetch_rss_jobs():
    jobs = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    for feed in RSS_FEEDS:
        try:
            resp = requests.get(feed["url"], headers=headers, timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.content, "xml")
                if not soup.find("item"):
                    soup = BeautifulSoup(resp.content, "html.parser")
                
                items = soup.find_all("item")
                for item in items:
                    title_elem = item.find("title")
                    link_elem = item.find("link")
                    desc_elem = item.find("description")
                    pub_elem = item.find("pubDate")
                    
                    title = title_elem.text.strip() if title_elem else ""
                    url = link_elem.text.strip() if link_elem else ""
                    desc = desc_elem.text.strip() if desc_elem else ""
                    pub_date = pub_elem.text.strip() if pub_elem else ""
                    
                    # Title on WWR often has "Company: Position"
                    company = "Remote Company"
                    if ":" in title:
                        parts = title.split(":", 1)
                        company = parts[0].strip()
                        title = parts[1].strip()
                        
                    if title and url:
                        job_id = hashlib.md5(f"rss_{url}_{title}".encode('utf-8')).hexdigest()
                        jobs.append({
                            "id": job_id,
                            "title": title,
                            "company": company,
                            "location": "Remote",
                            "url": url,
                            "source": feed["name"],
                            "description": desc,
                            "published_date": pub_date
                        })
        except Exception as e:
            print(f"Error reading RSS feed {feed['name']}: {e}")
            
    return jobs
