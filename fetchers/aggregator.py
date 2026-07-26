import traceback
from fetchers.remoteok import fetch_remoteok_jobs
from fetchers.arbeitnow import fetch_arbeitnow_jobs
from fetchers.rss_fetcher import fetch_rss_jobs
from fetchers.custom_scraper import fetch_search_jobs
from matcher import evaluate_job
from cover_letter_generator import generate_cover_letter
import db
from config import load_settings

def run_job_aggregation():
    settings = load_settings()
    min_score = settings.get("min_match_score", 45)
    
    print("[Aggregator] Starting multi-source job fetch...")
    raw_jobs = []
    
    # 1. Fetch RemoteOK
    try:
        rok_jobs = fetch_remoteok_jobs()
        print(f"[Aggregator] RemoteOK fetched: {len(rok_jobs)} listings")
        raw_jobs.extend(rok_jobs)
    except Exception as e:
        print(f"[Aggregator] RemoteOK fetch failed: {e}")
        
    # 2. Fetch Arbeitnow
    try:
        an_jobs = fetch_arbeitnow_jobs()
        print(f"[Aggregator] Arbeitnow fetched: {len(an_jobs)} listings")
        raw_jobs.extend(an_jobs)
    except Exception as e:
        print(f"[Aggregator] Arbeitnow fetch failed: {e}")
        
    # 3. Fetch RSS Feeds
    try:
        rss_jobs = fetch_rss_jobs()
        print(f"[Aggregator] RSS Feeds fetched: {len(rss_jobs)} listings")
        raw_jobs.extend(rss_jobs)
    except Exception as e:
        print(f"[Aggregator] RSS fetch failed: {e}")

    # 4. Fetch Targeted Search APIs
    try:
        search_jobs = fetch_search_jobs()
        print(f"[Aggregator] Search API fetched: {len(search_jobs)} listings")
        raw_jobs.extend(search_jobs)
    except Exception as e:
        print(f"[Aggregator] Search API fetch failed: {e}")
        
    print(f"[Aggregator] Total raw listings collected: {len(raw_jobs)}")
    
    processed_count = 0
    new_jobs_count = 0
    evaluated_jobs = []
    seen_keys = set()
    
    for job in raw_jobs:
        title = job.get("title", "").strip()
        url = job.get("url", "").strip()
        company = job.get("company", "").strip()
        
        if not title or not url:
            continue
            
        dedup_key = f"{company.lower()}_{title.lower()}"
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        
        # Evaluate relevance & match score
        eval_result = evaluate_job(title, job.get("description", ""), company, job.get("location", ""))
        
        match_score = eval_result["match_score"]
        if match_score < min_score:
            continue
            
        job["match_score"] = match_score
        job["matched_role"] = eval_result["matched_role"]
        job["tech_tags"] = eval_result["tech_tags"]
        job["customer_tags"] = eval_result["customer_tags"]
        
        # Automatically generate cover letter for this matching job
        cl_path = generate_cover_letter(job)
        job["cover_letter_path"] = cl_path
        
        is_already_in_db = db.is_job_seen(url)
        if not is_already_in_db:
            new_jobs_count += 1
            
        db.save_job(job)
        evaluated_jobs.append(job)
        processed_count += 1
        
    print(f"[Aggregator] Aggregation complete. Found {len(evaluated_jobs)} matching jobs ({new_jobs_count} new) with cover letters generated.")
    return evaluated_jobs, new_jobs_count

