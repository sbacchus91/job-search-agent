import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "jobs.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Table for job postings
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            company TEXT,
            location TEXT,
            url TEXT UNIQUE,
            source TEXT,
            description TEXT,
            published_date TEXT,
            match_score INTEGER,
            matched_role TEXT,
            tech_tags TEXT,
            customer_tags TEXT,
            cover_letter_path TEXT,
            emailed INTEGER DEFAULT 0,
            emailed_at TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Migration helper if column missing
    try:
        cursor.execute("ALTER TABLE jobs ADD COLUMN cover_letter_path TEXT")
    except:
        pass

    
    # Table for execution logs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS search_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            jobs_found INTEGER,
            new_jobs INTEGER,
            emailed_count INTEGER,
            status TEXT,
            message TEXT
        )
    """)
    
    conn.commit()
    conn.close()

def is_job_seen(job_url):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM jobs WHERE url = ?", (job_url,))
    row = cursor.fetchone()
    conn.close()
    return row is not None

def save_job(job_dict):
    """
    job_dict contains: id, title, company, location, url, source, description,
    published_date, match_score, matched_role, tech_tags, customer_tags
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tech_tags_str = json.dumps(job_dict.get("tech_tags", []))
    cust_tags_str = json.dumps(job_dict.get("customer_tags", []))
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO jobs (
                id, title, company, location, url, source, description,
                published_date, match_score, matched_role, tech_tags, customer_tags, cover_letter_path, emailed, emailed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job_dict["id"],
            job_dict["title"],
            job_dict.get("company", "Unknown"),
            job_dict.get("location", "Remote / Various"),
            job_dict["url"],
            job_dict.get("source", "Web"),
            job_dict.get("description", ""),
            job_dict.get("published_date", ""),
            job_dict.get("match_score", 0),
            job_dict.get("matched_role", ""),
            tech_tags_str,
            cust_tags_str,
            job_dict.get("cover_letter_path", None),
            job_dict.get("emailed", 0),
            job_dict.get("emailed_at", None)
        ))
        conn.commit()
    except Exception as e:
        print(f"Error saving job {job_dict.get('url')}: {e}")
    finally:
        conn.close()

def mark_jobs_as_emailed(job_ids, timestamp_str):
    if not job_ids:
        return
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    placeholders = ",".join("?" for _ in job_ids)
    cursor.execute(f"UPDATE jobs SET emailed = 1, emailed_at = ? WHERE id IN ({placeholders})", [timestamp_str] + list(job_ids))
    conn.commit()
    conn.close()

def get_jobs(limit=50, emailed_only=False, unemailed_only=False, min_score=0):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = "SELECT * FROM jobs WHERE match_score >= ?"
    params = [min_score]
    
    if emailed_only:
        query += " AND emailed = 1"
    elif unemailed_only:
        query += " AND emailed = 0"
        
    query += " ORDER BY match_score DESC, created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    results = []
    for row in rows:
        item = dict(row)
        try:
            item["tech_tags"] = json.loads(item["tech_tags"]) if item["tech_tags"] else []
            item["customer_tags"] = json.loads(item["customer_tags"]) if item["customer_tags"] else []
        except:
            item["tech_tags"] = []
            item["customer_tags"] = []
        results.append(item)
        
    conn.close()
    return results

def log_search_run(jobs_found, new_jobs, emailed_count, status, message):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO search_runs (jobs_found, new_jobs, emailed_count, status, message)
        VALUES (?, ?, ?, ?, ?)
    """, (jobs_found, new_jobs, emailed_count, status, message))
    conn.commit()
    conn.close()

def get_recent_runs(limit=10):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM search_runs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

init_db()
