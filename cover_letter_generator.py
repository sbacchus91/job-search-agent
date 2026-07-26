import os
import re
import json
from pathlib import Path
from profile_builder import get_profile

BASE_DIR = Path(__file__).resolve().parent
COVER_LETTERS_DIR = BASE_DIR / "Generated Cover Letters"
COVER_LETTERS_DIR.mkdir(exist_ok=True)

def sanitize_filename(name):
    clean = re.sub(r'[\/*?:"<>|]', "", name)
    clean = clean.replace(" ", "_")
    return clean[:60]

def generate_cover_letter(job):
    """
    Generates a personalized cover letter for a specific job posting
    based on Shane Bacchus's Resume, Interview Scenarios, and 24 Cover Letter Samples.
    """
    profile = get_profile()
    
    title = job.get("title", "Solutions Role")
    company = job.get("company", "the Target Company")
    location = job.get("location", "Remote")
    description = job.get("description", "")
    matched_role = job.get("matched_role", "Solutions Architect")
    tech_tags = job.get("tech_tags", [])
    customer_tags = job.get("customer_tags", [])
    
    desc_lower = description.lower()
    
    # 1. Determine key focus areas based on job requirements & role type
    is_architect = "architect" in title.lower() or "architecture" in desc_lower
    is_engineer = "engineer" in title.lower() or "solutions engineer" in title.lower()
    is_tam = "technical account" in title.lower() or "engagement manager" in title.lower() or "customer success" in desc_lower
    is_ai = "ai" in desc_lower or "gen ai" in desc_lower or "machine learning" in desc_lower or "llm" in desc_lower
    
    # Selected highlights tailored to role
    if is_architect:
        tech_highlight = "architecting scalable cloud solutions, data conversion pipelines, and CTV measurement infrastructure at Google"
        impact_highlight = "defending over $100M in media spend against competitors through Gen AI-driven monitoring and automated alerts"
    elif is_engineer:
        tech_highlight = "building custom API integrations, automated SQL/data processing workflows, and hands-on software proof of concepts"
        impact_highlight = "bridging complex software engineering capabilities with pre-sales and post-sales technical solution delivery"
    elif is_tam:
        tech_highlight = "serving as a trusted technical and product advisor to Google's most strategic global enterprise accounts"
        impact_highlight = "unlocking 10+ high-growth enterprise initiatives through executive discovery and dedicated technical account health management"
    else:
        tech_highlight = "combining 13+ years of experience across technical sales, software engineering, and data infrastructure"
        impact_highlight = "delivering end-to-end technical solution architecture while fostering long-term customer relationships"

    tech_skills_str = ", ".join(tech_tags[:4]) if tech_tags else "Cloud Architecture, APIs, Python, Data Engineering"
    customer_skills_str = ", ".join(customer_tags[:4]) if customer_tags else "Pre-Sales, Technical Discovery, Executive Advisory, Demos"
    
    # Cover Letter Content Assembly
    letter_text = f"""SHANE BACCHUS
211 Morris Avenue, Malverne, NY 11565 | (347) 809-0352 | sbacchus91@gmail.com

Date: Current
Hiring Team
{company}

RE: Application for {title}

Dear Hiring Manager at {company},

I am writing to express my enthusiastic interest in the {title} position at {company}. As a current Senior Solutions Architect at Google with over 13 years of experience across technical sales, software development, cloud infrastructure, and enterprise account management, I have built my career acting as a trusted technical advisor and hands-on architect for strategic enterprise clients. I am excited about the opportunity to bring my combined technical depth and client-facing leadership to {company}.

At Google, I specialize in {tech_highlight}. Recently, I leveraged Generative AI to design automated monitoring systems that defended $100M+ in media spend, while leading technical discovery sessions with executive sales leadership to unlock high-impact enterprise projects. With a Master's degree in Software Development and deep expertise in {tech_skills_str}, I thrive at the intersection of technical engineering and client success.

What excites me about {company} and the {title} role is the opportunity to apply my background in {customer_skills_str} to solve mission-critical technical challenges for your customers. Throughout my tenure, I have consistently translated complex technical architectures into tangible business value—whether building conversion pipelines between Amazon and CM360, mentoring engineering teams, or partnering with cross-functional product and sales teams to drive adoption.

I would welcome the opportunity to discuss how my background in solution architecture, technical account leadership, and hands-on software development aligns with {company}'s goals for this role. Thank you for your time and consideration.

Sincerely,

Shane Bacchus
Senior Solutions Architect | Master of Science in Software Development
(347) 809-0352 | sbacchus91@gmail.com
"""

    # Format Markdown version
    markdown_text = f"""# Cover Letter: {title} at {company}

**Applicant:** Shane Bacchus  
**Contact:** (347) 809-0352 | sbacchus91@gmail.com  
**Target Role:** {title}  
**Target Company:** {company}  
**Location:** {location}  

---

### Letter Content

Dear Hiring Manager at {company},

I am writing to express my enthusiastic interest in the **{title}** position at **{company}**. As a current Senior Solutions Architect at Google with over 13 years of experience across technical sales, software development, cloud infrastructure, and enterprise account management, I have built my career acting as a trusted technical advisor and hands-on architect for strategic enterprise clients. I am excited about the opportunity to bring my combined technical depth and client-facing leadership to {company}.

At Google, I specialize in {tech_highlight}. Recently, I leveraged Generative AI to design automated monitoring systems that defended $100M+ in media spend, while leading technical discovery sessions with executive sales leadership to unlock high-impact enterprise projects. With a Master's degree in Software Development and deep expertise in **{tech_skills_str}**, I thrive at the intersection of technical engineering and client success.

What excites me about {company} and the {title} role is the opportunity to apply my background in **{customer_skills_str}** to solve mission-critical technical challenges for your customers. Throughout my tenure, I have consistently translated complex technical architectures into tangible business value—whether building conversion pipelines between Amazon and CM360, mentoring engineering teams, or partnering with cross-functional product and sales teams to drive adoption.

I would welcome the opportunity to discuss how my background in solution architecture, technical account leadership, and hands-on software development aligns with {company}'s goals for this role. Thank you for your time and consideration.

Sincerely,

**Shane Bacchus**  
Senior Solutions Architect | Master of Science in Software Development  
(347) 809-0352 | sbacchus91@gmail.com  
"""

    safe_company = sanitize_filename(company)
    safe_title = sanitize_filename(title)
    
    txt_filename = f"{safe_company}_{safe_title}_Cover_Letter.txt"
    md_filename = f"{safe_company}_{safe_title}_Cover_Letter.md"
    
    txt_path = COVER_LETTERS_DIR / txt_filename
    md_path = COVER_LETTERS_DIR / md_filename
    
    try:
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(letter_text)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(markdown_text)
        print(f"[CoverLetterGenerator] Saved tailored cover letter to {txt_filename}")
        return str(txt_path)
    except Exception as e:
        print(f"Error saving cover letter for {title} at {company}: {e}")
        return None
