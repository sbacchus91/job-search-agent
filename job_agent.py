import argparse
import sys
from datetime import datetime
from config import load_settings
from fetchers.aggregator import run_job_aggregation
import db
from emailer import send_job_email

def run_agent(send_email=True, recipient_override=None):
    print(f"=== Job Search Agent Execution [{datetime.now().isoformat()}] ===")
    settings = load_settings()
    max_email_jobs = settings.get("max_jobs_per_email", 15)
    recipient = recipient_override or settings.get("recipient_email", "sbacchus91@gmail.com")
    
    # 1. Run Aggregator
    all_matched, new_count = run_job_aggregation()
    
    # 2. Retrieve un-emailed jobs from DB sorted by match_score
    unemailed_jobs = db.get_jobs(limit=max_email_jobs, unemailed_only=True, min_score=settings.get("min_match_score", 45))
    
    if not unemailed_jobs and all_matched:
        # Fallback to top matches if all were previously emailed
        unemailed_jobs = all_matched[:max_email_jobs]
        
    print(f"[Agent] Total matching jobs found: {len(all_matched)} ({new_count} brand new). Email queue: {len(unemailed_jobs)} jobs.")
    
    email_status = "Skipped"
    email_msg = "Email delivery was disabled"
    emailed_count = 0
    
    if send_email:
        if unemailed_jobs:
            success, msg = send_job_email(unemailed_jobs, recipient_override=recipient)
            if success:
                email_status = "Success"
                email_msg = f"Sent {len(unemailed_jobs)} jobs to {recipient}"
                emailed_count = len(unemailed_jobs)
                # Mark jobs as emailed
                job_ids = [j["id"] for j in unemailed_jobs]
                db.mark_jobs_as_emailed(job_ids, datetime.now().isoformat())
            else:
                email_status = "Failed"
                email_msg = msg
        else:
            email_status = "Skipped"
            email_msg = "No new un-emailed matching jobs found today."
            
    db.log_search_run(
        jobs_found=len(all_matched),
        new_jobs=new_count,
        emailed_count=emailed_count,
        status=email_status,
        message=email_msg
    )
    
    print(f"=== Execution Complete: {email_status} - {email_msg} ===")
    return {
        "jobs_found": len(all_matched),
        "new_jobs": new_count,
        "emailed_count": emailed_count,
        "email_status": email_status,
        "email_message": email_msg,
        "jobs": unemailed_jobs
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Job Search & Email Agent")
    parser.add_argument("--run", action="store_true", help="Run job search and send daily email digest")
    parser.add_argument("--preview", action="store_true", help="Run job search and output results without emailing")
    parser.add_argument("--test-email", action="store_true", help="Send a test digest email using current configuration")
    
    args = parser.parse_args()
    
    if args.test_email:
        print("[CLI] Sending test digest email...")
        test_jobs = db.get_jobs(limit=5)
        if not test_jobs:
            print("[CLI] Fetching fresh jobs for test email...")
            run_job_aggregation()
            test_jobs = db.get_jobs(limit=5)
            
        success, msg = send_job_email(test_jobs)
        print(f"Test Email Result: {msg}")
    elif args.preview:
        res = run_agent(send_email=False)
        print(f"Preview complete. Found {res['jobs_found']} matching jobs.")
    else:
        run_agent(send_email=True)
