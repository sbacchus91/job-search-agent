from flask import Flask, render_template, jsonify, request
import db
from config import load_settings, save_settings
from job_agent import run_agent
from emailer import send_job_email
import threading
from datetime import datetime

app = Flask(__name__)

# State lock for running searches
search_lock = threading.Lock()
is_searching = False

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/jobs", methods=["GET"])
def api_get_jobs():
    min_score = request.args.get("min_score", type=int, default=0)
    emailed_only = request.args.get("emailed_only", type=bool, default=False)
    unemailed_only = request.args.get("unemailed_only", type=bool, default=False)
    limit = request.args.get("limit", type=int, default=100)
    
    jobs = db.get_jobs(limit=limit, emailed_only=emailed_only, unemailed_only=unemailed_only, min_score=min_score)
    return jsonify({"success": True, "count": len(jobs), "jobs": jobs})

@app.route("/api/search", methods=["POST"])
def api_trigger_search():
    global is_searching
    data = request.json or {}
    send_email_now = data.get("send_email", False)
    
    if is_searching:
        return jsonify({"success": False, "message": "A job search is already running."}), 409
        
    def worker():
        global is_searching
        with search_lock:
            is_searching = True
            try:
                run_agent(send_email=send_email_now)
            except Exception as e:
                print(f"Error in async search worker: {e}")
            finally:
                is_searching = False
                
    t = threading.Thread(target=worker)
    t.start()
    
    return jsonify({
        "success": True,
        "message": f"Job search started in background (Send Email: {send_email_now})."
    })

@app.route("/api/status", methods=["GET"])
def api_get_status():
    recent_runs = db.get_recent_runs(limit=5)
    return jsonify({
        "success": True,
        "is_searching": is_searching,
        "recent_runs": recent_runs
    })

@app.route("/api/cover-letter/<job_id>", methods=["GET"])
def api_get_cover_letter(job_id):
    conn = db.sqlite3.connect(db.DB_PATH)
    conn.row_factory = db.sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return jsonify({"success": False, "message": "Job not found"}), 404
        
    job = dict(row)
    cl_path = job.get("cover_letter_path")
    
    if not cl_path or not db.Path(cl_path).exists():
        # Fallback generate cover letter on demand if missing
        from cover_letter_generator import generate_cover_letter
        try:
            job["tech_tags"] = db.json.loads(job["tech_tags"]) if job.get("tech_tags") else []
            job["customer_tags"] = db.json.loads(job["customer_tags"]) if job.get("customer_tags") else []
        except:
            job["tech_tags"] = []
            job["customer_tags"] = []
        cl_path = generate_cover_letter(job)
        db.save_job(job)

    try:
        with open(cl_path, "r", encoding="utf-8") as f:
            content = f.read()
        return jsonify({
            "success": True,
            "job_id": job_id,
            "title": job.get("title"),
            "company": job.get("company"),
            "path": cl_path,
            "content": content
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Error reading cover letter: {e}"}), 500

@app.route("/api/send-email", methods=["POST"])

def api_send_email_now():
    settings = load_settings()
    recipient = settings.get("recipient_email", "sbacchus91@gmail.com")
    jobs = db.get_jobs(limit=settings.get("max_jobs_per_email", 15), min_score=settings.get("min_match_score", 45))
    
    if not jobs:
        return jsonify({"success": False, "message": "No jobs available in database to email."})
        
    success, msg = send_job_email(jobs, recipient)
    if success:
        job_ids = [j["id"] for j in jobs]
        db.mark_jobs_as_emailed(job_ids, datetime.now().isoformat())
        db.log_search_run(
            jobs_found=len(jobs),
            new_jobs=0,
            emailed_count=len(jobs),
            status="Success",
            message=f"Manual email sent to {recipient}"
        )
    return jsonify({"success": success, "message": msg})

@app.route("/api/settings", methods=["GET", "POST"])
def api_settings():
    if request.method == "POST":
        new_data = request.json or {}
        if "target_roles" in new_data and isinstance(new_data["target_roles"], str):
            new_data["target_roles"] = [r.strip() for r in new_data["target_roles"].split(",") if r.strip()]
        if "keywords_technical" in new_data and isinstance(new_data["keywords_technical"], str):
            new_data["keywords_technical"] = [k.strip() for k in new_data["keywords_technical"].split(",") if k.strip()]
        if "keywords_customer" in new_data and isinstance(new_data["keywords_customer"], str):
            new_data["keywords_customer"] = [k.strip() for k in new_data["keywords_customer"].split(",") if k.strip()]
            
        success = save_settings(new_data)
        return jsonify({"success": success, "settings": load_settings()})
    else:
        return jsonify({"success": True, "settings": load_settings()})

if __name__ == "__main__":
    print("Starting Web Control Dashboard at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
