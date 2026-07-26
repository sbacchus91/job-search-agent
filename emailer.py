import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from config import load_settings

def generate_job_digest_html(jobs, recipient_email):
    today_str = datetime.now().strftime("%B %d, %Y")
    job_count = len(jobs)
    
    cards_html = ""
    for job in jobs:
        score = job.get("match_score", 0)
        
        score_color = "#10b981" if score >= 80 else "#3b82f6" if score >= 60 else "#8b5cf6"
        
        tech_tags_html = "".join([
            f'<span style="background-color: rgba(59, 130, 246, 0.15); color: #60a5fa; font-size: 11px; font-weight: 600; padding: 4px 8px; border-radius: 4px; margin-right: 6px; display: inline-block; margin-bottom: 4px;">{t}</span>'
            for t in job.get("tech_tags", [])
        ])
        
        cust_tags_html = "".join([
            f'<span style="background-color: rgba(16, 185, 129, 0.15); color: #34d399; font-size: 11px; font-weight: 600; padding: 4px 8px; border-radius: 4px; margin-right: 6px; display: inline-block; margin-bottom: 4px;">{t}</span>'
            for t in job.get("customer_tags", [])
        ])
        
        role_badge = f'<span style="background-color: #1f2937; color: #e5e7eb; font-size: 11px; padding: 3px 8px; border-radius: 4px; margin-left: 8px;">{job.get("matched_role", "")}</span>' if job.get("matched_role") else ""
        
        cards_html += f"""
        <div style="background-color: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 20px; margin-bottom: 16px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
                <div>
                    <h3 style="margin: 0 0 6px 0; font-size: 18px; color: #f8fafc;">
                        <a href="{job.get('url')}" target="_blank" style="color: #60a5fa; text-decoration: none;">{job.get('title')}</a>
                    </h3>
                    <p style="margin: 0; color: #94a3b8; font-size: 14px;">
                        <strong style="color: #cbd5e1;">{job.get('company', 'Unknown')}</strong> &bull; {job.get('location', 'Remote')}
                        {role_badge}
                    </p>
                </div>
                <div style="background-color: {score_color}; color: #ffffff; font-weight: 700; font-size: 12px; padding: 4px 10px; border-radius: 20px; white-space: nowrap;">
                    {score}% Match
                </div>
            </div>
            
            <div style="margin-top: 12px; margin-bottom: 14px;">
                {tech_tags_html}
                {cust_tags_html}
            </div>
            
            <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid #334155; padding-top: 12px; margin-top: 12px;">
                <span style="color: #64748b; font-size: 12px;">Source: {job.get('source', 'Web')}</span>
                <a href="{job.get('url')}" target="_blank" style="background-color: #2563eb; color: #ffffff; text-decoration: none; padding: 8px 16px; font-weight: 600; font-size: 13px; border-radius: 6px; display: inline-block;">View & Apply &rarr;</a>
            </div>
        </div>
        """
        
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Daily Job Search Digest</title>
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #0f172a; color: #f8fafc; margin: 0; padding: 24px;">
        <div style="max-width: 680px; margin: 0 auto; background-color: #0f172a;">
            
            <!-- Header -->
            <div style="background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%); border: 1px solid #312e81; padding: 28px 24px; border-radius: 16px; margin-bottom: 24px; text-align: center;">
                <div style="display: inline-block; background-color: rgba(99, 102, 241, 0.2); border: 1px solid rgba(129, 140, 248, 0.3); border-radius: 20px; padding: 4px 14px; font-size: 12px; font-weight: 600; color: #a5b4fc; margin-bottom: 12px;">
                    Daily Job Digest &bull; {today_str}
                </div>
                <h1 style="margin: 0 0 10px 0; font-size: 26px; color: #ffffff;">Software Solutions & Technical Account Jobs</h1>
                <p style="margin: 0; color: #94a3b8; font-size: 15px;">
                    Found <strong style="color: #38bdf8;">{job_count} top matching opportunities</strong> today for Solutions Architect, Solutions Engineer, and Technical Account Manager roles.
                </p>
            </div>
            
            <!-- Job List -->
            <div>
                {cards_html if cards_html else '<div style="text-align:center; padding: 40px; color: #64748b;">No new job matches found today. Check back tomorrow!</div>'}
            </div>
            
            <!-- Footer -->
            <div style="text-align: center; border-top: 1px solid #1e293b; padding-top: 20px; margin-top: 32px; color: #64748b; font-size: 13px;">
                <p style="margin: 0 0 8px 0;">Sent automatically to <strong>{recipient_email}</strong> by your AI Job Search Agent.</p>
                <p style="margin: 0;">To update keywords, target roles, or schedule, open your local Web Control Dashboard.</p>
            </div>
            
        </div>
    </body>
    </html>
    """
    return html_body

def send_job_email(jobs, recipient_override=None):
    settings = load_settings()
    recipient = recipient_override or settings.get("recipient_email", "sbacchus91@gmail.com")
    
    sender_email = settings.get("sender_email") or settings.get("smtp_username")
    smtp_server = settings.get("smtp_server", "smtp.gmail.com")
    smtp_port = settings.get("smtp_port", 587)
    smtp_user = settings.get("smtp_username")
    smtp_pass = settings.get("smtp_password")
    
    if not smtp_user or not smtp_pass:
        msg = "SMTP credentials missing. Please set your SMTP username and password in settings.json or via the Web Dashboard."
        print(f"[Emailer] {msg}")
        return False, msg
        
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🎯 Daily Job Search Digest: {len(jobs)} Top Technical & Customer Solutions Roles ({datetime.now().strftime('%b %d')})"
    msg["From"] = sender_email or smtp_user
    msg["To"] = recipient
    
    html_content = generate_job_digest_html(jobs, recipient)
    msg.attach(MIMEText(html_content, "html"))
    
    try:
        if smtp_port == 465:
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=15)
        else:
            server = smtplib.SMTP(smtp_server, smtp_port, timeout=15)
            server.starttls()
            
        server.login(smtp_user, smtp_pass)
        server.sendmail(msg["From"], [recipient], msg.as_string())
        server.quit()
        print(f"[Emailer] Email successfully sent to {recipient}")
        return True, f"Email sent successfully to {recipient}"
    except Exception as e:
        err_msg = f"Failed to send email via SMTP: {e}"
        print(f"[Emailer] {err_msg}")
        return False, err_msg
