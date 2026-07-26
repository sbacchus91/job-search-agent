import time
import schedule
from datetime import datetime
from config import load_settings
from job_agent import run_agent

def scheduled_job():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled daily job search...")
    try:
        run_agent(send_email=True)
    except Exception as e:
        print(f"Error executing scheduled daily job: {e}")

def start_scheduler():
    settings = load_settings()
    target_time = settings.get("schedule_time", "08:00")
    
    print(f"=== Starting Job Agent Daily Scheduler ===")
    print(f"Target daily run time: {target_time}")
    print(f"Target recipient: {settings.get('recipient_email', 'sbacchus91@gmail.com')}")
    print("Press Ctrl+C to stop.\n")
    
    schedule.every().day.at(target_time).do(scheduled_job)
    
    # Also optionally run an initial check
    print("Running initial search check on startup...")
    scheduled_job()
    
    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    start_scheduler()
